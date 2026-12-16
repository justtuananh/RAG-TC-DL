"""Quy đổi đơn vị tất định."""

import pytest

from query import unit_convert


@pytest.mark.parametrize(
    "q,expected",
    [
        ("Quy đổi 5 bar sang kPa.", "5 bar = 500 kPa"),
        ("Đổi 2,5 MPa ra bar?", "2,5 MPa = 25 bar"),
        ("1000 kPa bằng bao nhiêu bar?", "1000 kPa = 10 bar"),
        ("Hãy quy đổi 750 Pa sang kPa", "750 Pa = 0,75 kPa"),
    ],
)
def test_pure_conversion(q, expected):
    out = unit_convert.try_convert(q)
    assert out is not None and out.text.startswith(expected)


@pytest.mark.parametrize(
    "q",
    [
        "Đổi 1 400 bar sang MPa.",  # dấu cách ngăn nghìn như trong tài liệu QTKĐ
        "Đổi 1 400 bar sang MPa.",
        "Đổi 1400 bar sang MPa.",
        "Đổi 1.400 bar sang MPa.",  # dấu chấm ngăn nghìn kiểu Việt Nam
    ],
)
def test_thousands_separator_keeps_every_digit(q):
    out = unit_convert.try_convert(q)
    assert out is not None and out.text.startswith("1400 bar = 140 MPa")


def test_dimension_mismatch_is_reported():
    out = unit_convert.try_convert("Quy đổi 5 bar sang mm")
    assert out is not None and "không cùng loại" in out.text


@pytest.mark.parametrize(
    "q",
    [
        "Quy đổi 5 bar sang kPa rồi so với áp suất 3 bar",  # đại lượng thứ hai
        "Áp suất chỉnh đặt 40 bar có đạt không?",
        "Quy đổi bar sang kPa",  # không có số
        "Sai số cho phép của áp kế 0,05 là bao nhiêu bar?",
        "Quy đổi 5 bar sang kPa để kiểm định áp kế pít tông",  # nêu phép kiểm định
    ],
)
def test_not_a_pure_conversion(q):
    assert unit_convert.try_convert(q) is None


def test_flow_rate_litre_per_minute_to_litre_per_hour():
    # Bộ kiểm tra hệ thống: "Đổi 200 L/min sang L/h" từng bị từ chối "không tìm thấy".
    assert "200 L/min = 12000 L/h" in unit_convert.try_convert("Đổi 200 L/min sang L/h.").text


def test_flow_rate_is_not_convertible_to_a_pressure_unit():
    assert "không cùng loại" in unit_convert.try_convert("Đổi 200 L/min sang bar.").text


@pytest.mark.parametrize(
    "q,expected",
    [
        (
            "Chuyển 36 m3/h sang L/min",
            "36 m3/h = 600 L/min",
        ),  # chữ số trong "m3" không phải số liệu
        ("5 bar đổi ra kPa là bao nhiêu?", "5 bar = 500 kPa"),
        ("Áp suất 4 MPa tương ứng bao nhiêu kPa?", "4 MPa = 4000 kPa"),
    ],
)
def test_conversion_phrasings(q, expected):
    out = unit_convert.try_convert(q)
    assert out is not None and out.text.startswith(expected)


@pytest.mark.parametrize(
    "q,expected",
    [
        ("25 psi là bao nhiêu bar", "25 psi = 1,723689 bar"),
        ("350 kPa bằng mấy bar", "350 kPa = 3,5 bar"),
        ("Đổi 36 °C sang °F", "36 °C = 96,8 °F"),
    ],
)
def test_extended_units_on_by_default(q, expected):
    out = unit_convert.try_convert(q)
    assert out is not None and out.text.startswith(expected)


@pytest.mark.parametrize(
    "q", ["25 psi là bao nhiêu bar", "350 kPa bằng mấy bar", "Đổi 36 °C sang °F"]
)
def test_extended_units_can_be_turned_off(q, settings_override):
    settings_override({"calc.extended_units": False})
    assert unit_convert.try_convert(q) is None


@pytest.fixture
def extended(settings_override):
    settings_override({"calc.extended_units": True})


@pytest.mark.parametrize(
    "q,expected",
    [
        ("350 kPa bằng mấy bar", "350 kPa = 3,5 bar"),
        ("1013,25 mbar đổi ra kPa được bao nhiêu", "1013,25 mbar = 101,325 kPa"),
        ("5 kg/cm2 bằng bao nhiêu kPa", "5 kgf/cm2 = 490,3325 kPa"),
        ("12 mPa.s đổi sang Pa.s", "12 mPa.s = 0,012 Pa.s"),
        ("1500 r/min ứng với bao nhiêu Hz", "1500 r/min = 25 Hz"),
        ("25 psi là bao nhiêu bar", "25 psi = 1,723689 bar"),
        ("Đổi 0,001 Pa sang MPa", "0,001 Pa = 0,000000001 MPa"),
        ("Đổi -5 bar sang kPa", "-5 bar = -500 kPa"),
        ("-5 độ C bằng bao nhiêu độ F", "-5 °C = 23 °F"),
        ("Đổi 98,6 độ F sang oC", "98,6 °F = 37 °C"),
    ],
)
def test_extended_conversion(extended, q, expected):
    out = unit_convert.try_convert(q)
    assert out is not None and out.text.startswith(expected)


def test_extended_states_the_kgf_reading(extended):
    assert "kg/cm² là kgf/cm²" in unit_convert.try_convert("Đổi 5 kg/cm² sang bar").text


def test_extended_temperature_shows_the_formula(extended):
    assert "°F = °C × 9/5 + 32" in unit_convert.try_convert("Đổi 36 °C sang °F").text
    assert "°C = (°F − 32) × 5/9" in unit_convert.try_convert("Đổi 97 °F sang °C").text


def test_extended_dimension_mismatch(extended):
    assert "không cùng loại" in unit_convert.try_convert("Đổi 5 bar sang lít").text


@pytest.mark.parametrize("q", ["Đổi 5 M sang cm", "Đổi 5 mPa sang kPa", "Đổi 5 %RH sang %"])
def test_extended_unknown_unit_falls_through(extended, q):
    assert unit_convert.try_convert(q) is None
