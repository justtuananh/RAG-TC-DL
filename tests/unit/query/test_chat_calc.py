"""Tính trong chat bằng công thức đã duyệt."""

import json
from decimal import Decimal

import pytest

from core.settings_loader import get_settings
from formula_lab.engine import Invalid
from llm import generator
from query import chat_calc


def _formula(fid="F-1", title="Sai số áp suất chỉnh đặt", expression="pm-pcd", unit="Pa"):
    return {
        "id": fid,
        "revision": 3,
        "status": "approved",
        "source": {"file": "QTKD_1.061_2021_ND_V2.docx", "section": "6.3"},
        "proposal": {
            "title": title,
            "expression": expression,
            "unit": unit,
            "variables": [
                {"key": "pm", "label": "Áp suất mở van", "unit": "Pa", "min": 0},
                {"key": "pcd", "label": "Áp suất chỉnh đặt", "unit": "Pa", "min": 0},
            ],
            "conditions": [{"key": "applicability", "label": "Van thuộc phạm vi QTKĐ 1.061."}],
        },
    }


def _gamma():
    return {
        "id": "F037",
        "revision": 1,
        "status": "approved",
        "source": {"file": "QTKD_1.042_2009.docx", "section": "6.3.2.4", "document_id": "D1042"},
        "proposal": {
            "title": "Độ lặp lại γ (2)",
            "expression": "delta_max-delta_min",
            "unit": "%",
            "variables": [
                {"key": "delta_max", "label": "Sai số tương đối lớn nhất", "unit": "%"},
                {"key": "delta_min", "label": "Sai số tương đối nhỏ nhất", "unit": "%"},
            ],
            "conditions": [],
        },
    }


class FakeRegistry:
    def __init__(self, formulas, fail=None):
        self.formulas, self.fail, self.calls = formulas, fail, []

    def approved(self):
        return self.formulas

    def compute(self, fid, revision, inputs, confirmations):
        self.calls.append((fid, revision, inputs, confirmations))
        if self.fail:
            raise self.fail
        pm = float(inputs["pm"]["value"]) * {"bar": 1e5, "Pa": 1}[inputs["pm"]["unit"]]
        pcd = float(inputs["pcd"]["value"]) * {"bar": 1e5, "Pa": 1}[inputs["pcd"]["unit"]]
        return {"status": "ok", "value": str(round(pm - pcd)), "unit": "Pa"}


def _llm(monkeypatch, payload):
    monkeypatch.setattr(generator, "chat_once", lambda *a, **k: json.dumps(payload))


Q = "Van an toàn có áp suất chỉnh đặt Pcd = 40 bar, áp suất mở van Pm = 42 bar. Tính sai số áp suất chỉnh đặt."
# Cùng số liệu nhưng không có dấu "=": phải đi qua LLM trích số.
Q_TEXT = (
    "Van an toàn có áp suất chỉnh đặt 40 bar, áp suất mở van 42 bar. Tính sai số áp suất chỉnh đặt."
)


def test_no_calculation_intent_returns_none(monkeypatch):
    assert (
        chat_calc.try_calc(
            "Sai số cho phép của áp suất chỉnh đặt là bao nhiêu?",
            registry=FakeRegistry([_formula()]),
        )
        is None
    )


def test_no_approved_formula_returns_none(monkeypatch):
    assert chat_calc.try_calc(Q, registry=FakeRegistry([])) is None


def test_computes_with_approved_formula(monkeypatch):
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "42", "unit": "bar"}, "pcd": {"value": "40", "unit": "bar"}}},
    )
    reg = FakeRegistry([_formula()])
    out = chat_calc.try_calc(Q, registry=reg)
    assert out.kind == "answer"
    assert "kết quả = 200000 Pa (= 2 bar = 0,2 MPa)" in out.block
    assert reg.calls[0][3] == {"applicability": True}
    assert "Van thuộc phạm vi QTKĐ 1.061." in out.block


def test_value_not_in_question_is_discarded_then_asks(monkeypatch):
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "99", "unit": "bar"}, "pcd": {"value": "40", "unit": "bar"}}},
    )
    out = chat_calc.try_calc(Q_TEXT, registry=FakeRegistry([_formula()]))
    assert (
        out.kind == "ask"
        and "Áp suất mở van" in out.text
        and "Áp suất chỉnh đặt" not in out.text.split("Còn thiếu")[1]
    )


def test_missing_variable_asks(monkeypatch):
    _llm(monkeypatch, {"F1": {"pcd": {"value": "40", "unit": "bar"}, "pm": None}})
    out = chat_calc.try_calc(
        "Áp suất chỉnh đặt 40 bar, hãy tính sai số áp suất chỉnh đặt.",
        registry=FakeRegistry([_formula()]),
    )
    assert out.kind == "ask" and "pm" in out.text


def test_engine_rejection_is_reported(monkeypatch):
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "42", "unit": "bar"}, "pcd": {"value": "40", "unit": "bar"}}},
    )
    out = chat_calc.try_calc(
        Q, registry=FakeRegistry([_formula()], fail=Invalid("Đơn vị không tương thích: pm"))
    )
    assert out.kind == "invalid" and "không hợp lệ" in out.text


def test_llm_failure_means_fallback(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("down")

    monkeypatch.setattr(generator, "chat_once", boom)
    assert chat_calc.try_calc(Q_TEXT, registry=FakeRegistry([_formula()])) is None


def test_unrelated_formula_is_not_selected(monkeypatch):
    other = _formula(fid="F-2", title="Dung tích bình", expression="500-vd")
    other["proposal"]["variables"] = [
        {"key": "vd", "label": "Nước còn lại trong ống đong", "unit": "mL"}
    ]
    called = []
    monkeypatch.setattr(generator, "chat_once", lambda *a, **k: called.append(1) or "{}")
    assert chat_calc.try_calc(Q, registry=FakeRegistry([other])) is None
    assert called == []


# --- Test chức năng tính toán 2026-11-30 (KB4) ---


def test_title_only_question_asks_for_all_inputs():
    """ "Tính <tên công thức>" chưa có số: hỏi lại đủ số liệu thay vì để model tự tính từ ví dụ trong tài liệu."""
    out = chat_calc.try_calc("Tính sai số áp suất chỉnh đặt", registry=FakeRegistry([_formula()]))
    assert out.kind == "ask" and out.text.startswith(chat_calc.ASK_PREFIX)
    assert "(pm)" in out.text and "(pcd)" in out.text


def test_explain_question_is_left_to_rag():
    reg = FakeRegistry([_formula()])
    assert (
        chat_calc.try_calc("Cách tính sai số áp suất chỉnh đặt như thế nào?", registry=reg) is None
    )


def test_follow_up_with_values_completes_the_previous_question(monkeypatch):
    reg = FakeRegistry([_formula()])
    ask = chat_calc.try_calc("Tính sai số áp suất chỉnh đặt", registry=reg)
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "42", "unit": "bar"}, "pcd": {"value": "40", "unit": "bar"}}},
    )
    out = chat_calc.try_calc(
        "áp suất mở van 42 bar, áp suất chỉnh đặt 40 bar",
        prior=("Tính sai số áp suất chỉnh đặt", ask.text),
        registry=reg,
    )
    assert out.kind == "answer" and "200000 Pa" in out.block


def test_values_compare_by_number_and_keep_sign(monkeypatch):
    """ "0.30" khớp model trả "0.3"; model bỏ dấu âm thì vẫn lấy số âm có trong câu hỏi."""
    reg = FakeRegistry([_formula()])
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "0.3", "unit": "bar"}, "pcd": {"value": "0.5", "unit": "bar"}}},
    )
    chat_calc.try_calc(
        "Tính sai số áp suất chỉnh đặt khi áp suất mở van 0.30 bar, áp suất chỉnh đặt -0.5 bar",
        registry=reg,
    )
    inputs = reg.calls[0][2]
    assert inputs["pm"] == {"value": "0.3", "unit": "bar"}
    assert inputs["pcd"] == {"value": "-0.5", "unit": "bar"}


def test_value_converted_by_the_model_is_mapped_back_to_the_question(monkeypatch):
    """Model tự đổi 4.2 bar -> 420000 Pa: lấy lại số và đơn vị nguyên văn trong câu hỏi, bộ tính tự quy đổi."""
    reg = FakeRegistry([_formula()])
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "420000", "unit": "Pa"}, "pcd": {"value": "400000", "unit": "Pa"}}},
    )
    chat_calc.try_calc(
        "Tính sai số áp suất chỉnh đặt khi áp suất mở van 4.2 bar, áp suất chỉnh đặt 4 bar",
        registry=reg,
    )
    assert reg.calls[0][2] == {
        "pm": {"value": "4.2", "unit": "bar"},
        "pcd": {"value": "4", "unit": "bar"},
    }


def test_dimensionless_values_are_extracted(monkeypatch):
    f = _formula(title="Độ lệch", expression="x_tb - x_ref", unit="1")
    f["proposal"]["variables"] = [
        {"key": "x_tb", "label": "Giá trị trung bình", "unit": "1"},
        {"key": "x_ref", "label": "Giá trị quy chiếu", "unit": "1"},
    ]
    reg = FakeRegistry([f])
    reg.compute = lambda *a: {"status": "ok", "value": "-0.8", "unit": "1"}
    _llm(
        monkeypatch,
        {
            "F1": {
                "x_tb": {"value": "99.2", "unit": None},
                "x_ref": {"value": "100.0", "unit": None},
            }
        },
    )
    out = chat_calc.try_calc(
        "Tính độ lệch khi giá trị trung bình 99.2 và giá trị quy chiếu 100.0", registry=reg
    )
    assert out.kind == "answer" and "-0,8" in out.block


def test_ask_text_keeps_the_closing_sentence_out_of_the_list():
    """Markdown: dòng ngay sau gạch đầu dòng bị nối vào mục cuối; câu kết phải cách bằng dòng trống."""
    from query.chat_calc import _ask

    f = {
        'proposal': {'title': 'Áp suất thủy tĩnh'},
        'source': {'file': 'T09.docx'},
    }
    text = _ask(f, [{'key': 'h', 'label': 'Chiều cao', 'unit': 'm'}]).text
    assert '- Chiều cao (h), đơn vị m\n\nVui lòng' in text


def _llm_by_line(monkeypatch, by_number):
    """Model trích theo dòng: trả số liệu của dòng có chứa số khoá trong ``by_number``."""

    def chat_once(messages, **kwargs):
        question = messages[-1]["content"].split("\n\nCông thức:")[0]
        for number, payload in by_number.items():
            if number in question:
                return json.dumps(payload)
        return "{}"

    monkeypatch.setattr(generator, "chat_once", chat_once)


BOTH = {"F1": {"pm": {"value": "42", "unit": "bar"}, "pcd": {"value": "40", "unit": "bar"}}}


def test_correction_recomputes_with_the_new_value(monkeypatch):
    _llm_by_line(
        monkeypatch, {"42 bar": BOTH, "44": {"F1": {"pm": {"value": "44", "unit": "bar"}}}}
    )
    reg = FakeRegistry([_formula()])
    out = chat_calc.try_calc(
        "Nhầm, áp suất mở van là 44 bar, tính lại",
        history=[(Q, "kết quả = 200000 Pa")],
        registry=reg,
    )
    assert out.kind == "answer" and out.recheck
    assert reg.calls[-1][2]["pm"] == {"value": "44", "unit": "bar"} and "400000 Pa" in out.block


def test_reported_wrong_answer_is_recomputed_from_the_original_values(monkeypatch):
    _llm_by_line(monkeypatch, {"42 bar": BOTH})
    reg = FakeRegistry([_formula()])
    wrong = "Sai số = 42 - 40 = 2000 Pa"
    out = chat_calc.try_calc(
        "Kết quả sai rồi, tính lại giúp tôi", history=[(Q, wrong)], registry=reg
    )
    assert out.kind == "answer" and out.recheck and "200000 Pa" in out.block


def test_result_claimed_by_the_user_is_not_taken_as_an_input(monkeypatch):
    _llm_by_line(
        monkeypatch, {"42 bar": BOTH, "2 kg": {"F1": {"pm": {"value": "2", "unit": "kg"}}}}
    )
    reg = FakeRegistry([_formula()])
    out = chat_calc.try_calc("Sai rồi, phải là 2 kg chứ", history=[(Q, "200000 Pa")], registry=reg)
    assert out.recheck and reg.calls[-1][2]["pm"] == {"value": "42", "unit": "bar"}


def test_new_question_about_sai_so_is_not_a_correction():
    cfg = chat_calc.get_settings().calc
    assert (
        chat_calc._recheck_chain("Tính sai số áp suất chỉnh đặt", [(Q, "200000 Pa")], cfg) is None
    )
    assert (
        chat_calc._recheck_chain("Kết quả sai rồi", [("Áp suất chỉnh đặt là gì?", "...")], cfg)
        is None
    )


def test_correction_chain_reaches_back_over_earlier_corrections():
    cfg = chat_calc.get_settings().calc
    turns = [(Q, "200000 Pa"), ("Nhầm, áp suất mở van 44 bar, tính lại", "400000 Pa")]
    chain = chat_calc._recheck_chain("Sửa lại áp suất chỉnh đặt 41 bar", turns, cfg)
    assert chain == [Q, turns[1][0], "Sửa lại áp suất chỉnh đặt 41 bar"]


def test_single_value_wrapped_in_a_list_is_unwrapped(monkeypatch):
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": [42], "unit": "bar"}, "pcd": {"value": ["-40"], "unit": "bar"}}},
    )
    out = chat_calc.try_calc(Q, registry=FakeRegistry([_formula()]))
    assert out.kind == "answer" and "200000 Pa" in out.block


# --- Công thức nói tới thiết bị bằng mã có chữ và số ("PLT200" / "PLT-200") ---


def _mean_formula():
    return {
        "id": "F-mean",
        "revision": 2,
        "status": "approved",
        "source": {"file": "QTHC_1.025.docx", "section": "5.3.1", "document_id": "QTHC_1.025"},
        "proposal": {
            "title": "Giá trị trung bình số đọc trên takhomet chuẩn x̄c (1) - QTHC 1.025:2009",
            "expression": "mean(x_ci)",
            "unit": "r/min",
            "variables": [
                {
                    "key": "x_ci",
                    "label": "Số đọc của lần đo thứ i trên takhomet chuẩn PLT-200 (i = 1..n)",
                    "unit": "r/min",
                    "kind": "series",
                }
            ],
            "conditions": [{"key": "c1", "label": "Hiệu chuẩn theo QTHC 1.025:2009."}],
        },
    }


def _regression_formula():
    """Công thức khác cũng nói "giá trị trung bình" (từ chung) nhưng không phải câu được hỏi."""
    return {
        "id": "F-reg",
        "revision": 1,
        "status": "approved",
        "source": {"file": "QTKD_1.190.docx", "section": "D", "document_id": "QTKD_1.190"},
        "proposal": {
            "title": "Hệ số chặn a của đường hồi quy (D.5) - QTKĐ 1.190",
            "expression": "ybar - b*xbar",
            "unit": "1",
            "variables": [
                {"key": "ybar", "label": "Giá trị trung bình", "unit": "1"},
                {"key": "b", "label": "Hệ số góc", "unit": "1"},
                {"key": "xbar", "label": "Giá trị trung bình", "unit": "1"},
            ],
            "conditions": [{"key": "c1", "label": "Phụ lục D."}],
        },
    }


PLT = (
    "Khi đo đạc, giá trị hiển thị trên PLT200 lần lượt có giá trị là: 200, 200.2, 200.1, 200.3, "
    "200.4. Tính giá trị trung bình số đọc trên PLT200"
)


def _ph_mean_formula():
    """Tên ngắn trùng gần hết từ chung của câu hỏi ("giá trị ... trung bình"): đủ ngưỡng tên nhưng sai thiết bị."""
    return {
        "id": "F-ph",
        "revision": 1,
        "status": "approved",
        "source": {"file": "QTKD_1.107.docx", "section": "5", "document_id": "QTKD_1.107"},
        "proposal": {
            "title": "Giá trị đo trung bình Ȳ (3) - QTKĐ 1.107:2018",
            "expression": "mean(y)",
            "unit": "pH",
            "variables": [
                {
                    "key": "y",
                    "label": "Giá trị đo thứ i Y_i (đo tối thiểu 05 lần liên tiếp)",
                    "unit": "pH",
                    "kind": "series",
                }
            ],
            "conditions": [{"key": "c1", "label": "QTKĐ 1.107."}],
        },
    }


def test_device_code_without_dash_matches_the_formula_and_ranks_first():
    cfg = chat_calc.get_settings().calc
    pool = [_regression_formula(), _ph_mean_formula(), _mean_formula()]
    assert chat_calc._rank(PLT, pool, cfg)[0]["id"] == "F-mean"


def test_document_code_in_the_title_does_not_count_against_a_title_match():
    cfg = chat_calc.get_settings().calc
    question = "Tính giá trị trung bình số đọc trên takhomet chuẩn"
    f = _mean_formula()
    f["proposal"]["variables"][0]["label"] = "Số đọc lần thứ i"
    assert chat_calc._rank(question, [f], cfg) == [f]


# --- Công thức phù hợp nhưng chưa duyệt: chat chỉ ra để quản trị mở và duyệt ---


class PendingRegistry:
    def __init__(self, pending):
        self._pending = pending

    def pending(self):
        return self._pending


def test_pending_matches_finds_unapproved_formula_for_a_calculation_request():
    f = dict(_mean_formula(), status="pending_review")
    assert chat_calc.pending_matches(PLT, registry=PendingRegistry([f])) == [f]


def test_pending_matches_ignores_questions_that_are_not_calculations():
    reg = PendingRegistry([dict(_mean_formula(), status="pending_review")])
    assert (
        chat_calc.pending_matches("Giá trị trung bình số đọc trên PLT200 là gì?", registry=reg)
        == []
    )
    assert (
        chat_calc.pending_matches("Cách tính giá trị trung bình số đọc trên PLT200", registry=reg)
        == []
    )


def test_pending_matches_survives_an_unreadable_registry():
    class Broken:
        def pending(self):
            raise OSError("disk")

    assert chat_calc.pending_matches(PLT, registry=Broken()) == []


def _auto_draft(context, latex="u_{ai}=\\sqrt{S_{a}^{2}+S_{b}^{2}}", fid="F012"):
    """Bản nháp tự tạo lúc xử lý tài liệu: tên chung "Fxxx — mục", chưa có nhãn biến."""
    return {
        "id": f"id-{fid}",
        "status": "pending_review",
        "source": {"fid": fid, "latex": latex, "context": context, "document_id": "QTKD_1.190"},
        "proposal": {"title": f"{fid} — Đánh giá độ không đảm bảo đo", "variables": []},
    }


UA_CONTEXT = (
    "Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:\n\n"
    "$ u_{ai}=\\sqrt{S_{a}^{2}+S_{b}^{2}} $\n\ntrong đó:\n\nSa là độ lệch chuẩn của a;"
)


def test_auto_draft_is_found_by_the_lead_in_sentence_of_the_document():
    draft = _auto_draft(UA_CONTEXT)
    question = "Tính độ không đảm bảo đo kiểu A tại điểm đo thứ i với Sa = 0,2 và Sb = 0,1"
    [found] = chat_calc.pending_matches(question, registry=PendingRegistry([draft]))
    assert found["id"] == draft["id"]
    # Tên hiển thị lấy từ câu dẫn của tài liệu, bỏ đuôi "được tính theo công thức".
    assert found["proposal"]["title"] == "Độ không đảm bảo đo kiểu A tại điểm đo thứ i"


def test_auto_draft_is_not_offered_for_an_unrelated_calculation():
    draft = _auto_draft(UA_CONTEXT)
    question = "Tính giá trị trung bình số đọc trên PLT200: 200, 200.2"
    assert chat_calc.pending_matches(question, registry=PendingRegistry([draft])) == []


def test_auto_draft_without_latex_uses_the_line_before_its_placeholder():
    context = "Hệ số hiệu chính nhiệt độ được tính theo công thức (3):\n\n⟦F020⟧ (3)\n\ntrong đó:"
    draft = _auto_draft(context, latex="", fid="F020")
    question = "Tính hệ số hiệu chính nhiệt độ khi t = 25 °C"
    [found] = chat_calc.pending_matches(question, registry=PendingRegistry([draft]))
    assert found["proposal"]["title"] == "Hệ số hiệu chính nhiệt độ"


def test_auto_draft_name_drops_the_leading_symbol_of_a_definition_line():
    context = (
        "a là khối lượng riêng của không khí được tính theo công thức (3):\n\n$ \\rho_{a}=P/T $"
    )
    draft = _auto_draft(context, latex="\\rho_{a}=P/T", fid="F003")
    question = "Tính khối lượng riêng của không khí khi P = 1013 hPa"
    [found] = chat_calc.pending_matches(question, registry=PendingRegistry([draft]))
    assert found["proposal"]["title"] == "Khối lượng riêng của không khí"


def test_custom_unit_of_the_formula_is_accepted(monkeypatch):
    """Đơn vị người duyệt gõ tay ("r/min") không có trong bảng UNITS nhưng đúng đơn vị của biến: vẫn nhận."""
    _llm(
        monkeypatch,
        {"F1": {"x_ci": {"value": ["200", "200.2", "200.1", "200.3", "200.4"], "unit": "r/min"}}},
    )
    seen = []

    class Reg:
        def approved(self):
            return [_mean_formula()]

        def compute(self, fid, revision, inputs, confirmations):
            seen.append(inputs)
            return {"status": "ok", "value": "200.2", "unit": "r/min"}

    out = chat_calc.try_calc(PLT, registry=Reg())
    assert out.kind == "answer" and "200,2 r/min" in out.block
    assert seen == [
        {"x_ci": {"value": ["200", "200.2", "200.1", "200.3", "200.4"], "unit": "r/min"}}
    ]


def test_custom_unit_that_differs_from_the_formula_is_dropped(monkeypatch):
    _llm(monkeypatch, {"F1": {"x_ci": {"value": ["200", "200.2"], "unit": "vòng/giây"}}})

    class Reg:
        def approved(self):
            return [_mean_formula()]

    # Không nhận số với đơn vị khác loại: không tính, để luồng chat hướng dẫn như cũ.
    assert chat_calc.try_calc(PLT, registry=Reg()) is None


# --- Đại lượng được hỏi phải là đại lượng công thức tính ---


def test_formula_for_another_quantity_is_not_used():
    """Hỏi độ lệch chuẩn của số đọc: công thức trung bình số đọc khớp nhãn biến nhưng tính đại lượng khác."""
    cfg = chat_calc.get_settings().calc
    question = "Tính độ lệch chuẩn của số đọc trên takhomet chuẩn với 5 lần đo 1000, 1000.2, 999.8"
    assert chat_calc._rank(question, [_mean_formula()], cfg) == []


def test_asked_quantity_named_in_the_title_still_matches():
    cfg = chat_calc.get_settings().calc
    assert chat_calc._rank(PLT, [_mean_formula()], cfg)[0]["id"] == "F-mean"
    assert chat_calc._rank(Q, [_formula()], cfg)[0]["id"] == "F-1"


def test_question_without_a_named_quantity_is_not_filtered():
    cfg = chat_calc.get_settings().calc
    question = "Áp suất mở van Pm = 42 bar, áp suất chỉnh đặt Pcd = 40 bar, tính giúp"
    assert chat_calc._rank(question, [_formula()], cfg)[0]["id"] == "F-1"


def test_asked_quantity_ignores_conclusion_and_counting_words():
    assert chat_calc._asked_quantity("Tính sai số và kết luận") == {"sai", "so"}
    assert chat_calc._asked_quantity("Tính trung bình ba lần đo 10,02; 10,05 bar") == {
        "trung",
        "binh",
    }
    assert chat_calc._asked_quantity("Tính giúp tôi sai số áp suất chỉnh đặt nếu Pm = 42 bar") == {
        "sai",
        "so",
        "ap",
        "suat",
        "chinh",
        "dat",
    }


def test_asked_quantity_stops_at_the_second_quantity():
    assert chat_calc._asked_quantity("Tính sai số tuyệt đối và sai số tương đối") == {
        "sai",
        "so",
        "tuyet",
        "doi",
    }


@pytest.mark.parametrize(
    "q",
    [
        "Cho δmax=0.2;δmin=0.1.Tính giá trị γ?",
        "Tính γ với δ_max = 0,2 % và δ_min = 0,1 %",
        "δ max = 0.2; δ min = 0.1. Tính độ lặp lại γ",
    ],
)
def test_greek_symbols_select_the_formula(q):
    f = _gamma()
    assert chat_calc._rank(q, [f], get_settings().calc) == [f]


def test_capital_delta_matches_delta_key():
    # tên và nhãn cố ý không có trong câu: chỉ khớp được qua khoá delta_p (ΔP) và p_thu (Pthu)
    f = _formula(title="Hệ số rò rỉ", expression="delta_p/p_thu*100", unit="%")
    f["proposal"]["variables"] = [
        {"key": "delta_p", "label": "Độ tụt áp", "unit": "bar"},
        {"key": "p_thu", "label": "Áp suất thử", "unit": "bar"},
    ]
    assert chat_calc._rank("Cho ΔP=0.5 bar, Pthu=10 bar. Tính K", [f], get_settings().calc) == [f]


def test_other_greek_letters_do_not_select_the_formula():
    assert chat_calc._rank("Cho σ=0.2; τ=0.1. Tính γ", [_gamma()], get_settings().calc) == []


def test_extract_prompt_shows_the_greek_symbol(monkeypatch):
    prompts = []
    monkeypatch.setattr(
        generator, "chat_once", lambda msgs, **k: prompts.append(msgs[-1]["content"]) or "{}"
    )
    chat_calc._extract("Tính độ lặp lại", [_gamma()], get_settings().calc)
    assert "δ_max" in prompts[0] and "δ_min" in prompts[0]


class GammaRegistry(FakeRegistry):
    def compute(self, fid, revision, inputs, confirmations):
        self.calls.append((fid, revision, inputs, confirmations))
        a, b = Decimal(inputs["delta_max"]["value"]), Decimal(inputs["delta_min"]["value"])
        return {"status": "ok", "value": str(a - b), "unit": "%"}


def _no_llm(monkeypatch):
    def fail(*a, **k):
        raise AssertionError("đủ 'ký hiệu = số' thì không gọi LLM")

    monkeypatch.setattr(generator, "chat_once", fail)


def test_assigned_symbols_compute_without_llm(monkeypatch):
    _no_llm(monkeypatch)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc("Cho δmax=0.2;δmin=0.1.Tính giá trị γ?", registry=reg)
    assert out.kind == "answer" and "0,1 %" in out.block
    assert reg.calls[0][2] == {
        "delta_max": {"value": "0.2", "unit": "%"},
        "delta_min": {"value": "0.1", "unit": "%"},
    }


def test_assigned_symbols_with_decimal_comma_and_unit(monkeypatch):
    _no_llm(monkeypatch)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc("δ_max = 0,2 %; δ_min = 0,1 %. Tính γ", registry=reg)
    assert out.kind == "answer" and reg.calls[0][2]["delta_max"]["value"] == "0.2"


def test_percent_variable_takes_its_unit_when_the_question_has_none(monkeypatch):
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": "0.2", "unit": None},
                "delta_min": {"value": "0.1", "unit": None},
            }
        },
    )
    out = chat_calc.try_calc(
        "Tính độ lặp lại với sai số tương đối lớn nhất 0.2, nhỏ nhất 0.1",
        registry=GammaRegistry([_gamma()]),
    )
    assert out.kind == "answer" and "0,1 %" in out.block


def test_pressure_without_unit_asks_instead_of_guessing(monkeypatch):
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "42", "unit": None}, "pcd": {"value": "40", "unit": None}}},
    )
    reg = FakeRegistry([_formula()])
    out = chat_calc.try_calc("Pcd = 40, Pm = 42. Tính sai số áp suất chỉnh đặt", registry=reg)
    assert out.kind == "ask" and reg.calls == []


def test_matched_formula_with_no_usable_values_asks(monkeypatch):
    _llm(monkeypatch, {})
    out = chat_calc.try_calc("Tính độ lặp lại γ với 0.2 và 0.1", registry=GammaRegistry([_gamma()]))
    assert out.kind == "ask"


def test_llm_failure_does_not_matter_when_all_values_are_assigned(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("down")

    monkeypatch.setattr(generator, "chat_once", boom)
    out = chat_calc.try_calc(Q, registry=FakeRegistry([_formula()]))
    assert out.kind == "answer"


def test_key_inside_letter_digit_token_still_ranks(monkeypatch):
    f = _formula(title="Công thức X", expression="pm")
    f["proposal"]["variables"] = [{"key": "pm", "label": "Đại lượng", "unit": "Pa"}]
    got = chat_calc._rank("Pm100 là 5, tính.", [f], get_settings().calc)
    assert [x["id"] for x in got] == ["F-1"]


def _x_var(unit="1"):
    return [{"key": "x", "label": "Đại lượng x", "unit": unit}]


@pytest.mark.parametrize(
    "text",
    ["x = 1/2", "x = 5 × 10^-3", "x = 0,2 ± 0,1", "x = 0,1-0,2", "x = 0,1 - 0,2", "x = 2 x 3"],
)
def test_assigned_skips_compound_right_hand_side(text):
    assert chat_calc._assigned(text, _x_var()) == {}


def test_compound_value_goes_to_llm_not_silently_wrong(monkeypatch):
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": "0.2", "unit": None},
                "delta_min": {"value": "0.1", "unit": None},
            }
        },
    )
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc("δmax = 0,1-0,2; δmin = 0,1. Tính γ", registry=reg)
    assert reg.calls == [] or reg.calls[0][2]["delta_max"]["value"] != "0.1"
    assert out is None or out.kind in ("ask", "answer")


def test_assigned_reads_sign_and_vietnamese_numbers():
    pa = [{"key": "pm", "label": "Áp suất", "unit": "Pa"}]
    assert chat_calc._assigned("Pm = -3 bar", pa) == {"pm": ("-3", "bar")}
    assert chat_calc._assigned("x = 1 400", _x_var()) == {"x": ("1400", "1")}
    # "1.400" một nhóm, không có bằng chứng dấu chấm thập phân: mơ hồ (ruling F-I2), không đọc thành 1400.
    assert chat_calc._assigned("x = 1.400", _x_var()) == {}
    assert chat_calc._assigned("x = 1.400.000", _x_var()) == {"x": ("1400000", "1")}
    assert chat_calc._assigned("x = 0,2.", _x_var()) == {"x": ("0.2", "1")}
    assert chat_calc._assigned("x=0.1.Tính", _x_var()) == {"x": ("0.1", "1")}


def test_assigned_ignores_false_positive_left_hand_sides():
    assert chat_calc._assigned("Theo QTKĐ 1.061:2021 hãy tính", _x_var()) == {}
    assert chat_calc._assigned("lần 2: 0,5", _x_var()) == {}


def _llm_banned(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("down")

    monkeypatch.setattr(generator, "chat_once", boom)


@pytest.mark.parametrize(
    "q",
    [
        "Cho δmax = 0,2 – 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 ÷ 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 − 0,05; δmin = 0,1. Tính γ",
    ],
)
def test_range_expression_or_repeated_symbol_is_not_computed(monkeypatch, q):
    _llm_banned(monkeypatch)
    out = chat_calc.try_calc(q, registry=GammaRegistry([_gamma()]))
    assert out is None or out.kind != "answer"


@pytest.mark.parametrize(
    "q, vals",
    [
        ("Tính γ khi δmax = −0,1 và δmin = −0,3", ("-0.1", "-0.3")),
        ("Tính γ khi δmax = −0,15 % và δmin = −0,35 %", ("-0.15", "-0.35")),
    ],
)
def test_unicode_minus_keeps_the_sign(monkeypatch, q, vals):
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": vals[0], "unit": None},
                "delta_min": {"value": vals[1], "unit": None},
            }
        },
    )
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(q, registry=reg)
    assert out.kind == "answer" and "0,2 %" in out.summary and "-0,2 %" not in out.summary
    assert reg.calls[0][2]["delta_max"]["value"] == vals[0]


def test_assigned_reads_unicode_minus_and_keeps_dash_range_out():
    assert chat_calc._assigned("x = −0,15", _x_var()) == {"x": ("-0.15", "1")}
    assert chat_calc._assigned("x = –0,15", _x_var()) == {"x": ("-0.15", "1")}
    assert chat_calc._assigned("x = 0,2 – 0,3", _x_var()) == {}
    assert chat_calc._assigned("x = 0,2 — 0,3", _x_var()) == {}


def test_assigned_same_symbol_twice_same_value_is_kept():
    assert chat_calc._assigned("x = 0,2; x = 0.2", _x_var()) == {"x": ("0.2", "1")}
    assert chat_calc._assigned("x = 0,2; x = 0,3", _x_var()) == {}


@pytest.mark.parametrize("pick", ["0.2", "0.3"])
def test_symbol_assigned_two_values_asks_even_when_llm_picks_one(monkeypatch, pick):
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": pick, "unit": None},
                "delta_min": {"value": "0.1", "unit": None},
            }
        },
    )
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc("Cho lần 1: δmax=0.2; lần 2: δmax=0.3; δmin=0.1. Tính γ", registry=reg)
    assert out.kind == "ask" and reg.calls == []


@pytest.mark.parametrize(
    "q",
    [
        "Cho δmax = 0,2 – 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 ÷ 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 − 0,05; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 – hãy tính; δmin = 0,1. Tính γ",
    ],
)
def test_compound_right_hand_side_asks_even_when_llm_returns_leading_number(monkeypatch, q):
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": "0.2", "unit": None},
                "delta_min": {"value": "0.1", "unit": None},
            }
        },
    )
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(q, registry=reg)
    assert out.kind == "ask" and reg.calls == []


def test_customer_sentence_still_reads_deterministically_after_guard_change(monkeypatch):
    _no_llm(monkeypatch)
    out = chat_calc.try_calc(
        "Cho δmax=0.2;δmin=0.1.Tính giá trị γ?", registry=GammaRegistry([_gamma()])
    )
    assert out.kind == "answer" and "0,1 %" in out.block


@pytest.mark.parametrize(
    "q",
    [
        "- δmax = 0,2\n- δmin = 0,1. Tính γ?",
        "+ δmax = 0,2\n+ δmin = 0,1. Tính γ?",
        "– δmax = 0,2\n– δmin = 0,1. Tính γ?",
        "1) δmax = 0,2;\n2) δmin = 0,1. Tính γ?",
    ],
)
def test_one_assignment_per_line_computes_without_llm(monkeypatch, q):
    _no_llm(monkeypatch)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(q, registry=reg)
    assert out.kind == "answer" and "0,1 %" in out.block


# --- Duyệt toàn nhánh lần cuối (final-rulings.md) ---


def _gamma_llm(monkeypatch, dmax, dmin):
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": dmax, "unit": None},
                "delta_min": {"value": dmin, "unit": None},
            }
        },
    )


@pytest.mark.parametrize(
    "q, result",
    [
        # G2: "0.125" cho biết dấu chấm là thập phân, nên "1.250" là 1,25.
        ("Cho δmax=1.250;δmin=0.125.Tính giá trị γ?", "1,125 %"),
        ("Cho δmax=1.25;δmin=0.125. Tính γ", "1,125 %"),
        ("Cho δmax=10.250;δmin=10.2. Tính γ", "0,05 %"),
    ],
)
def test_dot_decimal_evidence_reads_three_digit_fraction_as_decimal(monkeypatch, q, result):
    _no_llm(monkeypatch)
    out = chat_calc.try_calc(q, registry=GammaRegistry([_gamma()]))
    assert out.kind == "answer" and result in out.summary


@pytest.mark.parametrize(
    "q, picks",
    [
        ("Cho δmax=2.125;δmin=1.375.Tính γ", ("2.125", "1.375")),  # G2b
        ("Cho δmax = 1.250; δmin = 1.125. Tính γ", ("1.250", "1.125")),
        ("Tính γ với sai số tương đối lớn nhất 1.250 và nhỏ nhất 1.125", ("1.250", "1.125")),
        ("Tính γ với sai số tương đối lớn nhất 1.250 và nhỏ nhất 1.125", ("1250", "1125")),
    ],
)
def test_ambiguous_dot_asks_instead_of_guessing(monkeypatch, q, picks):
    _gamma_llm(monkeypatch, *picks)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(q, registry=reg)
    assert out.kind == "ask" and reg.calls == []


@pytest.mark.parametrize(
    "q, picks",
    [
        ("Cho δmax = - 0,2; δmin = - 0,5. Tính γ", ("-0.2", "-0.5")),  # G3
        ("Cho δmax = - 0,2; δmin = - 0,5. Tính γ", ("0.2", "0.5")),  # G3b: model bỏ dấu
        ("Cho δmax = – 0,1; δmin = – 0,4. Tính γ", ("-0.1", "-0.4")),  # G4
        ("Cho δmax = — 0,1; δmin = − 0,4. Tính γ", ("0.1", "0.4")),
        ("Cho δmax: - 0,1; δmin: - 0,4. Tính γ", ("-0.1", "-0.4")),
    ],
)
def test_spaced_minus_keeps_the_sign(monkeypatch, q, picks):
    _gamma_llm(monkeypatch, *picks)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(q, registry=reg)
    assert out.kind == "answer" and "0,3 %" in out.summary and "-0,3" not in out.summary


@pytest.mark.parametrize(
    "q, picks",
    [
        ("Cho δmax = 2e-3; δmin = 1e-3. Tính γ", ("2e-3", "1e-3")),  # G5
        ("Cho δmax = 2e-3; δmin = 1e-3. Tính γ", ("2", "1")),
        ("Cho δmax = 2 e-3; δmin = 1 e-3. Tính γ", ("2", "1")),
        ("Cho δmax = 0,2 ~ 0,3; δmin = 0,1. Tính γ", ("0.2", "0.1")),  # G6
        ("Cho δmax = 0,2 đến 0,3; δmin = 0,1. Tính γ", ("0.2", "0.1")),  # G7
        ("Cho δmax = 0,2 tới 0,3; δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax <= 0,2; δmin >= 0,1. Tính γ", ("0.2", "0.1")),  # G9
        ("Cho δmax ≤ 0,2; δmin ≥ 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax ≈ 0,2; δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax ~= 0,2; δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax = 0,2 · 10⁻¹; δmin = 0,01. Tính γ", ("0.2", "0.01")),  # G12
        ("Cho δmax = 0,2·10^-1; δmin = 0,01. Tính γ", ("0.2", "0.01")),
        ("Cho δmax = 0,2 hoặc 0,25; δmin = 0,1. Tính γ", ("0.2", "0.1")),  # G13
        ("Cho δmax = 0,2 trở lên; δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax = 0,2 nhân 2; δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax = 0,2 x 2; δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax = 0,2 %FS; δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax = 0,2...; δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax = 0,2 (±0,05); δmin = 0,1. Tính γ", ("0.2", "0.1")),
        ("Cho δmax = 1,5.10-1; δmin = 0,1. Tính γ", ("1.5", "0.1")),
    ],
)
def test_right_hand_side_that_is_not_a_single_number_asks(monkeypatch, q, picks):
    _gamma_llm(monkeypatch, *picks)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(q, registry=reg)
    assert (out is None or out.kind != "answer") and reg.calls == []


@pytest.mark.parametrize(
    "q",
    [
        "Cho δmax = 0,2 (%); δmin = 0,1 (%). Tính γ",
        "Tính γ khi δmax = 0,2 %, δmin = 0,1 % (đo 3 lần, lấy trung bình)",
        "Tính γ với δ max = 0,30% , δ min = 0,20% , rồi kết luận",
        "δmax = 0,3 và δmin = 0,2! Tính γ",
        "Cho (δmax = 0,3) và (δmin = 0,2). Tính γ",
    ],
)
def test_single_numbers_with_ordinary_endings_still_compute(monkeypatch, q):
    _no_llm(monkeypatch)
    out = chat_calc.try_calc(q, registry=GammaRegistry([_gamma()]))
    assert out.kind == "answer" and "0,1 %" in out.summary


CUSTOMER_Q = "Cho δmax=0.2;δmin=0.1.Tính giá trị γ?"


def test_recheck_with_a_range_asks(monkeypatch):
    _llm_by_line(
        monkeypatch,
        {"0,25": {"F1": {"delta_max": {"value": "0.25", "unit": None}}}},
    )
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(
        "Sai rồi, δmax = 0,25 – 0,3", history=[(CUSTOMER_Q, "γ = 0,1 %")], registry=reg
    )
    assert out.kind == "ask" and "delta_max" in out.text and reg.calls == []


@pytest.mark.parametrize("pick", ["-0.3", "0.3"])
def test_recheck_with_a_spaced_minus_keeps_the_sign(monkeypatch, pick):
    _llm_by_line(monkeypatch, {"0,3": {"F1": {"delta_max": {"value": pick, "unit": None}}}})
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(
        "Nhầm, δmax = - 0,3", history=[(CUSTOMER_Q, "γ = 0,1 %")], registry=reg
    )
    assert out.kind == "answer" and out.recheck and "-0,4 %" in out.summary


def test_recheck_assignment_beats_the_model(monkeypatch):
    _llm_by_line(monkeypatch, {"0,3": {"F1": {"delta_max": {"value": "0.2", "unit": None}}}})
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(
        "Sai rồi, δmax = 0,3", history=[(CUSTOMER_Q, "γ = 0,1 %")], registry=reg
    )
    assert out.kind == "answer" and "0,2 %" in out.summary


def test_recheck_dot_reading_uses_the_whole_chain(monkeypatch):
    _no_llm(monkeypatch)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(
        "Sửa lại δmax = 1.250", history=[(CUSTOMER_Q, "γ = 0,1 %")], registry=reg
    )
    assert out.kind == "answer" and "1,15 %" in out.summary


def _pressure_drop():
    return {
        "id": "F-TA",
        "revision": 1,
        "status": "approved",
        "source": {"file": "QTKD_1.062_2009.docx", "section": "6.4"},
        "proposal": {
            "title": "Độ tụt áp",
            "expression": "p1-p2",
            "unit": "bar",
            "variables": [
                {"key": "p1", "label": "Áp suất đầu", "unit": "bar"},
                {"key": "p2", "label": "Áp suất cuối", "unit": "bar"},
            ],
            "conditions": [],
        },
    }


class DropRegistry(FakeRegistry):
    def compute(self, fid, revision, inputs, confirmations):
        self.calls.append((fid, revision, inputs, confirmations))
        a, b = Decimal(inputs["p1"]["value"]), Decimal(inputs["p2"]["value"])
        return {"status": "ok", "value": str(a - b), "unit": "bar"}


@pytest.mark.parametrize(
    "q",
    [
        "Tính ΔP khi P1 = 10 bar, P2 = 9,5 bar",  # G31
        "Tính độ tụt áp ΔP khi p1 = 10 bar, p2 = 9,5 bar",  # G32
    ],
)
def test_symbol_after_or_instead_of_the_name_finds_the_formula(monkeypatch, q):
    _no_llm(monkeypatch)
    out = chat_calc.try_calc(q, registry=DropRegistry([_pressure_drop()]))
    assert out.kind == "answer" and "0,5 bar" in out.summary


def test_key_with_greek_name_matches_the_asked_symbol():
    f = _formula(title="Hệ số rò rỉ", expression="delta_p/p_thu*100", unit="%")
    f["proposal"]["variables"] = [
        {"key": "delta_p", "label": "Độ tụt áp", "unit": "bar"},
        {"key": "p_thu", "label": "Áp suất thử", "unit": "bar"},
    ]
    got = chat_calc._rank("Tính ΔP với ΔP = 0,5 bar, Pthu = 10 bar", [f], get_settings().calc)
    assert got == [f]


def test_asked_symbol_of_another_quantity_still_filters():
    # Công thức có ký hiệu Hy Lạp riêng (δ) mà câu hỏi tính γ: không chọn công thức tính đại lượng khác.
    f = _formula(title="Sai số trung bình", expression="(delta_max+delta_min)/2", unit="%")
    f["proposal"]["variables"] = [
        {"key": "delta_max", "label": "Sai số tương đối lớn nhất", "unit": "%"},
        {"key": "delta_min", "label": "Sai số tương đối nhỏ nhất", "unit": "%"},
    ]
    assert chat_calc._rank("Tính γ khi δmax = 0,2; δmin = 0,1", [f], get_settings().calc) == []


def test_mean_modifier_question_reaches_the_gamma_formula(monkeypatch):
    # I1: basic_calc không trả trung bình; chat_calc tính γ bằng công thức đã duyệt.
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": "0.2", "unit": "%"},
                "delta_min": {"value": "0.1", "unit": "%"},
            }
        },
    )
    out = chat_calc.try_calc(
        "Tính γ, biết sai số trung bình lớn nhất và nhỏ nhất lần lượt là 0,2 và 0,1 %",
        registry=GammaRegistry([_gamma()]),
    )
    assert out.kind == "answer" and "0,1 %" in out.summary


@pytest.mark.parametrize("pick, kind", [("0.2", "ask"), ("0.1", "answer")])
def test_number_assigned_to_one_symbol_is_not_taken_for_another(monkeypatch, pick, kind):
    # G29: "0,2" người dùng gán cho δmax; model lấy nó cho δmin thì bỏ và hỏi lại.
    _gamma_llm(monkeypatch, "0.3", pick)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc("Cho δmax=0,2 và sai số nhỏ nhất 0,1. Tính γ", registry=reg)
    assert out.kind == kind
    assert kind == "ask" or "0,1 %" in out.summary


@pytest.mark.parametrize(
    "text",
    [
        "x = 0,2 ppm",
        "x = 0,2 ppm.",
        "x = 0,2 mbar; y = 1",
        "x = 5 kgf/cm2",
        "x = 5 V và tính",
        "x = 0,2 (ppm)",
    ],
)
def test_assigned_unknown_unit_is_not_taken_as_unitless(text):
    # Đơn vị ghi nhưng bảng UNITS không biết: không được coi như không ghi đơn vị (mặc định % / 1).
    got, ambiguous = chat_calc._read_assigned(text, _x_var("%"))
    assert got == {} and ambiguous == {"x"}


@pytest.mark.parametrize(
    "text",
    [
        "x = 0,2 và y = 0,1",
        "x = 0,2 thì tính",
        "x = 0,2 va tinh gamma",
        "x = 0,2 thi sao",
        "x = 0,2 y = 0,1",
        "x = 0,2 (theo đề bài)",
        "x = 0,2",
    ],
)
def test_assigned_prose_after_number_is_not_a_unit(text):
    assert chat_calc._assigned(text, _x_var("%")) == {"x": ("0.2", "%")}


def test_assigned_custom_variable_unit_written_verbatim_is_kept():
    rpm = [{"key": "n", "label": "Tốc độ", "unit": "r/min"}]
    assert chat_calc._assigned("n = 1500 r/min", rpm) == {"n": ("1500", "r/min")}
    assert chat_calc._assigned("n = 1500 (r/min)", rpm) == {"n": ("1500", "r/min")}
    assert chat_calc._assigned("n = 1500 rpm", rpm) == {}


@pytest.mark.parametrize(
    "q, kind",
    [
        ("δmax = 0,2 ppm; δmin = 0,1 ppm. Tính γ", "ask"),
        ("δmax = 0,2 ppm và δmin = 0,1. Tính γ", "ask"),
        ("δmax = 0,2 %; δmin = 0,1 %. Tính γ", "answer"),
        ("δmax=0.2;δmin=0.1. Tính γ", "answer"),
        ("Tính γ khi δmax = 0,2 và δmin = 0,1", "answer"),
    ],
)
def test_unknown_unit_asks_back_instead_of_computing_as_percent(monkeypatch, q, kind):
    # Model quên đơn vị (unit null) cũng không được tính "0,2 ppm" thành 0,2 %.
    _gamma_llm(monkeypatch, "0.2", "0.1")
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(q, registry=reg)
    assert out.kind == kind
    if kind == "answer":
        assert "0,1 %" in out.summary
    else:
        assert reg.calls == []


# --- Test từ main (chế độ Tính toán, tài liệu được nêu tên, đọc ký hiệu) ---


@pytest.fixture(autouse=True)
def _no_named_document(monkeypatch):
    """Router thật đọc Postgres/Qdrant: mặc định câu hỏi không nêu tài liệu nào."""
    monkeypatch.setattr(chat_calc.router, "names_number", lambda q: True)
    monkeypatch.setattr(chat_calc.router, "route_files", lambda q: frozenset())


Q_PROSE = (
    "Van an toàn có áp suất chỉnh đặt 40 bar, áp suất mở van 42 bar. Tính sai số áp suất chỉnh đặt."
)


def _repeatability_formula():
    return {
        "id": "F-gamma",
        "revision": 1,
        "status": "approved",
        "source": {"file": "QTKD_1.042-2009.docx", "section": "6.3.2.4 Xử lý số liệu"},
        "proposal": {
            "title": "Độ lặp lại γ (2) - QTKĐ 1.042",
            "expression": "delta_max - delta_min",
            "unit": "%",
            "variables": [
                {
                    "key": "delta_max",
                    "label": "δmax - sai số tương đối lớn nhất khi kiểm tra ở cùng một lưu lượng",
                    "unit": "%",
                },
                {
                    "key": "delta_min",
                    "label": "δmin - sai số tương đối nhỏ nhất khi kiểm tra ở cùng một lưu lượng",
                    "unit": "%",
                },
            ],
            "conditions": [],
        },
    }


GAMMA = "Cho δmax=0.2;δmin=0.1.Tính giá trị γ?"


def test_greek_symbols_match_variable_keys_and_title():
    assert {"deltamax", "deltamin", "gamma"} <= chat_calc._tokens(GAMMA)
    assert chat_calc._asked_quantity(GAMMA) == {"gamma"}


def test_value_of_a_greek_symbol_is_computed_with_the_approved_formula(monkeypatch):
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": "0.2", "unit": "%"},
                "delta_min": {"value": "0.1", "unit": "%"},
            }
        },
    )

    class Reg:
        calls = []

        def approved(self):
            return [_repeatability_formula()]

        def compute(self, fid, revision, inputs, confirmations):
            self.calls.append(inputs)
            return {"status": "ok", "value": "0.1", "unit": "%"}

    reg = Reg()
    out = chat_calc.try_calc(GAMMA, registry=reg)
    assert out is not None and out.kind == "answer"
    assert reg.calls == [
        {"delta_max": {"value": "0.2", "unit": "%"}, "delta_min": {"value": "0.1", "unit": "%"}}
    ]


def test_value_of_phrase_is_dropped_but_gia_toc_is_kept():
    assert chat_calc._asked_quantity("Tính giá trị trung bình của 3 lần đo") == {"trung", "binh"}
    assert chat_calc._asked_quantity("Tính gia tốc khi v = 2 m/s") == {"gia", "toc"}


def test_model_answering_with_the_symbol_instead_of_the_key_is_accepted(monkeypatch):
    """qwen2.5:7b trả {"δmax": ...} thay vì {"delta_max": ...} (đo trên máy chatbotaime)."""
    _llm(
        monkeypatch,
        {"F1": {"δmax": {"value": 0.2, "unit": "%"}, "δmin": {"value": 0.1, "unit": "%"}}},
    )
    cfg = chat_calc.get_settings().calc
    got = chat_calc._extract(GAMMA, [_repeatability_formula()], cfg)
    assert got == {"F-gamma": {"delta_max": ("0.2", "%"), "delta_min": ("0.1", "%")}}


def test_symbol_assignments_are_read_without_the_model():
    """ "δmax=0.2" ghi rõ ký hiệu và số: bộ đọc tất định, không cần LLM (7B nhầm sang số "1.042" trong tên công thức).

    Nhánh này đọc tất định trong try_calc (_assigned), không trong _extract."""
    variables = _repeatability_formula()["proposal"]["variables"]
    assert chat_calc._assigned("Cho δmax=0,2;δmin=0.1.Tính γ?", variables) == {
        "delta_max": ("0.2", "%"),
        "delta_min": ("0.1", "%"),
    }


def test_symbol_assignment_keeps_the_unit_written_in_the_question():
    variables = _formula()["proposal"]["variables"]
    got = chat_calc._assigned("Pm = 42 bar, Pcd=40 kPa. Tính sai số áp suất chỉnh đặt", variables)
    assert got == {"pm": ("42", "bar"), "pcd": ("40", "kPa")}


def test_assignment_followed_by_an_unknown_word_is_left_to_the_model():
    variables = _formula()["proposal"]["variables"]
    assert chat_calc._assigned("Pm = 42 vòng/giây, Pcd = 40 khi thử", variables) == {}
    # Không đoán đơn vị ngoài %/1: biến áp suất không ghi đơn vị thì không đọc tất định (hỏi lại hoặc để model).
    assert chat_calc._assigned("Pm=42; Pcd = 40.", variables) == {}


class _GammaRegistry:
    def approved(self):
        return [_repeatability_formula()]

    def compute(self, fid, revision, inputs, confirmations):
        return {"status": "ok", "value": "0.1", "unit": "%"}


def test_forced_calc_needs_no_calculation_verb():
    question = "δmax = 0,2; δmin = 0,1. Còn γ?"
    assert chat_calc.try_calc(question, registry=_GammaRegistry()) is None
    out = chat_calc.try_calc(question, registry=_GammaRegistry(), forced=True)
    assert out is not None and out.kind == "answer"


def test_forced_calc_does_not_leave_how_questions_to_rag():
    question = "Độ lặp lại γ tính thế nào với δmax = 0,2 và δmin = 0,1?"
    assert chat_calc.try_calc(question, registry=_GammaRegistry()) is None
    out = chat_calc.try_calc(question, registry=_GammaRegistry(), forced=True)
    assert out is not None and out.kind == "answer"


def _temperature_mean(fid, document_id, title_doc):
    return {
        "id": fid,
        "revision": 1,
        "status": "approved",
        "source": {"file": f"{document_id}.docx", "section": "5.3", "document_id": document_id},
        "proposal": {
            "title": f"Giá trị nhiệt độ chuẩn trung bình t̄c (3) - {title_doc}",
            "expression": "mean(t_ci)",
            "unit": "°C",
            "variables": [
                {
                    "key": "t_ci",
                    "label": "tci - giá trị nhiệt độ chuẩn tại lần đo thứ i",
                    "unit": "°C",
                    "kind": "series",
                }
            ],
            "conditions": [],
        },
    }


Q1021 = (
    "Theo QTKĐ 1.021:2014, giá trị nhiệt độ chuẩn trung bình là bao nhiêu khi lần lượt thu được "
    "các giá trị tại các lần đo khác nhau là: 10.2, 10.3, 10.4, 10.2, 10.1?"
)


SERIES = {"F1": {"t_ci": {"value": ["10.2", "10.3", "10.4", "10.2", "10.1"], "unit": "°C"}}}


class _MeanRegistry:
    def __init__(self, formulas):
        self.formulas, self.calls = formulas, []

    def approved(self):
        return self.formulas

    def pending(self):
        return self.formulas

    def compute(self, fid, revision, inputs, confirmations):
        self.calls.append(fid)
        return {"status": "ok", "value": "10.24", "unit": "°C"}


def test_value_question_with_given_data_is_a_calculation(monkeypatch):
    _llm(monkeypatch, SERIES)
    reg = _MeanRegistry([_temperature_mean("F-k", "QTKĐ_1.021_2014_3", "QTKĐ 1.021")])
    out = chat_calc.try_calc(Q1021, registry=reg)
    assert out is not None and out.kind == "answer" and reg.calls == ["F-k"]


def test_value_question_without_data_is_not_a_calculation():
    reg = _MeanRegistry([_temperature_mean("F-k", "QTKĐ_1.021_2014_3", "QTKĐ 1.021")])
    question = "Theo QTKĐ 1.021:2014, giá trị nhiệt độ chuẩn trung bình là bao nhiêu lần đo?"
    assert chat_calc.try_calc(question, registry=reg) is None


def test_document_codes_are_not_given_values():
    assert (
        chat_calc._given_values("Theo QTKĐ 1.021:2014 và TCVN 6165:2009, chu kỳ là bao nhiêu?") == 0
    )
    assert chat_calc._given_values(Q1021) == 5


def test_only_formulas_of_the_named_document_are_used(monkeypatch):
    _llm(monkeypatch, SERIES)
    monkeypatch.setattr(chat_calc.router, "route_files", lambda q: frozenset({"QTKĐ_1.021_2014_3"}))
    other = _temperature_mean("F-hc", "QTHC_1.021_2020_3_2", "QTHC 1.021")
    named = _temperature_mean("F-k", "QTKĐ_1.021_2014_3", "QTKĐ 1.021")
    reg = _MeanRegistry([other, named])
    out = chat_calc.try_calc(Q1021, registry=reg)
    assert out.kind == "answer" and reg.calls == ["F-k"]


def test_named_document_without_approved_formula_does_not_borrow_another(monkeypatch):
    monkeypatch.setattr(chat_calc.router, "route_files", lambda q: frozenset({"QTKĐ_1.021_2014_3"}))
    reg = _MeanRegistry([_temperature_mean("F-hc", "QTHC_1.021_2020_3_2", "QTHC 1.021")])
    assert chat_calc.try_calc(Q1021, registry=reg) is None
    assert chat_calc.pending_matches(Q1021, registry=reg) == []


def test_lead_in_name_keeps_only_the_quantity():
    name = chat_calc._lead_in_name
    assert (
        name("Xác định giá trị trung bình số đọc nhiệt độ chuẩn theo biểu thức sau")
        == "Giá trị trung bình số đọc nhiệt độ chuẩn"
    )
    assert name("Sai số được tính theo công thức (2)") == "Sai số"
    assert name("ρa là khối lượng riêng của không khí") == "Khối lượng riêng của không khí"
    assert name("Tính độ lệch chuẩn theo các công thức sau đây:") == "Độ lệch chuẩn"


def test_pending_mean_of_the_named_document_matches_a_value_question(monkeypatch):
    monkeypatch.setattr(chat_calc.router, "route_files", lambda q: frozenset({"QTKĐ_1.021_2014_3"}))
    draft = {
        "id": "F003",
        "status": "pending_review",
        "source": {"file": "QTKĐ_1.021_2014_3.docx", "document_id": "QTKĐ_1.021_2014_3"},
        "proposal": {
            "title": "F003 — 5 Tiến hành kiểm định > 5.3 Kiểm tra đo lường",
            "variables": [],
        },
    }
    monkeypatch.setattr(
        chat_calc,
        "describe",
        lambda *a: "Xác định giá trị trung bình số đọc nhiệt độ chuẩn theo biểu thức sau",
    )
    got = chat_calc.pending_matches(Q1021, registry=_MeanRegistry([draft]))
    assert [d["id"] for d in got] == ["F003"]
    assert got[0]["proposal"]["title"] == "Giá trị trung bình số đọc nhiệt độ chuẩn"


def test_device_name_alone_does_not_restrict_formulas(monkeypatch):
    """Tên thiết bị chung trỏ cả văn bản anh em: chỉ mã văn bản mới giới hạn công thức."""
    _llm(monkeypatch, SERIES)
    monkeypatch.setattr(chat_calc.router, "names_number", lambda q: False)
    monkeypatch.setattr(chat_calc.router, "route_files", lambda q: frozenset({"QTKD_1.160"}))
    reg = _MeanRegistry([_temperature_mean("F-k", "QTKĐ_1.021_2014_3", "QTKĐ 1.021")])
    question = (
        "Giá trị nhiệt độ chuẩn trung bình là bao nhiêu khi đo được 10.2, 10.3, 10.4, 10.2, 10.1?"
    )
    assert chat_calc.try_calc(question, registry=reg).kind == "answer"


# --- Duyệt độc lập (review PR #11): số thứ hai trong vế, bảng Hy Lạp, ký hiệu đầu nhãn, đơn vị model ghi ---


@pytest.mark.parametrize(
    "q",
    [
        "Cho δmax = 0,2 hay 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 và 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 hay là 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 với 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 or 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 rồi sau đó 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 hay có lẽ 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 hay sai số 0,3; δmin = 0,1. Tính γ",
        "Cho δmax = 0,2 (hoặc 0,3); δmin = 0,1. Tính γ",
    ],
)
@pytest.mark.parametrize("pick", ["0.2", "0.3"])
def test_second_number_in_the_same_clause_asks(monkeypatch, q, pick):
    _gamma_llm(monkeypatch, pick, "0.1")
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(q, registry=reg)
    assert out.kind == "ask" and "delta_max" in out.text and reg.calls == []


@pytest.mark.parametrize("pick", ["0.3", "0.4"])
def test_recheck_with_a_second_number_asks(monkeypatch, pick):
    _llm_by_line(monkeypatch, {"0,3": {"F1": {"delta_max": {"value": pick, "unit": None}}}})
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc(
        "Sai rồi, δmax = 0,3 hay 0,4", history=[(CUSTOMER_Q, "γ = 0,1 %")], registry=reg
    )
    assert out.kind == "ask" and "delta_max" in out.text and reg.calls == []


@pytest.mark.parametrize(
    "q",
    [
        "Cho δmax=0.2;δmin=0.1.Tính giá trị γ?",
        "δmax = 0,2 %; δmin = 0,1 %. Tính γ",
        "δmax = 0,2 và δmin = 0,1. Tính γ",
        "δmax = 0,2 với δmin = 0,1. Tính γ",
        "- δmax = 0,2\n- δmin = 0,1. Tính γ?",
        "Theo QTKĐ 1.042:2009 cho δmax = 0,2 (đo 3 lần); δmin = 0,1. Tính γ",
    ],
)
def test_next_number_of_another_assignment_still_computes(monkeypatch, q):
    _no_llm(monkeypatch)
    out = chat_calc.try_calc(q, registry=GammaRegistry([_gamma()]))
    assert out.kind == "answer" and "0,1 %" in out.summary


def test_assigned_second_number_named_for_another_variable_is_not_ambiguous():
    got, ambiguous = chat_calc._read_assigned(
        "Cho δmax=0,2 và sai số nhỏ nhất 0,1", _gamma()["proposal"]["variables"]
    )
    assert got == {"delta_max": ("0.2", "%")} and ambiguous == set()


def _greek_pair(a, b):
    f = _gamma()
    f["proposal"]["title"] = "Hiệu κ ξ"
    f["proposal"]["expression"] = f"{a}-{b}"
    f["proposal"]["variables"] = [
        {"key": a, "label": "Đại lượng thứ nhất", "unit": "%"},
        {"key": b, "label": "Đại lượng thứ hai", "unit": "%"},
    ]
    return f


class PairRegistry(GammaRegistry):
    def compute(self, fid, revision, inputs, confirmations):
        self.calls.append((fid, revision, inputs, confirmations))
        a, b = (Decimal(x["value"]) for x in inputs.values())
        return {"status": "ok", "value": str(a - b), "unit": "%"}


def test_greek_table_follows_the_formula_analyzer():
    from formula_registry.analyze import GREEK_NAME

    for g, name in GREEK_NAME.items():
        assert chat_calc._fold(g) == name
    assert chat_calc._key("∆P") == "deltap" and chat_calc._key("ΔP") == "deltap"
    assert chat_calc._key("µ") == chat_calc._key("μ") == "mu"
    assert chat_calc._symbol("delta_p") == "δ_p" and chat_calc._symbol("mu_x") == "μ_x"


def test_kappa_and_xi_assignments_compute(monkeypatch):
    _no_llm(monkeypatch)
    reg = PairRegistry([_greek_pair("kappa", "xi")])
    out = chat_calc.try_calc("Cho κ=0.2; ξ=0.1. Tính hiệu κ ξ", registry=reg)
    assert out.kind == "answer" and "0,1 %" in out.summary
    assert reg.calls[0][2] == {
        "kappa": {"value": "0.2", "unit": "%"},
        "xi": {"value": "0.1", "unit": "%"},
    }


def _gamma_dkeys():
    f = _gamma()
    f["proposal"]["expression"] = "dmax-dmin"
    f["proposal"]["variables"] = [
        {"key": "dmax", "label": "δmax - Sai số tương đối lớn nhất", "unit": "%"},
        {"key": "dmin", "label": "δmin - Sai số tương đối nhỏ nhất", "unit": "%"},
    ]
    return f


def test_symbol_at_the_head_of_the_label_is_read(monkeypatch):
    _llm(monkeypatch, {})
    reg = PairRegistry([_gamma_dkeys()])
    out = chat_calc.try_calc("Cho δmax=0.2;δmin=0.1. Tính độ lặp lại γ", registry=reg)
    assert out.kind == "answer" and "0,1 %" in out.summary
    assert reg.calls[0][2] == {
        "dmax": {"value": "0.2", "unit": "%"},
        "dmin": {"value": "0.1", "unit": "%"},
    }


def test_label_head_symbol_ranks_the_formula():
    got = chat_calc._rank("Cho δmax=0.2;δmin=0.1. Tính γ", [_gamma_dkeys()], get_settings().calc)
    assert [f["id"] for f in got] == ["F037"]


def test_unit_the_model_adds_to_a_bare_pressure_is_not_accepted(monkeypatch):
    _llm(monkeypatch, {"F1": {"pcd": {"value": "40", "unit": "bar"}}})
    reg = FakeRegistry([_formula()])
    out = chat_calc.try_calc("Pm = 42 bar; Pcd = 40. Tính sai số áp suất chỉnh đặt", registry=reg)
    assert out.kind == "ask" and "pcd" in out.text and reg.calls == []


@pytest.mark.parametrize(
    "q",
    [
        "Áp suất mở van 42 bar, áp suất chỉnh đặt 40 bar. Tính sai số áp suất chỉnh đặt",
        "Áp suất mở van 42 (bar), áp suất chỉnh đặt 40 (bar). Tính sai số áp suất chỉnh đặt",
    ],
)
def test_unit_the_model_reads_next_to_the_number_is_accepted(monkeypatch, q):
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "42", "unit": "bar"}, "pcd": {"value": "40", "unit": "bar"}}},
    )
    reg = FakeRegistry([_formula()])
    out = chat_calc.try_calc(q, registry=reg)
    assert out.kind == "answer" and "200000 Pa" in out.block


def test_unit_written_next_to_another_number_does_not_count(monkeypatch):
    _llm(
        monkeypatch,
        {"F1": {"pm": {"value": "42", "unit": "bar"}, "pcd": {"value": "40", "unit": "bar"}}},
    )
    reg = FakeRegistry([_formula()])
    out = chat_calc.try_calc(
        "Áp suất mở van 42 bar, áp suất chỉnh đặt 40. Tính sai số áp suất chỉnh đặt", registry=reg
    )
    assert out.kind == "ask" and reg.calls == []


def test_percent_variable_ignores_an_unwritten_model_unit(monkeypatch):
    _llm(
        monkeypatch,
        {
            "F1": {
                "delta_max": {"value": "0.2", "unit": "%"},
                "delta_min": {"value": "0.1", "unit": "%"},
            }
        },
    )
    out = chat_calc.try_calc(
        "Tính độ lặp lại với sai số tương đối lớn nhất 0.2, nhỏ nhất 0.1",
        registry=GammaRegistry([_gamma()]),
    )
    assert out.kind == "answer" and "0,1 %" in out.block


def _capture_llm(monkeypatch, payload):
    seen = []

    def fake(messages, **kwargs):
        seen.append(messages[-1]["content"])
        return json.dumps(payload)

    monkeypatch.setattr(generator, "chat_once", fake)
    return seen


def test_calculation_steps_show_source_formula_and_substitution(monkeypatch):
    formula = _formula()
    formula["source"]["latex"] = r"\Delta P_{cd} = P_{m} - P_{cd}"
    out = chat_calc.try_calc(Q, registry=FakeRegistry([formula]))
    assert r"$\Delta P_{cd} = P_{m} - P_{cd}$" in out.steps
    assert "QTKD_1.061_2021_ND_V2.docx, mục 6.3" in out.steps
    assert "pm = 42 bar; pcd = 40 bar" in out.steps
    assert "200000 Pa" in out.steps


def test_plain_reading_is_never_used_as_an_error_quantity(monkeypatch):
    # "Số chỉ / giá trị chuẩn" không phải "sai số": model gán nhầm thì bỏ cả công thức (ra 102,5 %).
    formula = {
        "id": "F-REL",
        "revision": 1,
        "status": "approved",
        "source": {"file": "QTKD_1.071_2022.docx"},
        "proposal": {
            "title": "Sai số tương đối",
            "expression": "delta/p*100",
            "unit": "%",
            "variables": [
                {"key": "delta", "label": "Sai số đo", "unit": "bar"},
                {"key": "p", "label": "Áp suất danh nghĩa", "unit": "bar"},
            ],
            "conditions": [],
        },
    }
    _capture_llm(
        monkeypatch,
        {
            "F1": {
                "delta": {"value": "2,05", "unit": "bar"},
                "p": {"value": "2,00", "unit": "bar"},
            }
        },
    )
    q = "Số chỉ 2,05 bar; giá trị chuẩn 2,00 bar. Tính sai số tương đối."
    assert chat_calc.try_calc(q, registry=FakeRegistry([formula])) is None


def _generic_formula(title="Trung bình chỉ thị áp kế kiểm — QTKĐ 1.160"):
    return {
        "id": "M1",
        "revision": 1,
        "status": "approved",
        "source": {"file": "QTKD_1.160.docx", "section": "PL", "document_id": "QTKD_1.160"},
        "proposal": {
            "title": title,
            "expression": "mean(readings)",
            "unit": "Pa",
            "variables": [
                {"key": "readings", "label": "Giá trị chỉ thị", "unit": "Pa", "kind": "series"}
            ],
            "conditions": [],
        },
    }


@pytest.mark.parametrize(
    "q",
    [
        "Tính giá trị trung bình của các giá trị chỉ thị 100 200 300 bar",
        "Áp kế có giá trị chỉ thị 9,8 MPa, giá trị chuẩn 10 MPa. Tính sai số tương đối.",
    ],
)
def test_generically_named_formula_needs_to_be_named(q):
    assert chat_calc.try_calc(q, registry=FakeRegistry([_generic_formula()])) is None


@pytest.mark.parametrize(
    "q",
    [
        "Theo QTKĐ 1.160, tính trung bình giá trị chỉ thị",
        "Tính trung bình chỉ thị áp kế kiểm",
    ],
)
def test_generically_named_formula_answers_when_named(monkeypatch, q):
    _llm(monkeypatch, {})
    monkeypatch.setattr(chat_calc.router, "names_number", lambda m: "1.160" in m)
    monkeypatch.setattr(chat_calc.router, "route_files", lambda m: ["QTKD_1.160"])
    assert chat_calc.try_calc(q, registry=FakeRegistry([_generic_formula()])).kind == "ask"


@pytest.mark.parametrize(
    "q",
    [
        "Phương pháp xác định sai số áp suất chỉnh đặt van an toàn?",
        "Cách xác định sai số áp suất chỉnh đặt của van an toàn theo QTKĐ 1.061:2021?",
    ],
)
def test_method_question_without_data_is_not_a_calculation(q):
    assert chat_calc.is_method_question(q)
    assert chat_calc.try_calc(q, registry=FakeRegistry([_formula()])) is None


@pytest.mark.parametrize(
    "q",
    [
        "Phương pháp xác định sai số khi áp suất mở van 42 bar, chỉnh đặt 40 bar, được bao nhiêu?",
        "Tính sai số áp suất chỉnh đặt",
    ],
)
def test_question_with_data_or_no_method_word_is_not_a_method_question(q):
    assert not chat_calc.is_method_question(q)


def test_formula_without_generic_title_needs_no_document_lookup(monkeypatch):
    """Không có công thức tên chung thì không tra danh sách tài liệu (Qdrant)."""

    def lookup(message):
        raise AssertionError("không được tra tài liệu")

    _llm(monkeypatch, {})
    monkeypatch.setattr(chat_calc.router, "names_number", lookup)
    assert chat_calc._generic_applies(Q, [_formula()], get_settings().calc) == [_formula()]
