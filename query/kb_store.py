"""Kho bảng tri thức trong PostgreSQL (bảng ``kb_*``, migration 019).

Gói dữ liệu một quy trình (``bundle``) có cùng dạng với JSON mà scripts/kb_from_xlsx.py viết từ Sheet:
``{procedure, file_stem, doc_hash, source_file, facts, lookup, aliases, tests}``. ``import_bundle`` thay
toàn bộ dòng của quy trình đó; ``load_bundles`` đọc lại đúng dạng ấy cho query/kb_answer.py.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session

from db.models import KbAliasRow, KbFact, KbLookup, KbSource, KbTest

_FACT_FIELDS = (
    "param",
    "condition_text",
    "value_text",
    "answer_tpl",
    "source_ref",
    "quote",
    "status",
    "review_note",
)
_LOOKUP_FIELDS = ("table", "fact_id", "value", "unit", "source_cell")
_TEST_FIELDS = ("tt", "question", "behavior", "answer", "codes", "note")
STATUSES = ("draft", "review", "approved", "returned")


def import_bundle(session: Session, bundle: dict) -> None:
    """Thay mọi dòng của quy trình ``bundle["procedure"]`` bằng nội dung gói (Sheet là bản gốc)."""
    procedure = next(a["target"] for a in bundle["aliases"] if a["kind"] == "procedure")
    old = session.get(KbSource, procedure)
    if old is not None:
        for model in (KbFact, KbLookup, KbAliasRow, KbTest):
            session.query(model).filter(model.procedure == procedure).delete()
        session.delete(old)
        session.flush()
    session.add(
        KbSource(
            procedure=procedure,
            file_stem=bundle["file_stem"],
            doc_hash=bundle["doc_hash"],
            source_file=bundle.get("source_file"),
        )
    )
    session.flush()  # các bảng con không có relationship: ghi kb_source trước để khóa ngoại hợp lệ
    for i, f in enumerate(bundle["facts"]):
        structure = {k: v for k, v in f.items() if k not in (*_FACT_FIELDS, "fact_id", "procedure")}
        session.add(
            KbFact(
                fact_id=f["fact_id"],
                procedure=procedure,
                ord=i,
                procedure_label=f.get("procedure", ""),
                structure=structure,
                **{k: f.get(k, "") for k in _FACT_FIELDS},
            )
        )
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
    for i, a in enumerate(bundle["aliases"]):
        session.add(
            KbAliasRow(
                procedure=procedure, ord=i, phrase=a["phrase"], kind=a["kind"], target=a["target"]
            )
        )
    for t in bundle.get("tests", []):
        session.add(KbTest(procedure=procedure, **{k: t.get(k, "") for k in _TEST_FIELDS}))
    session.flush()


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
                        **{k: getattr(f, k) for k in _FACT_FIELDS},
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
                    {"phrase": a.phrase, "kind": a.kind, "target": a.target}
                    for a in rows(KbAliasRow)
                ],
                "tests": [
                    {k: getattr(t, k) for k in _TEST_FIELDS} for t in rows(KbTest, KbTest.tt)
                ],
            }
        )
    return bundles


def set_status(
    session: Session, fact_id: str, status: str, reviewer: str, note: str | None = None
) -> None:
    """Đổi trạng thái duyệt một dòng (người duyệt và thời điểm được ghi lại)."""
    if status not in STATUSES:
        raise ValueError(f"trạng thái không hợp lệ: {status}")
    fact = session.get(KbFact, fact_id)
    if fact is None:
        raise KeyError(fact_id)
    fact.status = status
    fact.reviewed_by = reviewer
    fact.reviewed_at = datetime.utcnow()
    if note is not None:
        fact.review_note = note
    session.flush()
