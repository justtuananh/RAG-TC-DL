import pytest

from core.degree import fix_degree_text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Phạm vi đo từ 35 oC đến 42 oC.", "Phạm vi đo từ 35 °C đến 42 °C."),
        ("(0 đến 50) ˚C; d 0,5 °C", "(0 đến 50) °C; d 0,5 °C"),
        ("Nhiệt độ 20 ºC và 68 ºF", "Nhiệt độ 20 °C và 68 °F"),
        ("Nhiệt độ 20 º C", "Nhiệt độ 20 °C"),
        ("Điểm 0 ℃ chuẩn", "Điểm 0 °C chuẩn"),
        ("Đơn vị tính: oC | L | oC", "Đơn vị tính: °C | L | °C"),
        ("Đo 2 oFx không đổi", "Đo 2 oFx không đổi"),
        ("Mục ngoC không đổi", "Mục ngoC không đổi"),
        ("Mã G,100C | 110", "Mã G,100C | 110"),
        ("Đã đúng 25 °C", "Đã đúng 25 °C"),
    ],
)
def test_wrong_degree_sign_becomes_degree_sign(text, expected):
    assert fix_degree_text(text) == expected


def test_formula_spans_stay_verbatim():
    text = r"Công thức $E(t,0 ℃)$ và $$U = 2^{\circ}C$$ ở 30 oC"
    assert fix_degree_text(text) == r"Công thức $E(t,0 ℃)$ và $$U = 2^{\circ}C$$ ở 30 °C"
