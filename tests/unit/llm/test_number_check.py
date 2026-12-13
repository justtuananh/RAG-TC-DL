"""Kiểm số liệu: số trong câu trả lời phải có trong nguồn."""

import pytest

from llm import number_check
from llm.number_check import unsupported

CTX = "Độ ẩm tương đối: (65 ± 15) %;\nNhiệt độ môi trường: (20 ± 5) oC;\nPhạm vi làm việc đến 1 400 bar.\nSai số ± 3% nhưng không nhỏ hơn ± 0,15 bar."


def test_exact_numbers_pass():
    ans = "Độ ẩm là (65 ± 15) % [1], nhiệt độ (20 ± 5) oC, phạm vi 1 400 bar, tối thiểu 0,15 bar."
    assert unsupported(ans, CTX) == []


def test_tolerance_changed_is_flagged():
    assert unsupported("Độ ẩm là (65 ± 10) % [1].", CTX) == ["65 ± 10"]


def test_number_with_unit_not_in_context_is_flagged():
    assert unsupported("Chu kỳ là 18 tháng.", CTX) == ["18 tháng"]


def test_section_numbers_and_codes_are_ignored():
    assert unsupported("Theo QTKĐ 1.061 mục 6.3.2 [1] và điều 5.1.", CTX) == []


def test_thousands_group_and_decimal_comma_equivalent():
    assert unsupported("Đến 1400 bar và 0.15 bar.", CTX) == []


def test_latex_pm_is_understood():
    assert unsupported("Sai số $\\pm 3\\%$ và $(65 \\pm 15)\\%$", CTX) == []
    assert unsupported("Độ ẩm $(65 \\pm 12)\\%$", CTX) == ["65 \\pm 12".replace("\\pm", "±")]


def test_dedup_and_citation_markers():
    assert unsupported("7 bar [7]. Lại 7 bar [1].", CTX) == ["7 bar"]


# --- Phép tính do model tự làm (QTKĐ 1.021:2014: 10,2 + … + 10,1 = 52, đúng ra 51,2) ---

from llm.number_check import arithmetic  # noqa: E402

CTX_1021 = "Giá trị trung bình: $\\overline{t_{c}}= \\frac{\\sum_{i=5}^{n}{t_{ci}}}{n}$ (3)"
Q_1021 = "các giá trị tại các lần đo là: 10.2, 10.3, 10.4, 10.2, 10.1?"


def test_model_computation_with_a_new_number_is_flagged():
    answer = "$\\overline{t_c} = \\frac{10.2 + 10.3 + 10.4 + 10.2 + 10.1}{5} = \\frac{52}{5} = 10.4^\\circ C$"
    assert arithmetic(answer, CTX_1021 + "\n" + Q_1021) == ["52"]


def test_plain_text_result_after_equals_is_flagged():
    assert arithmetic("Kết quả: 4,4 bar - 4 bar = 0,4 bar.", "Pm 4,4 bar, Pcd 4 bar") == ["0.4"]


def test_formula_quoted_from_the_source_is_not_flagged():
    ctx = "Sai số: $\\Delta P = 0,03 \\times P_{cd}$; tỷ số 1/4; $\\sum_{i=1}^{5} x_i / 5$"
    answer = "Theo nguồn [1]: $\\Delta P = 0,03 \\times P_{cd}$, tỷ số 1/4, trung bình $\\sum_{i=1}^{5} x_i / 5$."
    assert arithmetic(answer, ctx) == []


def test_section_numbers_codes_and_ranges_are_not_arithmetic():
    answer = "Theo QTKĐ 1.021:2014 mục 5.3.2, phạm vi (-40 đến 1 100) °C, ngày 12/2021."
    assert arithmetic(answer, "QTKĐ 1.021:2014 mục 5.3.2 (-40 đến 1 100) °C 12/2021") == []


# --- Ghép cặp số + đơn vị (kế hoạch 2026-12-13, Task 1.2) ---


@pytest.fixture
def enforce(settings_override):
    settings_override({"llm.number_check.pair_mode": "enforce"})


@pytest.mark.parametrize(
    "ctx,answer,expected",
    [
        # số có trong nguồn nhưng gắn với đơn vị khác
        ("Giữ 3 phút; xem mục 5.", "Giữ 5 phút.", ["5 phút"]),
        ("Phạm vi đến 140 bar.", "Đến 14 MPa.", ["14 MPa"]),
        # không quy đổi: đổi đơn vị là gắn cờ
        ("Phạm vi đến 140 bar.", "Đến 140 MPa.", ["140 MPa"]),
        # đơn vị lan cho cả biểu thức
        ("Nhiệt độ (20 ± 5) °C.", "Dao động 5 °C quanh 20 oC.", []),
        ("Phạm vi từ 0,4 đến 60 MPa.", "Tối thiểu 0,4 MPa.", []),
        ("Van DN 50–65 giữ 4 phút.", "Cỡ DN 65, DN 50 giữ 4 phút.", []),
        ("Van DN 50 giữ 3 phút.", "Cỡ DN 65.", ["DN 65"]),
        # đơn vị nằm ở tiêu đề bảng / chú thích
        ("| DN | Thời gian (phút) |\n|---|---|\n| 50 | 3 |", "Giữ 3 phút.", []),
        (
            "Bảng 3 - Thời gian thử, phút\n\n| DN | > 63 bar |\n|---|---|\n| 50 | 3 |",
            "Giữ 3 phút.",
            [],
        ),
        ('(Cột "T" = "Thời gian (phút)")\n- DN = 50: T = 3', "Giữ 3 phút.", []),
        # tiêu đề bảng nhiều hàng (QTKĐ 1.061 Bảng 3): "phút" nằm ở hàng tiêu đề thứ ba
        (
            "| Cỡ van / DN | Áp suất chỉnh đặt |  |\n| --- | --- | --- |\n|  | Đến 40 bar | Lớn hơn 63 bar |\n"
            "|  | Thời gian tối thiểu tính bằng phút |  |\n| DN ≤ 50 | 2 | 3 |\n| 500<DN ≤ 600 | 5 | 24 |",
            "Giữ 24 phút.",
            [],
        ),
        # tiêu đề tài liệu viết hoa: "ĐẾN" nối khoảng như "đến"
        ("ÁP KẾ CÓ PHẠM VI ĐO (-1 ĐẾN 5 000) bar", "Phạm vi (-1 đến 5 000) bar.", []),
        # số ở ô bảng không mang đơn vị mà bảng không nêu
        ("| DN | Thời gian (phút) |\n|---|---|\n| 50 | 3 |", "Áp suất 3 bar.", ["3 bar"]),
        # tên viết khác nhau của cùng đơn vị
        ("Giữ 65 min.", "Giữ 65 phút.", []),
        ("Tốc độ 1 500 r/min.", "Tốc độ 1500 vòng/phút.", []),
        ("Nhiệt độ $20\\,^{\\circ}\\mathrm{C}$.", "Ở 20 °C.", []),
        ("Lưu lượng 5 m^{3}/h, độ ẩm 80 %RH.", "5 m³/h và 80 %RH.", []),
        ("Đường kính 15 mm.", "Nhỏ hơn 15 mm.", []),
        ("Chu kỳ 12 tháng.", "Theo QTKĐ 1.061 mục 6.3.2, chu kỳ 12 tháng.", []),
    ],
)
def test_number_must_come_with_its_unit(enforce, ctx, answer, expected):
    assert unsupported(answer, ctx) == expected


def test_warn_mode_keeps_old_verdict_and_logs_new_one(monkeypatch, settings_override):
    settings_override({"llm.number_check.pair_mode": "warn"})
    logged = []
    monkeypatch.setattr(number_check.log, "warning", lambda msg, *a: logged.append(msg % a))
    assert unsupported("Đến 14 MPa.", "Phạm vi đến 14 bar.") == []  # luật cũ: số 14 có trong nguồn
    assert "14 MPa" in logged[0]
