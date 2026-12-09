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
# Dấu trừ cách chữ số bằng khoảng trắng ngang ("δmax = - 0,2", "x: – 0,1", "( - 2)") là dấu âm chỉ khi đứng ngay sau
# `=`, `:` hoặc `(`. Không vượt dòng: gạch đầu dòng "- 10,2" ở đầu dòng giữ nguyên; sau chữ số là phép trừ/dải số.
_SPACED_MINUS = re.compile(r"([=:(][^\S\r\n]*)[-–—][^\S\r\n]+(?=\d)")


def normalize_minus(text: str) -> str:
    """Đưa dấu trừ về "-" để các bộ đọc số không mất dấu âm: "−" (U+2212) luôn đổi; "–"/"—" chỉ đổi khi là dấu
    âm ("= –0,15", "(–2)"), không đổi khi là dải số ("0,2 – 0,3"); dấu trừ có cách sau `=`, `:`, `(` được nối
    vào số ("= - 0,2" → "= -0,2")."""
    text = _SPACED_MINUS.sub(r"\1-", text.replace("\u2212", "-"))
    return _DASH_MINUS.sub("-", text)


_ONE_DOT = re.compile(r"[+-]?\d+\.\d+")
# Một nhóm nghìn kiểu Việt ("1.250"): có thể là 1250 hoặc 1,25.
_DOT_THOUSANDS_LIKE = re.compile(r"[+-]?[1-9]\d{0,2}\.\d{3}")


def is_one_dot(raw: str) -> bool:
    """Số có đúng một dấu chấm và không có dấu phẩy ("1.250", "0.125", "10.2")."""
    return bool(_ONE_DOT.fullmatch(raw))


def is_ambiguous_dot(raw: str) -> bool:
    """Số một dấu chấm đọc được cả thành nhóm nghìn lẫn thập phân ("1.250")."""
    return bool(_DOT_THOUSANDS_LIKE.fullmatch(raw))


def dot_style(raws) -> str:
    """Kiểu dấu chấm của các số người dùng viết (mỗi phần tử là một số đã khớp ``NUMBER``, có thể kèm dấu).

    - "decimal": có số một dấu chấm không thể là nhóm nghìn (phần sau dấu chấm khác 3 chữ số, phần nguyên là
      "0" hay dài hơn 3 chữ số: "0.125", "10.2"), nên mọi số một dấu chấm đều là thập phân;
    - "ambiguous": mọi số một dấu chấm đều đúng dạng nhóm nghìn ("1.250"), không phân biệt được;
    - "none": không có số một dấu chấm. Số nhiều nhóm ("1.400.000") luôn là ngăn nghìn, không phải bằng chứng.
    """
    dotted = [r for r in raws if is_one_dot(r)]
    if not dotted:
        return "none"
    return "ambiguous" if all(is_ambiguous_dot(r) for r in dotted) else "decimal"


def normalize_dotted(raw: str, style: str) -> str:
    """``normalize`` theo kiểu dấu chấm của cả câu: kiểu "decimal" đọc số một dấu chấm là thập phân."""
    if style == "decimal" and is_one_dot(raw):
        raw = raw.replace(".", ",")
    return normalize(raw)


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
