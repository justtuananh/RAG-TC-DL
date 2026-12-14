"""Bộ chạy đo trong kho mã (evaluation/chat_run.py): chạy tiếp được, đếm câu không ổn định."""

import json

import pytest

from evaluation import chat_run

pytestmark = pytest.mark.unit

CASES = [{"row": 1, "q": "a?", "gold": "A"}, {"row": 2, "q": "b?", "gold": "B"}]


def test_parse_done_event():
    lines = [
        b'data: {"type": "status"}',
        b"",
        b'data: {"type": "done", "answer": "x", "sources": []}',
    ]
    assert chat_run.done_event(lines)["answer"] == "x"


def test_error_event_raises():
    with pytest.raises(RuntimeError, match="hỏng"):
        chat_run.done_event([b'data: {"type": "error", "text": "h\xe1\xbb\x8fng"}'])


def test_run_resumes_and_counts_unstable(tmp_path):
    out = tmp_path / "out.jsonl"
    seen = []

    def ask(q):
        seen.append(q)
        return {"answer": f"{q}{len(seen) if q == 'b?' else ''}", "sources": []}

    assert chat_run.run(CASES, out, repeat=2, ask=ask) == [2]  # câu 2 đổi câu trả lời giữa hai lần
    assert len(seen) == 4
    chat_run.run(CASES, out, repeat=2, ask=ask)
    assert len(seen) == 4  # đã có đủ: không hỏi lại
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert [(r["row"], r["rep"]) for r in rows] == [(1, 0), (2, 0), (1, 1), (2, 1)]
    assert rows[0]["gold"] == "A" and rows[0]["route"] is None


def test_cases_without_row_keep_their_mode(tmp_path):
    seen = []

    def ask(q, mode="auto"):
        seen.append((q, mode))
        return {"answer": q, "route": "rag.llm"}

    chat_run.run(
        [{"q": "a?"}, {"q": "b?", "mode": "calc"}], tmp_path / "o.jsonl", repeat=1, ask=ask
    )

    assert seen == [("a?", "auto"), ("b?", "calc")]


def test_check_routes_reports_mismatches_and_skips_stubbed_cases(tmp_path):
    out = tmp_path / "o.jsonl"
    cases = [
        {"q": "a?", "route": "rag"},
        {"q": "b?", "route": "kb", "stub": {"kb": True}},
        {"q": "c?", "route": "unit_convert"},
    ]
    routes = {"a?": "rag.llm", "b?": "rag.llm", "c?": "rag.llm"}
    chat_run.run(cases, out, repeat=1, ask=lambda q: {"answer": q, "route": routes[q]})

    wrong, checked = chat_run.check_routes(cases, out)

    assert (wrong, checked) == ([(3, "unit_convert", "rag.llm")], 2)
