"""Đọc số trong câu hỏi tiếng Việt, tất định.

Số viết theo ba kiểu mà người dùng và chính tài liệu QTKĐ đều dùng:
- dấu phẩy thập phân: ``2,5``;
- dấu cách (kể cả NBSP do Word sinh ra) ngăn nghìn: ``1 400``;
- dấu chấm ngăn nghìn kiểu Việt Nam: ``1.400`` hoặc ``1.400.000``.

Nhóm nghìn luôn có đúng 3 chữ số và không bắt đầu bằng 0, nên ``0.125`` và ``2.5`` vẫn là số thập phân.
Đọc sai ở đây làm mất chữ số ("1 400 bar" thành "400 bar"), nên mọi bộ tính tất định dùng chung một mẫu.
"""

from __future__ import annotations

import re
from decimal import Decimal

_SPACES = "   "
_GROUPED = rf"[1-9]\d{{0,2}}(?:(?:[{_SPACES}]\d{{3}})+|(?:\.\d{{3}})+)(?:,\d+)?"
_PLAIN = r"\d+(?:[.,]\d+)?"
# Chỉ nhóm không bắt (?:...) để chỗ dùng tự bọc nhóm bắt của mình.
NUMBER = rf"(?<![\d.,])(?:{_GROUPED}|{_PLAIN})(?!\d)"

_DOT_GROUPS = re.compile(r"[1-9]\d{0,2}(?:\.\d{3})+")


# Gạch ngang dài ("–", "—") làm dấu âm chỉ khi dính liền chữ số và đứng sau đầu chuỗi, khoảng trắng hoặc `=:;(,`;
# "5 – 10" (có cách) là dải số nên giữ nguyên.
_DASH_MINUS = re.compile(r"(?<![^\s=:;(,])[–—](?=\d)")


def normalize_minus(text: str) -> str:
    """Đưa dấu trừ Unicode về "-" để các bộ đọc số không mất dấu âm: "−" (U+2212) luôn đổi; "–"/"—" chỉ đổi
    khi là dấu âm ("= –0,15", "(–2)"), không đổi khi là dải số ("0,2 – 0,3")."""
    return _DASH_MINUS.sub("-", text.replace("\u2212", "-"))


def normalize(raw: str) -> str:
    """Đưa số đã khớp ``NUMBER`` (có thể kèm dấu +/-) về dạng chuỗi thập phân: ``"1.400,5"`` -> ``"1400.5"``."""
    sign = raw[0] if raw[:1] in "+-" else ""
    body = re.sub(f"[{_SPACES}]", "", raw[len(sign) :])
    if "," in body:
        whole, frac = body.split(",", 1)
        return f"{sign}{whole.replace('.', '')}.{frac}"
    if _DOT_GROUPS.fullmatch(body):
        return sign + body.replace(".", "")
    return sign + body


def format_decimal(d: Decimal) -> str:
    """Số kiểu Việt (dấu phẩy thập phân), tối đa 6 chữ số thập phân, không dạng mũ."""
    if d == d.to_integral_value():
        return format(d.to_integral_value(), "f")
    q = Decimal(10) ** (-6 if abs(d) >= 1 else -8)
    return format(d.quantize(q), "f").rstrip("0").rstrip(".").replace(".", ",")
