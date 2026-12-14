"""Đọc số tiếng Việt: dấu phẩy thập phân, dấu cách/dấu chấm ngăn nghìn."""

import re

import pytest

from query.numbers import (
    NUMBER,
    date_tokens,
    dot_style,
    normalize,
    normalize_dotted,
    normalize_minus,
)


@pytest.mark.parametrize(
    "text,expected",
    [
        ("1 400 bar", ["1 400"]),  # cách viết trong chính tài liệu QTKĐ
        ("1 400 bar", ["1 400"]),  # NBSP do Word sinh ra
        ("1400 bar", ["1400"]),
        ("1.400 bar", ["1.400"]),
        ("1.400.000 Pa", ["1.400.000"]),
        ("2,5 MPa", ["2,5"]),
        ("1.400,5 bar", ["1.400,5"]),
        ("0,125 MPa", ["0,125"]),
        ("0.125 MPa", ["0.125"]),  # số 0 đứng đầu không bao giờ là nhóm nghìn
        ("5 bar và 3 000 kPa", ["5", "3 000"]),  # nhóm nghìn không nuốt đơn vị
        ("12345 bar", ["12345"]),
    ],
)
def test_number_pattern_keeps_whole_number(text, expected):
    assert re.findall(NUMBER, text) == expected


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("1 400", "1400"),
        ("1 400", "1400"),
        ("1.400", "1400"),
        ("1.400.000", "1400000"),
        ("1.400,5", "1400.5"),
        ("2,5", "2.5"),
        ("2.5", "2.5"),
        ("0.125", "0.125"),
        ("+3,5", "+3.5"),
        ("-1 400", "-1400"),
        ("-1.400", "-1400"),
    ],
)
def test_normalize_gives_decimal_text(raw, expected):
    assert normalize(raw) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("δ = −0,15", "δ = -0,15"),
        ("δ = –0,15", "δ = -0,15"),
        ("(–2) và —3", "(-2) và -3"),
        ("x: −1,5; −2,5", "x: -1,5; -2,5"),
        ("0,2 – 0,3", "0,2 – 0,3"),
        ("5 – 10", "5 – 10"),
        ("10–20", "10–20"),
        ("abc—5", "abc—5"),
    ],
)
def test_normalize_minus(text, expected):
    assert normalize_minus(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("δmax = - 0,2; δmin = - 0,5", "δmax = -0,2; δmin = -0,5"),
        ("δmax = – 0,1", "δmax = -0,1"),
        ("δmax =  —  0,1", "δmax =  -0,1"),
        ("x: - 1,5", "x: -1,5"),
        ("( - 2)", "( -2)"),
        ("x = − 0,3", "x = -0,3"),
        # Gạch đầu dòng ở đầu dòng, dải số và phép trừ sau chữ số giữ nguyên; không nối qua dòng.
        ("là:\n- 10,2\n- 10,3", "là:\n- 10,2\n- 10,3"),
        ("0,25 – 0,3", "0,25 – 0,3"),
        ("5 - 3", "5 - 3"),
        ("x =\n- 3", "x =\n- 3"),
        ("Nhầm, δmax = - 0,3", "Nhầm, δmax = -0,3"),
    ],
)
def test_normalize_minus_joins_spaced_sign_after_assignment(text, expected):
    assert normalize_minus(text) == expected


@pytest.mark.parametrize(
    "raws, expected",
    [
        (["1.250", "0.125"], "decimal"),  # "0." là bằng chứng dấu chấm thập phân
        (["1.250"], "ambiguous"),
        (["2.125", "1.375"], "ambiguous"),
        (["10.2", "10.3"], "decimal"),
        (["1234.567"], "decimal"),
        (["-0.125"], "decimal"),
        (["1.400.000"], "none"),  # nhiều nhóm luôn là ngăn nghìn, không phải bằng chứng
        (["1.400.000", "1.250"], "ambiguous"),
        (["1,5", "2"], "none"),
        ([], "none"),
    ],
)
def test_dot_style(raws, expected):
    assert dot_style(raws) == expected


def _style(text):
    return dot_style(re.findall(NUMBER, text), text)


@pytest.mark.parametrize(
    "text, expected",
    [
        # Ngày có ngữ cảnh không phải bằng chứng thập phân: "1.400" vẫn mơ hồ.
        ("Ngày 9.12 đo được 1.400 bar", "ambiguous"),
        ("ngày 09.12 áp suất 1.400 kPa", "ambiguous"),
        ("Kiểm định 9.12.2026, áp suất 1.400 bar", "ambiguous"),
        ("Hôm 9.12/2026 đo 1.400 bar", "ambiguous"),
        ("9.12 năm 2026 đo 1.400 bar", "ambiguous"),
        ("ngày 9.12 đo 2.5 bar", "decimal"),  # bằng chứng thật khác vẫn tính
        ("ngày 9.12", "none"),
        # Không có ngữ cảnh ngày: giữ hành vi cũ.
        ("9.12 và 1.400", "decimal"),
        ("10.25 bar", "decimal"),
        ("20.1, 20.3", "decimal"),
        ("ngày 9.12 đo 9.12 bar và 1.400 bar", "decimal"),  # chỉ bỏ đúng số lần là ngày
        ("ngày 32.12 đo 1.400 bar", "decimal"),  # ngày không hợp lệ
        ("ngày 9.13 đo 1.400 bar", "decimal"),  # tháng không hợp lệ
    ],
)
def test_dot_style_ignores_dates(text, expected):
    assert _style(text) == expected


def test_dot_style_without_text_unchanged():
    assert dot_style(["9.12", "1.400"]) == "decimal"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("ngày 9.12", ["9.12"]),
        ("9.12.2026", ["9.12"]),
        ("NGÀY 1.1 và 31.12.2025", ["1.1", "31.12"]),
        ("9.12 bar", []),
        ("19.12.20261", []),
    ],
)
def test_date_tokens(text, expected):
    assert date_tokens(text) == expected


@pytest.mark.parametrize(
    "raw, style, expected",
    [
        ("1.250", "decimal", "1.250"),
        ("1.250", "none", "1250"),
        ("1.400.000", "decimal", "1400000"),
        ("-0.125", "decimal", "-0.125"),
        ("1,5", "decimal", "1.5"),
    ],
)
def test_normalize_dotted(raw, style, expected):
    assert normalize_dotted(raw, style) == expected


@pytest.mark.parametrize(
    "text,expected",
    [
        ("12 500,5 Pa", ["12 500,5"]),
        ("101 325 Pa", ["101 325"]),
        ("1 000 000 Pa", ["1 000 000"]),
        ("10 20 30", ["10", "20", "30"]),
        ("trung bình 100 200 300 Pa", ["100", "200", "300"]),  # dãy số, không phải một số 100 triệu
        ("số đọc 100 200 150 250", ["100", "200", "150", "250"]),
        ("lần 1 100 bar, lần 2 101 bar", ["1", "100", "2", "101"]),  # số thứ tự, không phải 1100
        ("Lần 1 100 bar", ["1", "100"]),
    ],
)
def test_separate_numbers_are_not_joined(text, expected):
    assert re.findall(NUMBER, text) == expected
