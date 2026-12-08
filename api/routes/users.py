"""Route quản lý tài khoản (chỉ quản trị): xem, tạo, đổi vai trò / họ tên, khoá, đặt lại mật khẩu.

Tài khoản không bị xoá (audit_log trỏ tới người thực hiện), chỉ khoá.
Luôn còn ít nhất một quản trị đang hoạt động, và quản trị không tự hạ quyền hay tự khoá mình.
Mỗi thao tác ghi vào audit_log cùng một giao dịch với thay đổi tài khoản.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from api.audit import record_audit
from auth import hash_password, require_admin
from auth.dependencies import LOCAL_ADMIN_USERNAME
from db import get_db
from db.models import AppUser, UserRole

router = APIRouter(prefix="/api/users", tags=["users"], dependencies=[Depends(require_admin)])

USERNAME_PATTERN = r"^[A-Za-z0-9._@-]{2,50}$"
PASSWORD_MIN = 8
PASSWORD_MAX = 128


class CreateUserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(pattern=USERNAME_PATTERN)
    full_name: str | None = Field(default=None, max_length=255)
    password: str = Field(min_length=PASSWORD_MIN, max_length=PASSWORD_MAX)
    role: UserRole


class UpdateUserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str | None = Field(default=None, max_length=255)
    role: UserRole | None = None
    is_active: bool | None = None


class PasswordRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    password: str = Field(min_length=PASSWORD_MIN, max_length=PASSWORD_MAX)


def _view(user: AppUser) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "full_name": user.full_name,
        "role": user.role.value,
        "is_active": bool(user.is_active),
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def _audit_state(user: AppUser) -> dict:
    return {"full_name": user.full_name, "role": user.role.value, "is_active": bool(user.is_active)}


def _clean_name(full_name: str | None) -> str | None:
    return (full_name or "").strip() or None


def _get(db: Session, user_id: int) -> AppUser:
    user = db.get(AppUser, user_id)
    # Tài khoản `local` (dùng khi tắt đăng nhập) không đăng nhập được, không cho quản lý.
    if user is None or user.username == LOCAL_ADMIN_USERNAME:
        raise HTTPException(404, "Không tìm thấy tài khoản.")
    return user


def _active_admins(db: Session) -> int:
    return (
        db.query(AppUser)
        .filter(
            AppUser.role == UserRole.ADMIN,
            AppUser.is_active == 1,
            AppUser.username != LOCAL_ADMIN_USERNAME,
        )
        .count()
    )


def _guard_admin_change(
    db: Session, actor: AppUser, target: AppUser, req: UpdateUserRequest
) -> None:
    loses_admin = (
        target.role == UserRole.ADMIN
        and bool(target.is_active)
        and ((req.role is not None and req.role != UserRole.ADMIN) or req.is_active is False)
    )
    if not loses_admin:
        return
    if target.id == actor.id:
        raise HTTPException(409, "Không thể tự hạ quyền hoặc tự khoá tài khoản quản trị đang dùng.")
    if _active_admins(db) <= 1:
        raise HTTPException(409, "Phải còn ít nhất một quản trị đang hoạt động.")


@router.get("")
def list_users(db: Session = Depends(get_db)):
    users = (
        db.query(AppUser)
        .filter(AppUser.username != LOCAL_ADMIN_USERNAME)
        .order_by(AppUser.username)
        .all()
    )
    return {"users": [_view(u) for u in users]}


@router.post("", status_code=201)
def create_user(
    req: CreateUserRequest, actor: AppUser = Depends(require_admin), db: Session = Depends(get_db)
):
    username = req.username
    if username.lower() == LOCAL_ADMIN_USERNAME:
        raise HTTPException(422, f"Tên đăng nhập “{LOCAL_ADMIN_USERNAME}” dành riêng cho hệ thống.")
    if db.query(AppUser).filter(AppUser.username == username).first() is not None:
        raise HTTPException(409, f"Tên đăng nhập “{username}” đã có.")
    user = AppUser(
        username=username,
        full_name=_clean_name(req.full_name),
        password_hash=hash_password(req.password),
        role=req.role,
        is_active=1,
    )
    db.add(user)
    db.flush()
    # record_audit commit luôn cả tài khoản mới: hai dòng vào cùng một giao dịch.
    record_audit(
        db,
        actor,
        "create",
        "user",
        str(user.id),
        after={"username": username, **_audit_state(user)},
    )
    db.commit()
    db.refresh(user)
    return _view(user)


@router.patch("/{user_id}")
def update_user(
    user_id: int,
    req: UpdateUserRequest,
    actor: AppUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = _get(db, user_id)
    _guard_admin_change(db, actor, user, req)
    before = _audit_state(user)
    if "full_name" in req.model_fields_set:
        user.full_name = _clean_name(req.full_name)
    if req.role is not None:
        user.role = req.role
    if req.is_active is not None:
        user.is_active = 1 if req.is_active else 0
    after = _audit_state(user)
    if after != before:
        record_audit(db, actor, "update", "user", str(user.id), before=before, after=after)
    db.commit()
    db.refresh(user)
    return _view(user)


@router.post("/{user_id}/password", status_code=204)
def reset_password(
    user_id: int,
    req: PasswordRequest,
    actor: AppUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = _get(db, user_id)
    user.password_hash = hash_password(req.password)
    record_audit(db, actor, "reset_password", "user", str(user.id))
    db.commit()
