"""Nhật ký định tuyến: mỗi câu một dòng, ghi lỗi không làm hỏng chat, giữ câu hỏi theo cấu hình."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from api.schemas import ChatRequest
from api.services import chat_stream, route_log
from db.models import ChatRouteLog, UserRole
from llm.guards import REFUSAL_SENTENCE
from tests.unit.api import route_env

FIRST_CASES = list({(c["mode"], c["route"]): c for c in reversed(route_env.load_cases())}.values())


@pytest.fixture
def sessions(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'log.db'}")
    ChatRouteLog.__table__.create(engine)
    factory = sessionmaker(bind=engine)
    monkeypatch.setattr(route_log, "_session", factory)
    monkeypatch.setattr(route_log, "_last_purge", None)
    yield factory
    engine.dispose()


def _rows(factory) -> list[ChatRouteLog]:
    with factory() as session:
        return session.query(ChatRouteLog).all()


def _ask(message: str, *, mode: str = "auto", user_id: int | None = 7) -> dict:
    req = ChatRequest(message=message, mode=mode)
    req.record_route(user_id)
    events = [json.loads(e[6:]) for e in chat_stream.chat_stream_events(req, None)]
    return events[-1]


def _prepare(monkeypatch, tmp_path, case=None):
    route_env.patch_corpus(monkeypatch)
    route_env.configure(monkeypatch, case or {}, tmp_path / "registry.db")


@pytest.mark.parametrize(
    "case", FIRST_CASES, ids=[f"{c['mode']}-{c['route']}" for c in FIRST_CASES]
)
def test_every_branch_writes_one_row(case, monkeypatch, tmp_path, sessions):
    _prepare(monkeypatch, tmp_path, case)

    done = _ask(case["q"], mode=case["mode"])

    (row,) = _rows(sessions)
    expected = "rag.no_results" if case["route"] == "rag" else case["route"]
    assert (row.route, done["route"], done["family"]) == (expected, expected, row.family)
    assert done["request_id"] == row.request_id
    assert (row.user_id, row.mode, row.question) == (7, case["mode"], case["q"])
    assert row.trace[-1]["handler"] in (case["route"], "approved_formula", "calc_no_formula")
    assert all(case["q"] not in step["reason"] for step in row.trace)
    assert len(row.answer_sha256) == 64 and row.latency_ms >= 0


def test_without_record_request_done_is_unchanged(monkeypatch, tmp_path, sessions):
    _prepare(monkeypatch, tmp_path)

    events = list(chat_stream.chat_stream_events(ChatRequest(message="Đổi 2,5 MPa ra bar?"), None))

    assert set(json.loads(events[-1][6:])) == {"type", "answer", "sources"}
    assert _rows(sessions) == []


def test_write_failure_does_not_break_the_answer(monkeypatch, tmp_path, sessions):
    _prepare(monkeypatch, tmp_path)

    def dead():
        raise RuntimeError("DB chết")

    monkeypatch.setattr(route_log, "_session", dead)

    done = _ask("Đổi 2,5 MPa ra bar?")

    assert done["type"] == "done" and done["answer"]


def test_question_not_stored_when_disabled(monkeypatch, tmp_path, sessions, settings_override):
    _prepare(monkeypatch, tmp_path)
    settings_override({"routing.log.store_question": False})

    _ask("Đổi 2,5 MPa ra bar?")

    (row,) = _rows(sessions)
    assert row.question == ""


def test_disabled_log_writes_nothing(monkeypatch, tmp_path, sessions, settings_override):
    _prepare(monkeypatch, tmp_path)
    settings_override({"routing.log.enabled": False})

    done = _ask("Đổi 2,5 MPa ra bar?")

    assert done["route"] == "unit_convert"
    assert _rows(sessions) == []


def test_rows_older_than_keep_days_are_purged(monkeypatch, tmp_path, sessions):
    _prepare(monkeypatch, tmp_path)
    with sessions() as session:
        for days in (181, 179):
            created = datetime.utcnow() - timedelta(days=days)
            session.add(ChatRouteLog(request_id=f"old-{days}", created_at=created))
        session.commit()

    _ask("Đổi 2,5 MPa ra bar?")

    ids = {row.request_id for row in _rows(sessions)}
    assert "old-181" not in ids and "old-179" in ids and len(ids) == 2


def _hit(text: str) -> dict:
    return {
        "payload": {
            "file_stem": "QTKD_1.061",
            "section_path": "6 Tiến hành",
            "kind": "paragraph",
            "text": text,
        },
        "rerank_score": 0.9,
    }


def _rag(monkeypatch, tmp_path, llm: str = "Sai số là 0,5 % [1]", **stubs):
    _prepare(monkeypatch, tmp_path)
    monkeypatch.setattr(
        chat_stream.retriever, "retrieve", lambda *a, **k: [_hit("Sai số cho phép là 0,5 %.")]
    )
    monkeypatch.setattr(chat_stream.generator, "stream_ollama", lambda messages: iter([llm]))
    monkeypatch.setattr(chat_stream, "_object_out_of_scope", lambda *a: False)
    monkeypatch.setattr(chat_stream.extractive, "reference_answer", lambda *a: None)
    monkeypatch.setattr(chat_stream.table_lookup, "answer", lambda *a: None)
    monkeypatch.setattr(chat_stream.extractive, "answer", lambda *a, **k: None)
    for target, value in stubs.items():
        module, _, name = target.rpartition(".")
        owner = getattr(chat_stream, module) if module else chat_stream
        monkeypatch.setattr(owner, name, value)
    return _ask("Van an toàn thì sao?")


@pytest.mark.parametrize(
    "route, family, llm, stubs",
    [
        ("rag.llm", "rag", "Sai số là 0,5 % [1]", {}),
        ("rag.llm", "tu_choi", REFUSAL_SENTENCE, {}),
        ("rag.reference", "trich_nguyen_van", "", {"extractive.reference_answer": lambda r: "A"}),
        ("rag.table_cell", "tra_bang", "", {"table_lookup.answer": lambda *a: "A"}),
        (
            "rag.extractive",
            "trich_nguyen_van",
            "",
            {"_document_plan": lambda *a: [], "extractive.answer": lambda *a, **k: "A"},
        ),
        (
            "rag.refusal_extractive",
            "trich_nguyen_van",
            REFUSAL_SENTENCE,
            {"extractive.answer": lambda *a, **k: "Trích nguyên văn."},
        ),
        (
            "rag.arithmetic_blocked",
            "tu_choi",
            "1",
            {"number_check.arithmetic": lambda *a: ["52"]},
        ),
        ("rag.object_out_of_scope", "tu_choi", "", {"_object_out_of_scope": lambda *a: True}),
    ],
)
def test_rag_sub_routes(route, family, llm, stubs, monkeypatch, tmp_path, sessions):
    done = _rag(monkeypatch, tmp_path, llm, **stubs)

    (row,) = _rows(sessions)
    assert (done["route"], row.route, row.family) == (route, route, family)
    # tài liệu đã truy xuất vẫn được ghi dù câu bị chặn; từ chối trước khi dựng nguồn thì không có
    assert row.doc_stems == ([] if route == "rag.object_out_of_scope" else ["QTKD_1.061"])


def test_llm_error_is_logged(monkeypatch, tmp_path, sessions):
    def broken(messages):
        raise RuntimeError("Ollama chết")
        yield  # stream thật là generator: lỗi ném khi đọc

    last = _rag(monkeypatch, tmp_path, **{"generator.stream_ollama": broken})

    (row,) = _rows(sessions)
    assert last["type"] == "error"
    assert (row.route, row.flags["error"], row.answer_sha256) == ("rag.error", True, "")


def test_llm_answer_records_model_scores_and_flags(monkeypatch, tmp_path, sessions):
    _rag(monkeypatch, tmp_path, "Sai số là 7,7 % [1]")

    (row,) = _rows(sessions)
    assert row.model == chat_stream.get_settings().models.llm_chat
    assert row.scores == {"rerank": [0.9]}
    assert row.flags["unsupported_numbers"]


def test_api_route_asks_for_the_log(monkeypatch):
    from api.routes import chat as chat_route

    seen = []
    monkeypatch.setattr(
        chat_route, "chat_stream_events", lambda req, db, *, is_admin: seen.append(req) or iter(())
    )
    user = SimpleNamespace(id=7, role=UserRole.VIEWER)

    chat_route.chat_stream(ChatRequest(message="X"), db=None, user=user)

    assert (seen[0].recorded, seen[0].record_user) == (True, 7)
