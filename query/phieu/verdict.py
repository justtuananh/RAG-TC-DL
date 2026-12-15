"""Kết luận đạt/không đạt của phép van an toàn và độ tụt áp bàn tạo áp (hàm thuần, giới hạn lấy từ nguồn).

Số liệu đã qua ``check``; ở đây chỉ đổi về một đơn vị rồi gọi hàm của ``basic_calc`` (cùng mã với đường tắt cũ,
nên hai đường cùng đầu vào cho cùng kết quả).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from query import basic_calc, units
from query.phieu import answer

if TYPE_CHECKING:
    from query.phieu.check import Verdict


def _own_unit(unit: str) -> str:
    """Đơn vị tính: giữ đơn vị người hỏi khi bảng của ``basic_calc`` có nó, không thì bar."""
    return unit if unit in basic_calc.UNITS else "bar"


def render(verdict: Verdict, retrieve: Callable[[str], list[dict]]) -> tuple[str, list[dict]]:
    """(câu trả lời, nguồn truy hồi) của một kết luận ``compute`` thuộc phép có kết luận."""
    by_key = {v.key: v for v in verdict.values}

    def to(key: str, unit: str):
        return units.convert(by_key[key].value, by_key[key].unit, unit)

    if verdict.op.id == "van_an_toan":
        unit = _own_unit(by_key["pcd"].unit)  # đơn vị của áp suất chỉnh đặt
        body, hits = basic_calc.valve_verdict(to("pm", unit), to("pcd", unit), unit, retrieve)
    else:
        unit = _own_unit(by_key["pmax"].unit)
        body, hits = basic_calc.pressure_drop_verdict(
            to("pmax", unit), unit, to("tut", unit), retrieve
        )
    return f"Hiểu đề: {answer._restated(verdict)}.\n\n{body}", hits
