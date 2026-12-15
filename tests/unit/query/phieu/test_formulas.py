"""Công thức của tài liệu trong danh mục phiếu: chọn, kiểm đơn vị, tính, đại lượng được hỏi."""

import copy
from decimal import Decimal

import pytest

from query.phieu import answer, check, flow, formulas, quantity
from query.phieu.catalog import OPS

RECORD = {
    "id": "f1",
    "revision": 1,
    "source": {
        "document_id": "DOC_1",
        "file": "DOC_1.docx",
        "fid": "F001",
        "latex": r"P_{t} = \rho \times g \times h",
        "section": "6.3",
    },
    "proposal": {
        "title": "F001 — Áp suất thủy tĩnh",
        "expression": "rho*g*h/1000",
        "unit": "Pa",
        "variables": [
            {"key": "rho", "label": "Khối lượng riêng", "unit": "kg/m3"},
            {"key": "g", "label": "Gia tốc trọng trường", "unit": "m/s2"},
            {"key": "h", "label": "Chênh cao", "unit": "mm"},
        ],
        "conditions": [{"key": "applicability", "label": "Môi trường không nén được."}],
        "test_cases": [],
    },
}


def op(unreviewed=False, record=RECORD):
    return formulas.to_op(record, unreviewed=unreviewed)


def slip(*items):
    return {
        "loai": "tinh",
        "phep": "ct:f1",
        "bien": [{"ten": k, "so": s, "don_vi": u, "trich": ""} for k, s, u in items],
    }


Q = "Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, g = 9,8 m/s2, chênh cao 500 mm"
GOOD = slip(("rho", "1000", "kg/m3"), ("g", "9,8", "m/s2"), ("h", "500", "mm"))


def verdict(question=Q, s=GOOD, ops=None):
    return check.check(question, s, OPS + (ops or (op(),)))


def test_compute_converts_each_variable_to_its_declared_unit():
    v = verdict()
    assert v.status == "compute", v
    text = answer.render(v)
    assert "**4900 Pa**" in text
    assert "Điều kiện áp dụng: Môi trường không nén được." in text
    assert "DOC_1.docx, mục 6.3" in text and "⚠" not in text


def test_unit_written_in_another_scale_is_converted():
    v = verdict(
        "Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, g = 9,8 m/s2, chênh cao 0,5 m",
        slip(("rho", "1000", "kg/m3"), ("g", "9,8", "m/s2"), ("h", "0,5", "m")),
    )
    assert v.status == "compute" and "**4900 Pa**" in answer.render(v)


@pytest.mark.parametrize(
    "question, items, reason",
    [
        (
            "Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, g = 9,8 m/s2, chênh cao 500",
            (("rho", "1000", "kg/m3"), ("g", "9,8", "m/s2"), ("h", "500", "")),
            "don_vi_thieu",
        ),
        (
            "Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, g = 9,8 m/s2, chênh cao 500 kg",
            (("rho", "1000", "kg/m3"), ("g", "9,8", "m/s2"), ("h", "500", "kg")),
            "don_vi_khac_loai",
        ),
        (
            "Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, g = 9,8 m/s2",
            (("rho", "1000", "kg/m3"), ("g", "9,8", "m/s2")),
            "thieu_bien",
        ),
    ],
)
def test_formula_units_and_missing_variables_ask_back(question, items, reason):
    v = verdict(question, slip(*items))
    assert (v.status, v.reason) == ("ask", reason)


def test_unreviewed_formula_carries_the_warning_and_the_flag():
    v = verdict(ops=(op(unreviewed=True),))
    text = answer.render(v)
    assert text.startswith("⚠ Tính bằng công thức CHƯA được người duyệt")
    out = flow._outcome(v, model_ms=0, rounds=1, pending=None)
    assert out.flags["unreviewed"] is True and out.flags["formula_id"] == "f1"
    assert out.flags["document"] == "DOC_1"


def test_a_named_quantity_the_formula_does_not_compute_is_refused():
    # công thức tính "áp suất thủy tĩnh": hỏi "độ hồi trễ" thì không được trả con số này (cơ chế chặn của #33)
    v = verdict("Tính độ hồi trễ với khối lượng riêng 1000 kg/m3, g = 9,8 m/s2, chênh cao 500 mm")
    assert (v.status, v.reason) == ("refuse", "dai_luong_khac")
    assert quantity.mismatch(Q, op()) is None


def test_out_of_range_input_is_refused_not_guessed():
    bad = copy.deepcopy(RECORD)
    bad["proposal"]["variables"][2].update(min=0, exclusive_min=True)
    v = verdict(
        Q.replace("500 mm", "-5 mm"),
        slip(("rho", "1000", "kg/m3"), ("g", "9,8", "m/s2"), ("h", "-5", "mm")),
        ops=(op(record=bad),),
    )
    assert (v.status, v.reason) == ("refuse", "mien_gia_tri")


def test_pending_slip_of_a_formula_is_voided_when_the_revision_changes():
    pending = {
        "phep": "ct:f1",
        "revision": 1,
        "vong": 1,
        "luot": 0,
        "da_co": [{"ten": "rho", "so": "1000", "luot": 0}],
        "thieu": ["g", "h"],
    }
    texts = ["khối lượng riêng 1000 kg/m3"]
    assert flow._valid(pending, texts, OPS + (op(),)) is not None
    newer = copy.deepcopy(RECORD)
    newer["revision"] = 2
    assert flow._valid(pending, texts, OPS + (op(record=newer),)) is None
    assert flow._valid(pending, texts, OPS) is None  # công thức không còn trong danh mục


def test_select_prefers_approved_and_respects_the_unreviewed_flag(monkeypatch):
    monkeypatch.setattr(formulas.chat_calc, "_of_named_documents", lambda m, r: r)
    monkeypatch.setattr(formulas.chat_calc, "_generic_applies", lambda m, r, c: r)
    approved, checked = [RECORD], [dict(RECORD, id="f2")]
    chosen = formulas.select(Q, approved, checked, allow_unreviewed=True)
    assert [o.id for o in chosen] == ["ct:f1", "ct:f2"]
    assert [o.unreviewed for o in chosen] == [False, True]
    assert [o.id for o in formulas.select(Q, approved, checked, allow_unreviewed=False)] == [
        "ct:f1"
    ]
    assert Decimal  # quiet linters
