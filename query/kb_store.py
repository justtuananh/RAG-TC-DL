"""Kho bảng tri thức trong PostgreSQL (bảng ``kb_*``, migration 019).

Gói dữ liệu một quy trình (``bundle``) có cùng dạng với JSON mà query/kb_xlsx.py viết từ Sheet:
``{procedure, file_stem, doc_hash, source_file, facts, lookup, aliases, tests}``. ``import_bundle`` nhập gói
vào kho: trạng thái duyệt là của kho, KHÔNG lấy từ Sheet. ``load_bundles`` đọc lại đúng dạng ấy cho
query/kb_answer.py.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from db.models import KbAliasRow, KbFact, KbFactHistory, KbLookup, KbSource, KbTest

# Nội dung được duyệt: đổi một trường (hay ô bảng tra, điều kiện) là dòng về chờ duyệt.
CONTENT_FIELDS = ("param", "condition_text", "value_text", "answer_tpl", "source_ref", "quote")
_LOOKUP_FIELDS = ("table", "fact_id", "value", "unit", "source_cell")
_TEST_FIELDS = ("tt", "question", "behavior", "answer", "codes", "note")
STATUSES = ("draft", "review", "approved", "returned")


@dataclass
class ImportReport:
    added: int = 0
    changed: int = 0
    unchanged: int = 0
    removed: int = 0


def _lookup_rows(session: Session, procedure: str, fact_id: str) -> list[dict]:
    rows = (
        session.query(KbLookup)
        .filter(KbLookup.procedure == procedure, KbLookup.fact_id == fact_id)
        .order_by(KbLookup.ord)
        .all()
    )
    return [
        {
            "table": r.table_name,
            "fact_id": r.fact_id,
            **r.dims,
            "value": r.value,
            "unit": r.unit,
            "source_cell": r.source_cell,
        }
        for r in rows
    ]


def record(session: Session, fact: KbFact, action: str, actor: str) -> None:
    """Ghi bản hiện tại của dòng vào lịch sử, gọi TRƯỚC khi đổi."""
    snapshot = {k: getattr(fact, k) for k in (*CONTENT_FIELDS, "status", "review_note")}
    snapshot["structure"] = fact.structure or {}
    snapshot["lookup"] = _lookup_rows(session, fact.procedure, fact.fact_id)
    session.add(
        KbFactHistory(
            fact_id=fact.fact_id,
            procedure=fact.procedure,
            version=fact.version,
            action=action,
            actor=actor,
            snapshot=snapshot,
        )
    )


def _to_review(session: Session, fact: KbFact, action: str, actor: str, note: str = "") -> None:
    record(session, fact, action, actor)
    fact.status = "review"
    fact.reviewed_by = fact.reviewed_at = None
    if note:
        fact.review_note = note


def import_bundle(session: Session, bundle: dict, actor: str = "nhập gói") -> ImportReport:
    """Nhập gói của quy trình ``bundle["procedure"]``.

    Dòng nội dung không đổi giữ trạng thái; dòng đổi nội dung về ``review`` và tăng phiên bản (bản cũ vào
    lịch sử); dòng mới là ``draft``; dòng không còn trong gói bị gỡ. Cách hỏi cũ giữ trạng thái, cách hỏi
    mới là ``draft``. Cột trạng thái của Sheet bị bỏ qua."""
    procedure = next(a["target"] for a in bundle["aliases"] if a["kind"] == "procedure")
    report = ImportReport()
    source = session.get(KbSource, procedure)
    stale_document = source is not None and source.doc_hash != bundle["doc_hash"]
    if source is None:
        source = KbSource(procedure=procedure, file_stem=bundle["file_stem"])
        session.add(source)
    source.file_stem = bundle["file_stem"]
    source.doc_hash = bundle["doc_hash"]
    source.source_file = bundle.get("source_file")
    source.imported_at = datetime.utcnow()
    session.flush()  # các bảng con không có relationship: ghi kb_source trước để khóa ngoại hợp lệ

    cells: dict[str, list[dict]] = {}
    for r in bundle.get("lookup", []):
        cells.setdefault(r["fact_id"], []).append(r)
    existing = {
        f.fact_id: f for f in session.query(KbFact).filter(KbFact.procedure == procedure).all()
    }
    for i, f in enumerate(bundle["facts"]):
        structure = {
            k: v
            for k, v in f.items()
            if k
            not in (*CONTENT_FIELDS, "fact_id", "procedure", "status", "review_note", "version")
        }
        content = {k: f.get(k, "") for k in CONTENT_FIELDS}
        row = existing.pop(f["fact_id"], None)
        if row is None:
            session.add(
                KbFact(
                    fact_id=f["fact_id"],
                    procedure=procedure,
                    ord=i,
                    procedure_label=f.get("procedure", ""),
                    structure=structure,
                    status="draft",
                    review_note=f.get("review_note", ""),
                    **content,
                )
            )
            report.added += 1
            continue
        row.ord = i
        row.procedure_label = f.get("procedure", "")
        same = (
            all(getattr(row, k) == v for k, v in content.items())
            and (row.structure or {}) == structure
            and _lookup_rows(session, procedure, row.fact_id) == cells.get(row.fact_id, [])
        )
        if same:
            report.unchanged += 1
            if stale_document and row.status == "approved":
                _to_review(session, row, "tài liệu đổi", actor, "Tài liệu nguồn đã đổi")
            continue
        _to_review(session, row, "nhập lại", actor)
        for k, v in content.items():
            setattr(row, k, v)
        row.structure = structure
        row.version += 1
        row.edited_by = actor
        report.changed += 1
    for row in existing.values():
        record(session, row, "gỡ", actor)
        session.delete(row)
        report.removed += 1
    session.flush()

    for model in (KbLookup, KbTest):
        session.query(model).filter(model.procedure == procedure).delete()
    for i, r in enumerate(bundle.get("lookup", [])):
        dims = {k: v for k, v in r.items() if k not in _LOOKUP_FIELDS}
        session.add(
            KbLookup(
                procedure=procedure,
                ord=i,
                table_name=r["table"],
                fact_id=r["fact_id"],
                dims=dims,
                value=r["value"],
                unit=r.get("unit", ""),
                source_cell=r.get("source_cell", ""),
            )
        )
    old_aliases = {
        (a.phrase, a.kind, a.target): a
        for a in session.query(KbAliasRow).filter(KbAliasRow.procedure == procedure).all()
    }
    for i, a in enumerate(bundle["aliases"]):
        row = old_aliases.pop((a["phrase"], a["kind"], a["target"]), None)
        if row is None:
            session.add(
                KbAliasRow(
                    procedure=procedure,
                    ord=i,
                    phrase=a["phrase"],
                    kind=a["kind"],
                    target=a["target"],
                    status="draft",
                )
            )
        else:
            row.ord = i
    for row in old_aliases.values():
        session.delete(row)
    for t in bundle.get("tests", []):
        session.add(KbTest(procedure=procedure, **{k: t.get(k, "") for k in _TEST_FIELDS}))
    session.flush()
    return report


def load_bundles(session: Session) -> list[dict]:
    """Mọi quy trình trong kho, mỗi quy trình một gói cùng dạng JSON của Sheet."""
    bundles = []
    for src in session.query(KbSource).order_by(KbSource.procedure).all():
        p = src.procedure

        def rows(model, order=None, p=p):
            return (
                session.query(model).filter(model.procedure == p).order_by(order or model.ord).all()
            )

        bundles.append(
            {
                "procedure": next(
                    (f.procedure_label for f in rows(KbFact) if f.procedure_label), ""
                ),
                "source_file": src.source_file,
                "file_stem": src.file_stem,
                "doc_hash": src.doc_hash,
                "facts": [
                    {
                        "fact_id": f.fact_id,
                        "procedure": f.procedure_label,
                        **{k: getattr(f, k) for k in CONTENT_FIELDS},
                        "status": f.status,
                        "review_note": f.review_note,
                        "version": f.version,
                        **(f.structure or {}),
                    }
                    for f in rows(KbFact)
                ],
                "lookup": [
                    {
                        "table": r.table_name,
                        "fact_id": r.fact_id,
                        **r.dims,
                        "value": r.value,
                        "unit": r.unit,
                        "source_cell": r.source_cell,
                    }
                    for r in rows(KbLookup)
                ],
                "aliases": [
                    {"phrase": a.phrase, "kind": a.kind, "target": a.target, "status": a.status}
                    for a in rows(KbAliasRow)
                ],
                "tests": [
                    {k: getattr(t, k) for k in _TEST_FIELDS} for t in rows(KbTest, KbTest.tt)
                ],
            }
        )
    return bundles


def _fact(session: Session, fact_id: str) -> KbFact:
    fact = session.get(KbFact, fact_id)
    if fact is None:
        raise KeyError(fact_id)
    return fact


def update_fact(session: Session, fact_id: str, changes: dict, actor: str) -> KbFact:
    """Sửa nội dung một dòng: đổi thật thì về ``review``, tăng phiên bản, giữ bản cũ. ``review_note`` chỉ
    là ghi chú, không đổi trạng thái."""
    fact = _fact(session, fact_id)
    note = changes.get("review_note")
    content = {k: v for k, v in changes.items() if k in CONTENT_FIELDS and getattr(fact, k) != v}
    if content:
        _to_review(session, fact, "sửa", actor)
        for k, v in content.items():
            setattr(fact, k, v)
        fact.version += 1
        fact.edited_by = actor
    if note is not None:
        fact.review_note = note
    session.flush()
    return fact


def set_status(
    session: Session, fact_id: str, status: str, reviewer: str, note: str | None = None
) -> KbFact:
    """Đổi trạng thái duyệt một dòng (người duyệt, thời điểm và lịch sử được ghi lại)."""
    if status not in STATUSES:
        raise ValueError(f"trạng thái không hợp lệ: {status}")
    fact = _fact(session, fact_id)
    record(session, fact, status, reviewer)
    fact.status = status
    fact.reviewed_by = reviewer
    fact.reviewed_at = datetime.utcnow()
    if note is not None:
        fact.review_note = note
    session.flush()
    return fact


def approve(session: Session, fact_id: str, reviewer: str, doc_hash: str) -> KbFact:
    """Duyệt một dòng theo tài liệu hiện hành. Tài liệu đã khác bản lúc nạp thì các dòng đã duyệt trước đó
    về chờ duyệt trước (chúng duyệt theo bản cũ), rồi ghi giá trị băm mới."""
    fact = _fact(session, fact_id)
    source = session.get(KbSource, fact.procedure)
    if source.doc_hash != doc_hash:
        invalidate_source(session, source.file_stem, "Tài liệu nguồn đã đổi")
        source.doc_hash = doc_hash
    return set_status(session, fact_id, "approved", reviewer)


def invalidate_source(
    session: Session, file_stem: str, reason: str, actor: str = "hệ thống"
) -> int:
    """Tài liệu nguồn đổi, bị xóa hay bị thay: mọi dòng đã duyệt của nó về chờ duyệt. Trả số dòng."""
    procedures = [
        s.procedure for s in session.query(KbSource).filter(KbSource.file_stem == file_stem).all()
    ]
    facts = (
        session.query(KbFact)
        .filter(KbFact.procedure.in_(procedures), KbFact.status == "approved")
        .all()
    )
    for fact in facts:
        _to_review(session, fact, "nguồn đổi", actor, reason)
    session.flush()
    return len(facts)


def invalidate_changed(session: Session, file_stem: str, doc_hash: str) -> int:
    """Như ``invalidate_source`` nhưng chỉ khi nội dung tài liệu khác bản đã nạp."""
    changed = (
        session.query(KbSource)
        .filter(KbSource.file_stem == file_stem, KbSource.doc_hash != doc_hash)
        .count()
    )
    return invalidate_source(session, file_stem, "Tài liệu nguồn đã đổi") if changed else 0


def add_alias(session: Session, procedure: str, phrase: str, kind: str, target: str) -> KbAliasRow:
    last = session.query(KbAliasRow).filter(KbAliasRow.procedure == procedure).count()
    alias = KbAliasRow(
        procedure=procedure, ord=last, phrase=phrase, kind=kind, target=target, status="draft"
    )
    session.add(alias)
    session.flush()
    return alias


def set_alias_status(session: Session, alias_id: int, status: str, reviewer: str) -> KbAliasRow:
    if status not in STATUSES:
        raise ValueError(f"trạng thái không hợp lệ: {status}")
    alias = session.get(KbAliasRow, alias_id)
    if alias is None:
        raise KeyError(alias_id)
    alias.status = status
    alias.reviewed_by = reviewer
    session.flush()
    return alias
