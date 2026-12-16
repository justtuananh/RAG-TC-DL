"""Bộ định tuyến câu trả lời: thứ tự nhánh, nhánh đầu tiên khớp thắng, câu mẫu đi đúng nhánh.

``route_cases.jsonl`` ghi nhánh mà mã TRƯỚC refactor đã đi (đo bằng cách theo dõi từng bộ trả lời).
"""

from __future__ import annotations

from collections import Counter

import pytest

from api.schemas import ChatRequest
from api.services import answer_router
from tests.unit.api import route_env

AUTO_ORDER = [
    "faq",
    "kb",
    "standard_requirement",
    "basic_calc",
    "limit_clarify",
    "unit_convert",
    "approved_formula",
    "calculation_guide",
    "registry",
    "doc_catalog",
    "scope_listing",
    "doc_sections",
    "doc_overview",
    "rag",
]
CALC_ORDER = [
    "standard_requirement",
    "basic_calc",
    "unit_convert",
    "approved_formula",
    "calc_no_formula",
]
CASES = route_env.load_cases()


def _context(message: str, *, mode: str = "auto"):
    return answer_router.RouteContext(ChatRequest(message=message, mode=mode), None, False)


def test_route_order():
    assert [name for name, _ in answer_router.AUTO] == AUTO_ORDER
    assert [name for name, _ in answer_router.CALC] == CALC_ORDER


def test_first_match_wins(monkeypatch, settings_override):
    settings_override({"calc.phieu.enabled": False})

    def skip(ctx):
        ctx.note("không khớp")

    def answer(ctx):
        return answer_router.Decision("second", "tra_bang", "đáp án", [])

    def never(ctx):
        raise AssertionError("không được xét sau khi đã có nhánh khớp")

    monkeypatch.setattr(
        answer_router, "AUTO", (("first", skip), ("second", answer), ("third", never))
    )
    ctx = _context("Câu hỏi")

    decision = answer_router.decide(ctx)

    assert decision.answer == "đáp án"
    assert [(s.handler, s.outcome, s.reason) for s in ctx.trace] == [
        ("first", "skip", "không khớp"),
        ("second", "answer", ""),
    ]


def test_no_handler_matches_falls_to_rag(monkeypatch, settings_override):
    settings_override({"calc.phieu.enabled": False})
    monkeypatch.setattr(answer_router, "CALC", (("a", lambda ctx: None),))

    decision = answer_router.decide(_context("Câu hỏi", mode="calc"))

    assert (decision.route, decision.family, decision.answer) == ("rag", "rag", None)


def test_every_route_has_at_least_three_cases():
    seen = Counter((c["mode"], c["route"]) for c in CASES)

    assert len(CASES) >= 60
    assert all(seen["auto", name] >= 3 for name in AUTO_ORDER), seen
    assert all(seen["calc", name] >= 3 for name in CALC_ORDER), seen


@pytest.mark.parametrize("case", CASES, ids=[f"{c['route']}-{i}" for i, c in enumerate(CASES)])
def test_route_cases(case, monkeypatch, tmp_path):
    route_env.patch_corpus(monkeypatch)
    route_env.configure(monkeypatch, case, tmp_path / "registry.db")

    decision = answer_router.decide(_context(case["q"], mode=case["mode"]))

    assert decision.route == case["route"]


def test_extended_units_conversion_skips_basic_calc(settings_override, monkeypatch):
    settings_override({"calc.extended_units": True})

    def never(*_args):
        raise AssertionError("câu quy đổi không đi qua phép tính cơ bản")

    monkeypatch.setattr(answer_router.basic_calc, "try_basic_calc", never)
    ctx = _context("đổi 5 bar sang psi")
    assert answer_router._basic_calc(ctx) is None
    assert answer_router._unit_convert(ctx).route == "unit_convert"
