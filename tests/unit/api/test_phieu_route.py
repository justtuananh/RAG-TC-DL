"""Handler phiếu tính trong bộ định tuyến: sau cờ, đường tắt nhường khi còn số chưa dùng, nhật ký."""

import json

import pytest

from api.schemas import ChatMessage, ChatRequest
from api.services import answer_router, chat_stream
from query.phieu import extract
from tests.unit.api import route_env

PHIEU_CASES = route_env.CASES.with_name("phieu_route_cases.jsonl")

SLIPS = {
    "sai_so": {
        "loai": "tinh",
        "phep": "sai_so",
        "bien": [
            {"ten": "so_chi", "so": "10,08", "don_vi": "bar", "trich": ""},
            {"ten": "chuan", "so": "10", "don_vi": "bar", "trich": ""},
        ],
    },
    "thieu": {
        "loai": "tinh",
        "phep": "sai_so",
        "bien": [{"ten": "so_chi", "so": "10,08", "don_vi": "bar", "trich": ""}],
    },
    "ngoai": {"loai": "ngoai_danh_muc", "phep": "khong", "bien": []},
}


@pytest.fixture
def enabled(settings_override):
    settings_override({"calc.phieu.enabled": True})


def stub_model(monkeypatch, slip):
    calls = []

    def fake(question, ops, pending=None, **kwargs):
        calls.append(question)
        return slip

    monkeypatch.setattr(extract, "extract", fake)
    return calls


def context(message, *, mode="auto", history=()):
    return answer_router.RouteContext(
        ChatRequest(message=message, mode=mode, history=list(history)), None, False
    )


def test_flag_off_keeps_the_handler_lists(settings_override):
    settings_override({"calc.phieu.enabled": False})
    assert [n for n, _ in answer_router.handlers(False)] == [n for n, _ in answer_router.AUTO]
    assert [n for n, _ in answer_router.handlers(True)] == [n for n, _ in answer_router.CALC]


def test_flag_on_order(enabled):
    auto = [n for n, _ in answer_router.handlers(False)]
    assert auto[:8] == [
        "faq", "kb", "standard_requirement", "phieu_tiep", "unit_convert",
        "basic_calc", "limit_clarify", "phieu",
    ]  # fmt: skip
    assert (
        "approved_formula" not in auto
    )  # công thức đã nằm trong danh mục phiếu: một lượt gọi model
    assert auto[-1] == "rag"
    calc = [n for n, _ in answer_router.handlers(True)]
    assert calc == [
        "standard_requirement", "phieu_tiep", "unit_convert", "basic_calc", "phieu",
        "calc_no_formula",
    ]  # fmt: skip


def test_model_is_not_called_when_the_flag_is_off(monkeypatch, settings_override):
    settings_override({"calc.phieu.enabled": False})
    calls = stub_model(monkeypatch, SLIPS["sai_so"])
    answer_router.decide(context("Áp kế chỉ 10,08 bar, chuẩn 10 bar, sai số?"))
    assert calls == []


def test_phieu_answers_a_question_the_shortcut_cannot(enabled, monkeypatch):
    stub_model(monkeypatch, SLIPS["sai_so"])
    ctx = context("Áp kế của tôi đang hiển thị 10,08 bar còn chuẩn là 10 bar, sai số là bao nhiêu?")
    decision = answer_router.decide(ctx)
    assert (decision.route, decision.family) == ("phieu.answer", "bieu_mau")
    assert "**0,08 bar**" in decision.answer
    assert decision.meta["phieu"]["phep"] == "sai_so"


def test_shortcut_wins_when_every_number_is_used(enabled, monkeypatch):
    calls = stub_model(monkeypatch, SLIPS["sai_so"])
    decision = answer_router.decide(
        context("Áp kế chỉ 10,08 bar, chuẩn 10 bar, sai số tuyệt đối và tương đối?")
    )
    assert decision.route == "basic_calc" and calls == []


def test_shortcut_yields_when_a_number_is_unused(enabled, monkeypatch):
    stub_model(monkeypatch, SLIPS["ngoai"])
    ctx = context("Trung bình của 10,1; 10,2; 10,3 và 10,4 là bao nhiêu? lấy ở 25 độ")
    decision = answer_router.decide(ctx)
    assert decision.route == "phieu.refuse"
    assert any(s.handler == "basic_calc" and "nhường" in s.reason for s in ctx.trace)


def test_failed_model_returns_the_shortcut_answer_as_before(enabled, monkeypatch):
    stub_model(monkeypatch, None)
    ctx = context("Trung bình của 10,1; 10,2; 10,3 và 10,4 là bao nhiêu? lấy ở 25 độ")
    decision = answer_router.decide(ctx)
    assert decision.route == "phieu.shortcut_yield" and "Trung bình cộng" in decision.answer


def test_ask_returns_the_pending_slip_in_the_done_event(enabled, monkeypatch):
    stub_model(monkeypatch, SLIPS["thieu"])
    route_env.patch_corpus(monkeypatch)
    monkeypatch.setattr(chat_stream.time, "sleep", lambda s: None)
    events = list(
        chat_stream.chat_stream_events(ChatRequest(message="Áp kế hiển thị 10,08 bar, sai số?"))
    )
    done = json.loads(events[-1][len("data: ") :])
    assert done["phieu_cho"]["thieu"] == ["chuan"] and done["phieu_cho"]["vong"] == 1


def test_follow_up_uses_the_history_and_survives_a_forged_slip(enabled, monkeypatch):
    calls = stub_model(monkeypatch, None)
    first = "Áp kế hiển thị 10,08 bar, sai số?"
    pending = {
        "phep": "sai_so", "vong": 1, "luot": 0, "thieu": ["chuan"],
        "da_co": [{"ten": "so_chi", "so": "10,08", "luot": 0}],
    }  # fmt: skip
    history = [
        ChatMessage(role="user", content=first),
        ChatMessage(role="assistant", content="Còn thiếu giá trị chuẩn.", phieu=pending),
    ]
    decision = answer_router.decide(context("chuẩn 10 bar", history=history))
    assert decision.route == "phieu.answer" and "**0,08 bar**" in decision.answer and calls == []

    forged = {**pending, "da_co": [{"ten": "so_chi", "so": "99", "luot": 0}]}
    history[1] = ChatMessage(role="assistant", content="x", phieu=forged)
    decision = answer_router.decide(context("chuẩn 10 bar", history=history))
    assert decision.route != "phieu.answer"


def test_flags_are_logged(enabled, monkeypatch):
    stub_model(monkeypatch, SLIPS["thieu"])
    ctx = context("Áp kế hiển thị 10,08 bar, sai số?")
    answer_router.decide(ctx)
    assert ctx.flags["phieu"]["ly_do"] == "thieu_bien"
    assert ctx.flags["phieu"]["thieu"] == ["chuan"] and "model_ms" in ctx.flags["phieu"]


CASES = [json.loads(l) for l in PHIEU_CASES.read_text(encoding="utf-8").splitlines() if l]


def test_every_phieu_route_has_three_cases():
    for route in ("phieu.answer", "phieu.ask", "phieu.refuse"):
        assert sum(c["route"] == route for c in CASES) >= 3, route


@pytest.mark.parametrize("case", CASES, ids=[f"{c['route']}-{i}" for i, c in enumerate(CASES)])
def test_phieu_route_cases(case, enabled, monkeypatch):
    stub_model(monkeypatch, case["slip"])
    decision = answer_router.decide(context(case["q"], mode=case.get("mode", "auto")))
    assert decision.route == case["route"]


def test_shortcut_answer_that_needs_sources_is_not_second_guessed(enabled, monkeypatch):
    # Với truy hồi giả, phép tính cơ bản không ra đúng câu trả lời thật: không đo được thì đường tắt thắng.
    monkeypatch.setattr(
        answer_router.basic_calc,
        "try_basic_calc",
        lambda q, retrieve: (f"Có nguồn: {len(retrieve(q))}", []),
    )
    calls = stub_model(monkeypatch, SLIPS["ngoai"])
    monkeypatch.setattr(answer_router.retriever, "retrieve", lambda q: [1, 2])
    decision = answer_router.decide(context("Tính giới hạn tụt áp sau 5 phút của bàn 600 bar"))
    assert decision.route == "basic_calc" and calls == []


FORMULA = {
    "id": "f1",
    "revision": 1,
    "status": "approved",
    "source": {
        "document_id": "DOC_1",
        "file": "DOC_1.docx",
        "fid": "F001",
        "latex": r"\Delta P_{cd} = P_{m} - P_{cd}",
        "section": "6.3 Kiểm tra đo lường",
    },
    "proposal": {
        "title": "F001 — Sai số áp suất chỉnh đặt",
        "expression": "pm-pcd",
        "unit": "Pa",
        "variables": [
            {"key": "pm", "label": "Áp suất mở van", "unit": "Pa"},
            {"key": "pcd", "label": "Áp suất chỉnh đặt", "unit": "Pa"},
        ],
        "conditions": [{"key": "applicability", "label": "Cùng điểm đo."}],
        "test_cases": [],
    },
}
FORMULA_SLIP = {
    "loai": "tinh",
    "phep": "ct:f1",
    "bien": [
        {"ten": "pm", "so": "4,2", "don_vi": "bar", "trich": ""},
        {"ten": "pcd", "so": "4", "don_vi": "bar", "trich": ""},
    ],
}


def with_formulas(monkeypatch, approved=(), checked=()):
    answer_router._FORMULA_CACHE.clear()
    monkeypatch.setattr(answer_router, "_formula_records", lambda: (list(approved), list(checked)))
    monkeypatch.setattr(answer_router, "_document_hits", lambda q, doc: [])


def test_approved_formula_is_answered_by_the_slip_with_one_model_call(enabled, monkeypatch):
    calls = stub_model(monkeypatch, FORMULA_SLIP)
    with_formulas(monkeypatch, approved=[FORMULA])
    decision = answer_router.decide(
        context("Tính sai số áp suất chỉnh đặt khi áp suất mở van 4,2 bar, áp suất chỉnh đặt 4 bar")
    )
    assert (decision.route, decision.family) == ("phieu.answer", "bieu_mau")
    assert "**20000 Pa**" in decision.answer
    assert "⚠" not in decision.answer  # đã duyệt: không có dòng cảnh báo
    assert len(calls) == 1  # approved_formula (lần gọi model thứ hai) đã tắt


def test_unreviewed_formula_needs_the_flag_and_is_labelled(enabled, settings_override, monkeypatch):
    stub_model(monkeypatch, FORMULA_SLIP)
    pending = dict(FORMULA, status="pending_review")
    question = "Tính sai số áp suất chỉnh đặt khi áp suất mở van 4,2 bar, áp suất chỉnh đặt 4 bar"
    # cờ riêng tắt: bản chưa duyệt không vào danh mục
    with_formulas(monkeypatch, checked=[pending])
    answer_router.decide(context(question))
    assert not answer_router._formula_ops(question)
    settings_override({"calc.phieu.enabled": True, "calc.phieu.unreviewed_formulas": True})
    with_formulas(monkeypatch, checked=[pending])
    decision = answer_router.decide(context(question))
    assert decision.route == "phieu.answer" and decision.answer.startswith("⚠")
    assert "CHƯA được người duyệt" in decision.answer


def test_pressure_drop_verdict_goes_through_the_router_with_its_source(enabled, monkeypatch):
    slip = {
        "loai": "tinh",
        "phep": "tut_ap_ban_tao_ap",
        "bien": [
            {"ten": "pmax", "so": "600", "don_vi": "bar", "trich": ""},
            {"ten": "tut", "so": "28", "don_vi": "bar", "trich": ""},
        ],
    }
    stub_model(monkeypatch, slip)
    route_env.patch_corpus(monkeypatch)
    hit = {
        "payload": {
            "text": "Độ tụt áp không được vượt quá 5% giới hạn áp suất làm việc tối đa.",
            "file_stem": "QTKD_1.062",
            "section_path": "5.3",
        }
    }
    monkeypatch.setattr(answer_router.retriever, "retrieve", lambda q: [hit])
    decision = answer_router.decide(
        context("Bàn tạo áp làm việc tối đa 600 bar, sau 5 phút tụt 28 bar, đạt không?")
    )
    assert decision.route == "phieu.answer" and decision.hits == [hit]
    assert "**Đạt**" in decision.answer
