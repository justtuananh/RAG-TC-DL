"""Bảng đơn vị đóng trên pint: chỉ tên trong bảng, số đúng, không tự đọc chữ người dùng."""

from decimal import Decimal

import pytest

from formula_lab.engine import UNITS, Invalid
from query import units


@pytest.mark.parametrize(
    "value,src,dst,expected",
    [
        ("5", "kgf/cm2", "kPa", "490.3325"),
        ("1500", "r/min", "Hz", "25"),
        ("36", "°C", "°F", "96.8"),
        ("25", "psi", "bar", "1.723689"),
        ("760", "mmHg", "hPa", "1013.250144"),  # mmHg quy ước, không phải torr
        ("1013.25", "mbar", "kPa", "101.325"),
        ("12", "mPa.s", "Pa.s", "0.012"),
        ("200", "L/min", "L/h", "12000"),
    ],
)
def test_convert(value, src, dst, expected):
    out = units.convert(Decimal(value), src, dst)
    assert out.quantize(Decimal("0.000001")) == Decimal(expected).quantize(Decimal("0.000001"))


@pytest.mark.parametrize(
    "written,name",
    [
        ("kg/cm2", "kgf/cm2"),
        ("kg/cm²", "kgf/cm2"),
        ("rpm", "r/min"),
        ("vòng/phút", "r/min"),
        ("MPA", "MPa"),
        ("mpa", "MPa"),
        ("kpa", "kPa"),
        ("độ C", "°C"),
        ("℃", "°C"),
        ("lít", "L"),
        ("l", "L"),
        ("phút", "min"),
    ],
)
def test_lookup(written, name):
    assert units.lookup(written) == name


@pytest.mark.parametrize("written", ["%RH", "%", "M", "mPa", "MPa.s", "ronna", "N.m", ""])
def test_unknown_spelling(written):
    assert units.lookup(written) is None


def test_every_spelling_resolves_longest_first():
    spellings = units.spellings()
    assert all(units.lookup(s) for s in spellings)
    assert [len(s) for s in spellings] == sorted((len(s) for s in spellings), reverse=True)


def test_dimension_mismatch():
    with pytest.raises(Invalid):
        units.convert(Decimal(3), "kg", "m")
    with pytest.raises(Invalid):
        units.convert(Decimal(3), "M", "m")


def test_factor():
    assert units.factor("bar", "kPa") == 100
    assert units.factor("°C", "°F") is None


BASE = {
    "pressure": "Pa",
    "volume": "mL",
    "length": "m",
    "area": "m2",
    "mass": "kg",
    "time": "s",
    "viscosity": "Pa.s",
    "speed": "mm/min",
}


@pytest.mark.parametrize("unit", [u for u, (cat, _) in UNITS.items() if cat in BASE])
def test_same_factors_as_engine(unit):
    category, factor = UNITS[unit]
    assert units.dimension(unit) == category
    assert units.factor(unit, BASE[category]) == Decimal(factor)
