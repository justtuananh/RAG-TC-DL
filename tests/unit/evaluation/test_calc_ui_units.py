"""Bộ chấm đổi đơn vị bằng cùng bảng với câu trả lời (query/units.py)."""

import pytest

from evaluation.calc_ui import score


@pytest.mark.parametrize(
    "answer",
    ["= 1,723689 bar", "= 0,1723689 MPa", "= 25 psi", "= 1723,689 hPa", "= 1,757673 kg/cm2"],
)
def test_pressure_units_are_equivalent(answer):
    assert score.has_value(answer, "1.72369", "bar")


def test_temperature_is_not_scaled():
    assert not score.has_value("= 36 °F", "36", "°C")
