"""Luồng một lượt và hỏi lại phía máy chủ (model giả, không đọc DB)."""

from query.phieu import flow


def slip(phep, *bien, loai="tinh"):
    return {
        "loai": loai,
        "phep": phep,
        "bien": [{"ten": t, "so": s, "don_vi": "", "trich": ""} for t, s in bien],
    }


class Model:
    def __init__(self, *slips):
        self.slips, self.calls = list(slips), []

    def __call__(self, question, ops, pending=None, **kwargs):
        self.calls.append((question, pending))
        return self.slips.pop(0) if self.slips else None


def test_first_turn_answers():
    model = Model(slip("sai_so", ("so_chi", "10,08"), ("chuan", "10")))
    out = flow.first("Áp kế chỉ 10,08 bar, chuẩn 10 bar, sai số?", turn=0, extractor=model)
    assert out.kind == "answer" and "**0,08 bar**" in out.text
    assert out.flags["phep"] == "sai_so" and out.phieu_cho is None


def test_missing_variable_is_asked_and_the_pending_slip_is_returned():
    model = Model(slip("sai_so", ("so_chi", "10,08")))
    out = flow.first("Áp kế chỉ 10,08 bar, sai số?", turn=0, extractor=model)
    assert (out.kind, out.reason) == ("ask", "thieu_bien")
    assert out.phieu_cho == {
        "phep": "sai_so",
        "vong": 1,
        "luot": 0,
        "da_co": [{"ten": "so_chi", "so": "10,08", "luot": 0}],
        "thieu": ["chuan"],
    }


def test_gate_skips_the_model_for_lookup_questions():
    model = Model()
    for q in ["Chu kỳ kiểm định van an toàn là bao lâu", "Phương pháp xác định sai số là gì?"]:
        assert flow.first(q, turn=0, extractor=model).kind == "passthrough"
    assert model.calls == []


def test_gate_opens_on_numbers_verbs_and_calc_mode():
    for q, mode in [
        ("Tính sai số van an toàn", False),
        ("áp kế 0 đến 10 bar", False),
        ("sai số", True),
    ]:
        model = Model(None)
        flow.first(q, turn=0, calc_mode=mode, extractor=model)
        assert len(model.calls) == 1, q


def test_model_failure_is_a_passthrough():
    out = flow.first("Tính sai số 10 bar", turn=0, extractor=Model(None))
    assert (out.kind, out.reason) == ("passthrough", "model_loi")


PENDING = {
    "phep": "sai_so",
    "vong": 1,
    "luot": 0,
    "da_co": [{"ten": "so_chi", "so": "10,08", "luot": 0}],
    "thieu": ["chuan"],
}
TEXTS = ["Áp kế chỉ 10,08 bar, sai số?"]


def test_single_number_reply_fills_the_only_missing_variable_without_the_model():
    model = Model()
    out = flow.follow("chuẩn 10 bar", pending=PENDING, user_texts=TEXTS, extractor=model)
    assert out.kind == "answer" and "**0,08 bar**" in out.text
    assert model.calls == []


def test_reply_without_unit_asks_for_the_unit_and_keeps_the_slip():
    out = flow.follow("10", pending=PENDING, user_texts=TEXTS, extractor=Model())
    assert (out.kind, out.reason) == ("ask", "don_vi_thieu")
    assert out.phieu_cho["thieu"] == ["chuan"] and out.phieu_cho["vong"] == 2


def test_fabricated_pending_is_dropped():
    fake = {**PENDING, "da_co": [{"ten": "so_chi", "so": "99", "luot": 0}]}
    assert flow.follow("chuẩn 10 bar", pending=fake, user_texts=TEXTS, extractor=Model()) is None
    assert (
        flow.follow(
            "chuẩn 10 bar", pending={**PENDING, "phep": "la"}, user_texts=TEXTS, extractor=Model()
        )
        is None
    )
    assert (
        flow.follow(
            "chuẩn 10 bar", pending={**PENDING, "vong": 3}, user_texts=TEXTS, extractor=Model()
        )
        is None
    )
    assert flow.follow("chuẩn 10 bar", pending="x", user_texts=TEXTS, extractor=Model()) is None


def test_new_topic_drops_the_pending_slip():
    assert (
        flow.follow(
            "Chu kỳ kiểm định là bao lâu?", pending=PENDING, user_texts=TEXTS, extractor=Model()
        )
        is None
    )


def test_correction_overwrites_the_variable():
    model = Model(slip("sai_so", ("so_chi", "10,4")))
    pending = {
        **PENDING,
        "da_co": [*PENDING["da_co"], {"ten": "chuan", "so": "10", "luot": 1}],
        "thieu": [],
    }
    texts = [*TEXTS, "chuẩn 10 bar"]
    out = flow.follow(
        "sai rồi, số chỉ là 10,4 bar", pending=pending, user_texts=texts, extractor=model
    )
    assert out.kind == "answer" and "10,4 − 10 = **0,4 bar**" in out.text


def test_second_round_ends_with_the_list_of_what_is_missing():
    pending = {**PENDING, "vong": 2}
    out = flow.follow("không biết", pending=pending, user_texts=TEXTS, extractor=Model())
    assert out is None
    out = flow.follow("khoảng 10", pending=pending, user_texts=TEXTS, extractor=Model())
    assert out.kind == "ask" and out.phieu_cho is None and "giá trị chuẩn" in out.text
