"""Phiếu không tính một đại lượng có tên riêng bằng phép trông giống (hiệu, trung bình...)."""

import pytest

from query.phieu import check, quantity
from query.phieu.catalog import OPS


def op(op_id):
    return next(o for o in OPS if o.id == op_id)


def slip(phep, *items):
    return {
        "loai": "tinh",
        "phep": phep,
        "bien": [{"ten": t, "so": s, "don_vi": u, "trich": ""} for t, s, u in items],
    }


# (câu, phép model chọn, các mục) — các ca đã sai tự tin trên máy chủ thật (D31, D35, D11) và ca cùng họ.
WRONG = [
    (
        "QTHC 1.021: tín hiệu trung bình chiều tăng 12,03 mA, chiều giảm 12,05 mA. Tính độ hồi trễ",
        "chenh_lech",
        [("a", "12,03", "mA"), ("b", "12,05", "mA")],
    ),
    (
        "Tủ vi khí hậu: tâm trung bình 40,0 °C, bốn góc trung bình 39,6; 40,3; 40,5; 39,8 °C. Tính độ đồng đều nhiệt độ",
        "trung_binh",
        [("x", "39,6", "°C"), ("x", "40,3", "°C"), ("x", "40,5", "°C"), ("x", "39,8", "°C")],
    ),
    (
        "Số đọc chiều tăng là 100,6 °C, chiều giảm là 100,9 °C. Tính sai số hồi sai.",
        "chenh_lech",
        [("a", "100,6", "°C"), ("b", "100,9", "°C")],
    ),
    (
        "Số đọc 100,6 °C, chuẩn 100,9 °C. Tính độ lặp lại.",
        "sai_so",
        [("so_chi", "100,6", "°C"), ("chuan", "100,9", "°C")],
    ),
    (
        "Tính độ lệch chuẩn của 10,1 và 10,2 và 10,3",
        "trung_binh",
        [("x", "10,1", ""), ("x", "10,2", ""), ("x", "10,3", "")],
    ),
]


@pytest.mark.parametrize("question, phep, items", WRONG)
def test_a_named_quantity_without_its_own_op_is_refused(question, phep, items):
    verdict = check.check(question, slip(phep, *items), OPS)
    assert verdict.status == "refuse" and verdict.reason in {"dai_luong_khac", "ngoai_danh_muc"}


RIGHT = [
    ("Áp kế chỉ 10,08 bar, chuẩn 10 bar. Tính sai số tuyệt đối và sai số tương đối.", "sai_so"),
    ("Áp kế chỉ 10,08 bar, chuẩn 10 bar, sai số bao nhiêu?", "sai_so"),
    ("Tính sai số của áp kế khi chỉ 10,08 bar, chuẩn 10 bar", "sai_so"),
    ("Tính độ chênh giữa 10,08 bar và 10 bar", "chenh_lech"),
    ("Tính chênh lệch giữa 10,08 bar và 10 bar", "chenh_lech"),
    ("Tính độ ẩm trung bình của 61,5 và 62", "trung_binh"),
]


@pytest.mark.parametrize("question, phep", RIGHT)
def test_the_quantity_the_op_computes_is_not_refused(question, phep):
    assert quantity.mismatch(question, op(phep)) is None


def test_pressure_drop_names_are_accepted_by_their_ops():
    assert quantity.mismatch("Tính độ tụt áp sau 5 phút", op("tut_ap_ban_tao_ap")) is None
    assert quantity.mismatch("độ chênh áp của van là bao nhiêu", op("van_an_toan")) is None
    assert quantity.mismatch("Tính độ tụt áp", op("chenh_lech")) == "độ tụt áp"


def test_refusal_text_names_the_quantity():
    from query.phieu import answer

    verdict = check.check(WRONG[0][0], slip(WRONG[0][1], *WRONG[0][2]), OPS)
    text = answer.render(verdict)
    assert "độ hồi trễ" in text and "gần giống" in text
