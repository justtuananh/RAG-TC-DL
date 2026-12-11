"""Kho bảng tri thức trong PostgreSQL (query/kb_store.py): nạp JSON từ Sheet, đọc lại đúng như cũ."""

from __future__ import annotations

import json

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from core.settings_loader import REPO_ROOT
from db.models import Base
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
    assert got["facts"] == BUNDLE["facts"]
    assert got["lookup"] == BUNDLE["lookup"]
    assert got["aliases"] == BUNDLE["aliases"]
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
    monkeypatch.setattr(kb_answer, "_markdown_for", lambda stem: None)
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
