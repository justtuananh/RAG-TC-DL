"""Chuẩn hoá ký hiệu độ (°C, °F) trong Markdown trích từ văn bản gốc.

Văn bản gốc gõ độ nhiều kiểu: chữ "o" thường ("35 oC"), "º" (dấu thứ tự), "˚" (vòng nhỏ),
"℃" (một ký tự). Tất cả đưa về "°C" / "°F" để tìm kiếm và hiển thị nhất quán.
Công thức `$...$` giữ nguyên từng ký tự: LaTeX được lập chỉ mục nguyên văn.
"""

from __future__ import annotations

import re

# Chữ o / dấu độ giả không đứng sau một chữ cái hay chữ số-từ, và C/F là một ký tự đơn.
_FAKE_DEGREE = re.compile(r"(?<![^\W\d_])[oº˚∘](?=[CF](?!\w))")
_DEGREE_CELSIUS = re.compile(r"(?<![^\W\d_])[º˚∘] (?=[CF](?!\w))|℃")
_FORMULA_SPAN = re.compile(r"(\$\$.*?\$\$|\$[^$\n]*\$)", re.DOTALL)


def _fix_plain(text: str) -> str:
    text = _DEGREE_CELSIUS.sub(lambda m: "°C" if m.group() == "℃" else "°", text)
    return _FAKE_DEGREE.sub("°", text)


def fix_degree_text(markdown: str) -> str:
    """Đổi ký hiệu độ viết sai thành °C / °F, bỏ qua các đoạn công thức `$...$`."""
    parts = _FORMULA_SPAN.split(markdown)
    return "".join(part if i % 2 else _fix_plain(part) for i, part in enumerate(parts))
