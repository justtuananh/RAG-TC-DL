"""Kho bảng tri thức trong PostgreSQL (query/kb_store.py): nạp JSON từ Sheet, đọc lại đúng như cũ."""

from __future__ import annotations

import json

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from core.settings_loader import REPO_ROOT
from db.models import Base, KbAliasRow, KbFact, KbFactHistory
from query import kb_answer, kb_store

BUNDLE = json.loads((REPO_ROOT / "config/kb/QTKD_1.061.json").read_text(encoding="utf-8"))


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    # Bật khóa ngoại như PostgreSQL: dòng con chỉ được ghi sau dòng kb_source của nó.
    event.listen(engine, "connect", lambda conn, _: conn.execute("PRAGMA foreign_keys=ON"))
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, autocommit=False, autoflush=False)()
    try:
        yield db
    finally:
        db.close()
        engine.dispose()


def test_import_then_load_returns_the_same_bundle(session):
    kb_store.import_bundle(session, BUNDLE)
    session.commit()
    [got] = kb_store.load_bundles(session)
    for key in ("procedure", "file_stem", "doc_hash", "source_file"):
        assert got[key] == BUNDLE[key]
    assert got["facts"] == [{**f, "version": 1} for f in BUNDLE["facts"]]
    assert got["lookup"] == BUNDLE["lookup"]
    assert got["aliases"] == [{**a, "status": "draft"} for a in BUNDLE["aliases"]]
    assert got["tests"] == BUNDLE["tests"]


def test_reimport_replaces_the_procedure_rows(session):
    kb_store.import_bundle(session, BUNDLE)
    changed = {**BUNDLE, "facts": BUNDLE["facts"][:3]}
    kb_store.import_bundle(session, changed)
    session.commit()
    [got] = kb_store.load_bundles(session)
    assert [f["fact_id"] for f in got["facts"]] == [f["fact_id"] for f in BUNDLE["facts"][:3]]
    assert len(got["aliases"]) == len(BUNDLE["aliases"])


def test_approve_sets_status_and_reviewer(session):
    kb_store.import_bundle(session, BUNDLE)
    kb_store.set_status(session, "1061-02", "approved", reviewer="kiemdinh")
    session.commit()
    fact = next(f for f in kb_store.load_bundles(session)[0]["facts"] if f["fact_id"] == "1061-02")
    assert fact["status"] == "approved"


def test_load_kb_reads_postgres_when_source_is_db(monkeypatch):
    monkeypatch.setattr(kb_answer, "_bundles_from_db", lambda: [BUNDLE])
    monkeypatch.setattr(kb_answer, "_bundles_from_files", lambda: pytest.fail("không đọc file"))
    monkeypatch.setattr(kb_answer, "_source", lambda: "db")
    monkeypatch.setattr(kb_answer, "markdown_for", lambda stem: None)
    kb_answer.load_kb.cache_clear()
    kb = kb_answer.load_kb()
    assert any("không tìm thấy tài liệu nguồn" in p for p in kb.problems)
    kb_answer.load_kb.cache_clear()


def test_database_down_gives_an_empty_table_not_an_error(monkeypatch):
    def boom():
        raise RuntimeError("không kết nối được")

    monkeypatch.setattr(kb_answer, "_source", lambda: "db")
    monkeypatch.setattr(kb_store, "load_bundles", lambda s: boom())
    monkeypatch.setattr(kb_answer, "_db_session", lambda: _Dummy())
    kb_answer.load_kb.cache_clear()
    assert kb_answer.load_kb().facts == {}
    assert kb_answer.try_kb_answer("Chu kỳ kiểm định van an toàn là bao lâu?") is None
    kb_answer.load_kb.cache_clear()


class _Dummy:
    def close(self):
        pass


def _facts(session) -> dict:
    return {f.fact_id: f for f in session.query(KbFact).all()}


def _approve(session, *ids):
    for i in ids:
        kb_store.approve(session, i, "quantri", BUNDLE["doc_hash"])


def test_reimport_of_an_unchanged_bundle_keeps_approval(session):
    kb_store.import_bundle(session, BUNDLE)
    _approve(session, "1061-02", "1061-16")
    alias = session.query(KbAliasRow).filter_by(phrase="van an toàn").one()
    kb_store.set_alias_status(session, alias.id, "approved", "quantri")
    report = kb_store.import_bundle(session, BUNDLE)
    session.commit()
    assert (report.added, report.changed, report.removed) == (0, 0, 0)
    assert _facts(session)["1061-02"].status == "approved"
    assert _facts(session)["1061-16"].status == "approved"
    assert session.query(KbAliasRow).filter_by(phrase="van an toàn").one().status == "approved"


def test_changing_one_lookup_cell_sends_the_row_back_to_review(session):
    kb_store.import_bundle(session, BUNDLE)
    _approve(session, "1061-16")
    lookup = [dict(r) for r in BUNDLE["lookup"]]
    lookup[0]["value"] += 1
    before = session.query(KbFactHistory).filter_by(fact_id="1061-16").count()
    report = kb_store.import_bundle(session, {**BUNDLE, "lookup": lookup})
    fact = _facts(session)["1061-16"]
    assert report.changed == 1
    assert (fact.status, fact.version, fact.reviewed_by) == ("review", 2, None)
    assert session.query(KbFactHistory).filter_by(fact_id="1061-16").count() == before + 1


def test_approval_column_of_the_sheet_is_ignored(session):
    facts = [dict(f, status="approved") for f in BUNDLE["facts"]]
    kb_store.import_bundle(session, {**BUNDLE, "facts": facts})
    assert {f.status for f in _facts(session).values()} == {"draft"}


def test_invalidate_source_writes_review_to_the_database(session):
    kb_store.import_bundle(session, BUNDLE)
    _approve(session, "1061-02")
    assert kb_store.invalidate_changed(session, BUNDLE["file_stem"], BUNDLE["doc_hash"]) == 0
    assert kb_store.invalidate_changed(session, BUNDLE["file_stem"], "khac") == 1
    session.commit()
    assert _facts(session)["1061-02"].status == "review"


def test_approving_against_a_new_document_drops_older_approvals(session):
    kb_store.import_bundle(session, BUNDLE)
    _approve(session, "1061-02")
    kb_store.approve(session, "1061-03", "quantri", "bam-moi")
    facts = _facts(session)
    assert facts["1061-02"].status == "review" and facts["1061-03"].status == "approved"


def test_edit_keeps_history_and_needs_a_new_approval(session):
    kb_store.import_bundle(session, BUNDLE)
    _approve(session, "1061-02")
    fact = kb_store.update_fact(session, "1061-02", {"answer_tpl": "Chu kỳ là 12 tháng."}, "a")
    assert (fact.status, fact.version, fact.edited_by) == ("review", 2, "a")
    old = session.query(KbFactHistory).filter_by(fact_id="1061-02", action="sửa").one()
    assert old.snapshot["status"] == "approved" and old.snapshot["answer_tpl"] != fact.answer_tpl
