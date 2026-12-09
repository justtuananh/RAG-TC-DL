"""Tính trong chat bằng công thức đã duyệt."""

import json

import pytest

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


@pytest.fixture(autouse=True)
def _no_named_document(monkeypatch):
    """Router thật đọc Postgres/Qdrant: mặc định câu hỏi không nêu tài liệu nào."""
    monkeypatch.setattr(chat_calc.router, "names_number", lambda q: True)
    monkeypatch.setattr(chat_calc.router, "route_files", lambda q: frozenset())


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
# Cùng số liệu nhưng không viết "ký hiệu = số": số liệu chỉ đọc được qua model.
Q_PROSE = (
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
    out = chat_calc.try_calc(Q_PROSE, registry=FakeRegistry([_formula()]))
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
    assert chat_calc.try_calc(Q_PROSE, registry=FakeRegistry([_formula()])) is None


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


# --- Ký hiệu Hy Lạp và "giá trị <ký hiệu>" (QTKĐ 1.042, độ lặp lại γ) ---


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


def test_symbol_assignments_are_read_without_the_model(monkeypatch):
    """ "δmax=0.2" ghi rõ ký hiệu và số: không cần LLM (7B nhầm sang số "1.042" trong tên công thức)."""

    def boom(*a, **k):
        raise AssertionError("không được gọi LLM")

    monkeypatch.setattr(generator, "chat_once", boom)
    cfg = chat_calc.get_settings().calc
    got = chat_calc._extract("Cho δmax=0,2;δmin=0.1.Tính γ?", [_repeatability_formula()], cfg)
    assert got == {"F-gamma": {"delta_max": ("0.2", "%"), "delta_min": ("0.1", "%")}}


def test_symbol_assignment_keeps_the_unit_written_in_the_question(monkeypatch):
    _llm(monkeypatch, {})
    cfg = chat_calc.get_settings().calc
    got = chat_calc._extract(
        "Pm = 42 bar, Pcd=40 kPa. Tính sai số áp suất chỉnh đặt", [_formula()], cfg
    )
    assert got == {"F-1": {"pm": ("42", "bar"), "pcd": ("40", "kPa")}}


def test_assignment_followed_by_an_unknown_word_is_left_to_the_model():
    variables = _formula()["proposal"]["variables"]
    assert chat_calc._assigned("Pm = 42 vòng/giây, Pcd = 40 khi thử", variables) == {}
    assert chat_calc._assigned("Pm=42; Pcd = 40.", variables) == {
        "pm": ("42", "Pa"),
        "pcd": ("40", "Pa"),
    }


# --- Chế độ Tính toán (nút trên khung hỏi đáp): người dùng đã chọn tính, không cần động từ "tính" ---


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


# --- Câu "X là bao nhiêu khi [số liệu]" và tài liệu câu hỏi nêu (QTKĐ 1.021:2014, máy chatbotaime) ---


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
