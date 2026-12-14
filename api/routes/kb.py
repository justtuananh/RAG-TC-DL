"""Trang duyệt bảng tri thức và nút «Báo sai».

Đọc: mọi tài khoản đăng nhập. Ghi (sửa, duyệt, trả lại, cách hỏi, nhập gói): quản trị, ghi audit_log.
Người duyệt là tài khoản đăng nhập; có từ hai quản trị trở lên thì không tự duyệt dòng mình vừa sửa.
"""

from __future__ import annotations

import io
import json
from typing import Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from api.audit import record_audit
from auth import get_current_user, require_admin
from core.settings_loader import get_settings
from db import get_db
from db.models import (
    AppUser,
    ChatRouteLog,
    KbAliasRow,
    KbFact,
    KbReport,
    KbSource,
    UserRole,
)
from query import kb_answer, kb_store, kb_xlsx

router = APIRouter(prefix="/api/kb", tags=["kb"], dependencies=[Depends(get_current_user)])

_EXCERPT_LINES = 3


class _Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FactChanges(_Body):
    param: str | None = Field(default=None, min_length=1, max_length=2000)
    condition_text: str | None = Field(default=None, max_length=4000)
    value_text: str | None = Field(default=None, max_length=4000)
    answer_tpl: str | None = Field(default=None, min_length=1, max_length=8000)
    source_ref: str | None = Field(default=None, min_length=1, max_length=1000)
    quote: str | None = Field(default=None, min_length=1, max_length=8000)
    review_note: str | None = Field(default=None, max_length=4000)


class Decision(_Body):
    version: int = Field(ge=1)  # phiên bản người duyệt đang xem
    note: str = Field(default="", max_length=4000)


class NewAlias(_Body):
    procedure: str = Field(min_length=1, max_length=64)
    phrase: str = Field(min_length=2, max_length=300)
    target: str = Field(min_length=1, max_length=64)


class AliasIds(_Body):
    ids: list[int] = Field(min_length=1, max_length=500)


class Report(_Body):
    request_id: str = Field(min_length=8, max_length=36)
    note: str = Field(default="", max_length=4000)


def _actor(user: AppUser) -> str:
    return user.username if isinstance(user, AppUser) else "quản trị cục bộ"


def _excerpt(markdown: str, quote: str) -> str:
    """Vài dòng quanh đoạn nguyên văn trong tài liệu, để người duyệt đối chiếu; rỗng nếu không thấy."""
    first = kb_answer.fold(quote.split("...")[0].split(" | ")[0]).strip(" ;.,:")[:60]
    lines = markdown.splitlines()
    for i, line in enumerate(lines):
        if first and first in kb_answer.fold(line):
            return "\n".join(lines[max(i - _EXCERPT_LINES, 0) : i + _EXCERPT_LINES + 1])
    return ""


def _bundle(db: Session, procedure: str) -> dict:
    source = db.get(KbSource, procedure)
    if source is None:
        raise HTTPException(404, f"Chưa có bảng tri thức cho {procedure}.")
    return next(b for b in kb_store.load_bundles(db) if b["file_stem"] == source.file_stem)


def _problems(bundle: dict, markdown: str | None) -> dict[str, list[str]]:
    if markdown is None:
        return {f["fact_id"]: ["Không tìm thấy tài liệu nguồn."] for f in bundle["facts"]}
    problems = kb_answer.fact_problems(bundle["facts"], markdown)
    table = kb_answer.check_lookup(bundle["lookup"])
    for fact in bundle["facts"]:
        if fact.get("required_dims"):
            problems[fact["fact_id"]] = problems[fact["fact_id"]] + table
    return problems


def _fact_view(row: KbFact, data: dict, bundle: dict, markdown: str | None, problems) -> dict:
    fid = row.fact_id
    return {
        "fact_id": fid,
        "procedure": row.procedure,
        **{k: getattr(row, k) for k in kb_store.CONTENT_FIELDS},
        "status": row.status,
        "version": row.version,
        "review_note": row.review_note,
        "edited_by": row.edited_by,
        "reviewed_by": row.reviewed_by,
        "reviewed_at": row.reviewed_at.isoformat() if row.reviewed_at else None,
        "answer_type": data.get("answer_type", "value"),
        "group": data.get("group"),
        "lookup": [r for r in bundle["lookup"] if r["fact_id"] == fid],
        "problems": problems[fid],
        "excerpt": _excerpt(markdown, row.quote) if markdown else "",
    }


def _one(db: Session, fact_id: str) -> dict:
    row = db.get(KbFact, fact_id)
    if row is None:
        raise HTTPException(404, "Không có dòng tri thức này.")
    bundle = _bundle(db, row.procedure)
    markdown = kb_answer.markdown_for(bundle["file_stem"])
    data = next(f for f in bundle["facts"] if f["fact_id"] == fact_id)
    return _fact_view(row, data, bundle, markdown, _problems(bundle, markdown))


@router.get("/procedures")
def list_procedures(db: Session = Depends(get_db)):
    out = []
    for source in db.query(KbSource).order_by(KbSource.procedure).all():
        markdown = kb_answer.markdown_for(source.file_stem)
        statuses = [
            s for (s,) in db.query(KbFact.status).filter(KbFact.procedure == source.procedure).all()
        ]
        out.append(
            {
                "procedure": source.procedure,
                "file_stem": source.file_stem,
                "source_file": source.source_file,
                "imported_at": source.imported_at.isoformat(),
                "counts": {s: statuses.count(s) for s in kb_store.STATUSES},
                "stale": markdown is None or kb_answer.doc_hash(markdown) != source.doc_hash,
            }
        )
    cfg = get_settings().kb
    return {"procedures": out, "enabled": cfg.enabled, "allow_draft": cfg.allow_draft}


@router.get("/facts")
def list_facts(procedure: str, db: Session = Depends(get_db)):
    bundle = _bundle(db, procedure)
    markdown = kb_answer.markdown_for(bundle["file_stem"])
    problems = _problems(bundle, markdown)
    rows = db.query(KbFact).filter(KbFact.procedure == procedure).order_by(KbFact.ord).all()
    data = {f["fact_id"]: f for f in bundle["facts"]}
    return {"facts": [_fact_view(r, data[r.fact_id], bundle, markdown, problems) for r in rows]}


@router.patch("/facts/{fact_id}")
def edit_fact(
    fact_id: str,
    changes: FactChanges,
    user: AppUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    fields = changes.model_dump(exclude_none=True)
    try:
        fact = kb_store.update_fact(db, fact_id, fields, _actor(user))
    except KeyError as e:
        raise HTTPException(404, "Không có dòng tri thức này.") from e
    record_audit(db, user, "edit", "kb_fact", fact_id, after={"version": fact.version})
    db.commit()
    kb_answer.load_kb.cache_clear()
    return _one(db, fact_id)


@router.post("/facts/{fact_id}/{action}")
def decide_fact(
    fact_id: str,
    action: Literal["approve", "return"],
    req: Decision,
    user: AppUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    row = db.get(KbFact, fact_id)
    if row is None:
        raise HTTPException(404, "Không có dòng tri thức này.")
    if row.version != req.version:
        raise HTTPException(409, "Dòng đã được sửa sau khi bạn mở. Tải lại rồi duyệt.")
    note = req.note or None
    if action == "return":
        kb_store.set_status(db, fact_id, "returned", _actor(user), note)
    else:
        admins = (
            db.query(AppUser).filter(AppUser.role == UserRole.ADMIN, AppUser.is_active == 1).count()
        )
        if row.edited_by == _actor(user) and admins >= 2:
            raise HTTPException(403, "Không tự duyệt dòng mình vừa sửa; nhờ quản trị khác duyệt.")
        current = _one(db, fact_id)
        if current["problems"]:
            raise HTTPException(422, "Chưa duyệt được: " + "; ".join(current["problems"]))
        markdown = kb_answer.markdown_for(db.get(KbSource, row.procedure).file_stem)
        kb_store.approve(db, fact_id, _actor(user), kb_answer.doc_hash(markdown))
        if note:
            row.review_note = note
    after = {"status": row.status, "version": row.version}
    record_audit(db, user, action, "kb_fact", fact_id, after=after)
    db.commit()
    kb_answer.load_kb.cache_clear()
    return _one(db, fact_id)


def _alias_view(alias: KbAliasRow) -> dict:
    return {
        "id": alias.id,
        "procedure": alias.procedure,
        "phrase": alias.phrase,
        "kind": alias.kind,
        "target": alias.target,
        "status": alias.status,
        "reviewed_by": alias.reviewed_by,
    }


@router.get("/aliases")
def list_aliases(procedure: str, db: Session = Depends(get_db)):
    rows = (
        db.query(KbAliasRow)
        .filter(KbAliasRow.procedure == procedure)
        .order_by(KbAliasRow.ord)
        .all()
    )
    return {"aliases": [_alias_view(a) for a in rows]}


@router.post("/aliases", status_code=201)
def add_alias(req: NewAlias, user: AppUser = Depends(require_admin), db: Session = Depends(get_db)):
    bundle = _bundle(db, req.procedure)
    phrase = " ".join(req.phrase.split())
    groups = {f["group"] for f in bundle["facts"] if f.get("group")}
    if req.target == req.procedure:
        kind = "procedure"
    elif req.target in groups:
        kind = "group"
    elif req.target in {f["fact_id"] for f in bundle["facts"]}:
        kind = "fact"
    else:
        raise HTTPException(422, "Đích của cách hỏi không có trong bảng.")
    if any(a["phrase"].lower() == phrase.lower() for a in bundle["aliases"]):
        raise HTTPException(409, "Cách hỏi này đã có trong bảng.")
    alias = kb_store.add_alias(db, req.procedure, phrase, kind, req.target)
    record_audit(db, user, "create", "kb_alias", str(alias.id), after={"phrase": phrase})
    db.commit()
    return _alias_view(alias)


@router.post("/aliases/{action}")
def decide_aliases(
    action: Literal["approve", "return"],
    req: AliasIds,
    user: AppUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    status = "approved" if action == "approve" else "returned"
    try:
        rows = [kb_store.set_alias_status(db, i, status, _actor(user)) for i in req.ids]
    except KeyError as e:
        raise HTTPException(404, "Không có cách hỏi này.") from e
    for alias in rows:
        record_audit(db, user, action, "kb_alias", str(alias.id), after={"phrase": alias.phrase})
    db.commit()
    kb_answer.load_kb.cache_clear()
    return {"aliases": [_alias_view(a) for a in rows]}


@router.post("/import")
def import_file(
    file: UploadFile = File(...),
    file_stem: str = Form(default=""),
    user: AppUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Nhập Sheet ``.xlsx`` (cần ``file_stem`` của tài liệu nguồn) hoặc gói ``.json``."""
    name = file.filename or ""
    data = file.file.read(get_settings().ingestion.max_upload_bytes + 1)
    if len(data) > get_settings().ingestion.max_upload_bytes:
        raise HTTPException(413, "Tệp quá lớn.")
    try:
        if name.lower().endswith(".json"):
            bundle = json.loads(data.decode("utf-8"))
        elif name.lower().endswith(".xlsx"):
            if not file_stem or kb_answer.markdown_for(file_stem) is None:
                raise HTTPException(422, "Chọn tài liệu nguồn đã xử lý xong cho bảng này.")
            bundle = kb_xlsx.convert(io.BytesIO(data), file_stem, name)
        else:
            raise HTTPException(422, "Chỉ nhận tệp .xlsx hoặc .json.")
        report = kb_store.import_bundle(db, bundle, _actor(user))
    except HTTPException:
        raise
    except Exception as e:  # noqa: BLE001 - tệp sai dạng: không ghi gì
        db.rollback()
        raise HTTPException(
            422, f"Không đọc được bảng tri thức trong tệp ({type(e).__name__})."
        ) from e
    record_audit(db, user, "import", "kb_source", name[:100], after=vars(report))
    db.commit()
    kb_answer.load_kb.cache_clear()
    return vars(report)


@router.post("/report", status_code=201)
def report_wrong_answer(
    req: Report, user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)
):
    db.add(KbReport(request_id=req.request_id, note=req.note, reporter=_actor(user)))
    db.commit()
    return {"status": "ok"}


@router.get("/reports", dependencies=[Depends(require_admin)])
def list_reports(db: Session = Depends(get_db)):
    rows = db.query(KbReport).order_by(KbReport.id.desc()).limit(200).all()
    logs = {
        log.request_id: log
        for log in db.query(ChatRouteLog).filter(
            ChatRouteLog.request_id.in_([r.request_id for r in rows])
        )
    }
    out = []
    for r in rows:
        log = logs.get(r.request_id)
        out.append(
            {
                "id": r.id,
                "request_id": r.request_id,
                "note": r.note,
                "reporter": r.reporter,
                "created_at": r.created_at.isoformat(),
                "question": log.question if log else "",
                "route": log.route if log else "",
                "facts": log.facts if log else [],
            }
        )
    return {"reports": out}
