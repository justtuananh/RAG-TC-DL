"""Tính trong chat bằng công thức đã duyệt."""

import json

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
    out = chat_calc.try_calc(Q, registry=FakeRegistry([_formula()]))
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
    assert chat_calc.try_calc(Q, registry=FakeRegistry([_formula()])) is None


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
