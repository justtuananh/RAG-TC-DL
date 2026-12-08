"""Quản lý tài khoản: chỉ quản trị, giữ ít nhất một quản trị, ghi audit_log."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.main import app
from auth.dependencies import LOCAL_ADMIN_USERNAME
from auth.security import create_access_token, hash_password
from db import get_db
from db.models import AppUser, AuditLog, Base, UserRole

PASSWORD = "correct-horse-battery"


@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def users(session_factory):
    db = session_factory()
    try:
        rows = {
            role: AppUser(
                username=role.value,
                full_name=None,
                password_hash=hash_password(PASSWORD),
                role=role,
                is_active=1,
            )
            for role in UserRole
        }
        db.add_all(rows.values())
        db.commit()
        return {role: (row.id, row.username) for role, row in rows.items()}
    finally:
        db.close()


@pytest.fixture
def client(session_factory, settings_override):
    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    settings_override({"auth.enabled": True})
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _headers(users, role: UserRole) -> dict:
    user_id, username = users[role]
    return {"Authorization": f"Bearer {create_access_token(user_id, username, role.value)}"}


def _audit(session_factory) -> list[AuditLog]:
    db = session_factory()
    try:
        return db.query(AuditLog).order_by(AuditLog.id).all()
    finally:
        db.close()


def _add_user(session_factory, username: str, role: UserRole) -> int:
    db = session_factory()
    try:
        row = AppUser(
            username=username, password_hash=hash_password(PASSWORD), role=role, is_active=1
        )
        db.add(row)
        db.commit()
        return row.id
    finally:
        db.close()


ROUTES = [
    ("get", "/api/users", {}),
    ("post", "/api/users", {"json": {"username": "x1", "password": PASSWORD, "role": "viewer"}}),
    ("patch", "/api/users/1", {"json": {"role": "viewer"}}),
    ("post", "/api/users/1/password", {"json": {"password": PASSWORD}}),
]


@pytest.mark.parametrize("method, path, kwargs", ROUTES)
def test_requires_login(client, method, path, kwargs):
    assert getattr(client, method)(path, **kwargs).status_code == 401


@pytest.mark.parametrize("method, path, kwargs", ROUTES)
def test_only_admin(client, users, method, path, kwargs):
    resp = getattr(client, method)(path, headers=_headers(users, UserRole.VIEWER), **kwargs)
    assert resp.status_code == 403


def test_list_hides_local_account(client, users, session_factory):
    _add_user(session_factory, LOCAL_ADMIN_USERNAME, UserRole.ADMIN)

    resp = client.get("/api/users", headers=_headers(users, UserRole.ADMIN))

    assert resp.status_code == 200
    names = [u["username"] for u in resp.json()["users"]]
    assert names == sorted(role.value for role in UserRole)
    assert "password_hash" not in resp.json()["users"][0]


def test_create_each_role_then_log_in(client, users, session_factory):
    for role in UserRole:
        username = f"new.{role.value}"
        resp = client.post(
            "/api/users",
            headers=_headers(users, UserRole.ADMIN),
            json={
                "username": username,
                "full_name": "  Nguyễn Văn A ",
                "password": PASSWORD,
                "role": role.value,
            },
        )
        assert resp.status_code == 201
        assert resp.json()["role"] == role.value
        assert resp.json()["full_name"] == "Nguyễn Văn A"

        login = client.post("/api/auth/login", json={"username": username, "password": PASSWORD})
        assert login.status_code == 200
        me = client.get(
            "/api/auth/me", headers={"Authorization": f"Bearer {login.json()['access_token']}"}
        )
        assert me.json()["role"] == role.value

    rows = _audit(session_factory)
    assert [r.action for r in rows] == ["create"] * len(UserRole)
    assert all("password" not in str(r.after) for r in rows)


@pytest.mark.parametrize(
    "body, status",
    [
        ({"username": "admin", "password": PASSWORD, "role": "viewer"}, 409),
        ({"username": "local", "password": PASSWORD, "role": "viewer"}, 422),
        ({"username": "có dấu", "password": PASSWORD, "role": "viewer"}, 422),
        ({"username": "ngan", "password": "1234567", "role": "viewer"}, 422),
        ({"username": "ngan", "password": PASSWORD, "role": "technician"}, 422),
    ],
)
def test_create_rejects_invalid(client, users, body, status):
    resp = client.post("/api/users", headers=_headers(users, UserRole.ADMIN), json=body)
    assert resp.status_code == status


def test_change_role_takes_effect_immediately(client, users, session_factory):
    viewer_id = users[UserRole.VIEWER][0]
    viewer_headers = _headers(users, UserRole.VIEWER)
    assert client.get("/api/users", headers=viewer_headers).status_code == 403

    resp = client.patch(
        f"/api/users/{viewer_id}", headers=_headers(users, UserRole.ADMIN), json={"role": "admin"}
    )

    assert resp.status_code == 200
    # Quyền đọc từ CSDL mỗi request: token cũ có ngay quyền mới.
    assert client.get("/api/users", headers=viewer_headers).status_code == 200
    row = _audit(session_factory)[-1]
    assert (row.action, row.before["role"], row.after["role"]) == ("update", "viewer", "admin")


def test_deactivated_account_is_locked_out(client, users):
    viewer_id = users[UserRole.VIEWER][0]
    resp = client.patch(
        f"/api/users/{viewer_id}",
        headers=_headers(users, UserRole.ADMIN),
        json={"is_active": False},
    )
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False

    assert client.get("/api/auth/me", headers=_headers(users, UserRole.VIEWER)).status_code == 401
    login = client.post("/api/auth/login", json={"username": "viewer", "password": PASSWORD})
    assert login.status_code == 401


def test_admin_cannot_demote_or_lock_self(client, users):
    admin_id = users[UserRole.ADMIN][0]
    headers = _headers(users, UserRole.ADMIN)
    assert (
        client.patch(f"/api/users/{admin_id}", headers=headers, json={"role": "viewer"}).status_code
        == 409
    )
    assert (
        client.patch(
            f"/api/users/{admin_id}", headers=headers, json={"is_active": False}
        ).status_code
        == 409
    )
    assert (
        client.patch(
            f"/api/users/{admin_id}", headers=headers, json={"full_name": "Tôi"}
        ).status_code
        == 200
    )


def test_keeps_one_active_admin(client, users, session_factory):
    second_id = _add_user(session_factory, "admin2", UserRole.ADMIN)
    admin_id = users[UserRole.ADMIN][0]
    second_headers = {
        "Authorization": f"Bearer {create_access_token(second_id, 'admin2', 'admin')}"
    }

    # Còn hai quản trị: admin2 hạ quyền admin được.
    assert (
        client.patch(
            f"/api/users/{admin_id}", headers=second_headers, json={"role": "viewer"}
        ).status_code
        == 200
    )
    # admin2 giờ là quản trị cuối cùng: không tự khoá được.
    assert (
        client.patch(
            f"/api/users/{second_id}", headers=second_headers, json={"is_active": False}
        ).status_code
        == 409
    )


def test_reset_password(client, users, session_factory):
    viewer_id = users[UserRole.VIEWER][0]
    resp = client.post(
        f"/api/users/{viewer_id}/password",
        headers=_headers(users, UserRole.ADMIN),
        json={"password": "mat-khau-moi-1"},
    )
    assert resp.status_code == 204

    assert (
        client.post(
            "/api/auth/login", json={"username": "viewer", "password": PASSWORD}
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/auth/login", json={"username": "viewer", "password": "mat-khau-moi-1"}
        ).status_code
        == 200
    )
    row = _audit(session_factory)[-1]
    assert (row.action, row.entity_id, row.after) == ("reset_password", str(viewer_id), None)


def test_unknown_or_local_account_is_404(client, users, session_factory):
    local_id = _add_user(session_factory, LOCAL_ADMIN_USERNAME, UserRole.ADMIN)
    headers = _headers(users, UserRole.ADMIN)
    assert (
        client.patch("/api/users/9999", headers=headers, json={"role": "viewer"}).status_code == 404
    )
    assert (
        client.post(
            f"/api/users/{local_id}/password", headers=headers, json={"password": PASSWORD}
        ).status_code
        == 404
    )
