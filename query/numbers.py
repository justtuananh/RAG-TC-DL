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
from decimal import Context, Decimal

_SPACES = "   "
_GROUPED = rf"[1-9]\d{{0,2}}(?:(?:[{_SPACES}]\d{{3}})+|(?:\.\d{{3}})+)(?:,\d+)?"
_PLAIN = r"\d+(?:[.,]\d+)?"
# Chỉ nhóm không bắt (?:...) để chỗ dùng tự bọc nhóm bắt của mình.
# Không phải nhóm nghìn dù đúng dạng (chỉ xét dấu cách thường; NBSP là chủ ý ngăn nghìn của Word):
# - từ ba nhóm ba chữ số không nhóm nào là "000" ("100 200 300") là một dãy số, không phải số trăm triệu;
_LIST_GROUP = r"(?: (?!000)\d{3})"
_LIST = rf"[1-9]\d\d{_LIST_GROUP}{{2,}}(?![\d,.]| \d{{3}})"
# - số ba chữ số đứng sau một số ba chữ số khác là phần tử kế tiếp của dãy đó, không mở đầu một nhóm mới;
_NEXT_ITEM = r"(?<=(?<![\d.,])\d{3} )\d{3}"
# - "lần 1 100 bar": số thứ tự rồi mới tới số đo.
_ORDINAL = r"(?<=[Ll][ầẦ]n )\d "
NUMBER = rf"(?<![\d.,])(?:(?!{_LIST}|{_NEXT_ITEM}|{_ORDINAL}){_GROUPED}|{_PLAIN})(?!\d)"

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


# Ngày viết bằng dấu chấm ("9.12", "09.12", "9.12.2026"): ngày 1-31, tháng 1-12. Chỉ coi là ngày khi có ngữ cảnh
# ngày tháng: đứng sau "ngày", hoặc theo sau là năm (".2026", "/2026", " năm 2026"). "9.12" trơ trọi vẫn có thể là
# số thập phân nên giữ nguyên.
_DAY_MONTH = r"(?<![\d.,])(?:0?[1-9]|[12]\d|3[01])\.(?:0?[1-9]|1[0-2])(?![\d,])"
_DATE_AFTER_WORD = re.compile(rf"\bng[àa]y[^\S\r\n]*({_DAY_MONTH})", re.IGNORECASE)
_DATE_BEFORE_YEAR = re.compile(
    rf"({_DAY_MONTH})(?=[./]\d{{4}}(?!\d)|\s+n[ăa]m\s+\d{{4}}(?!\d))", re.IGNORECASE
)


def date_tokens(text: str) -> list[str]:
    """Các số dạng ngày ("9.12") có ngữ cảnh ngày tháng trong câu, đúng như ``NUMBER`` khớp."""
    spans = {
        m.span(1): m.group(1)
        for p in (_DATE_AFTER_WORD, _DATE_BEFORE_YEAR)
        for m in p.finditer(text)
    }
    return [v for _, v in sorted(spans.items())]


def dot_style(raws, text: str | None = None) -> str:
    """Kiểu dấu chấm của các số người dùng viết (mỗi phần tử là một số đã khớp ``NUMBER``, có thể kèm dấu).

    - "decimal": có số một dấu chấm không thể là nhóm nghìn (phần sau dấu chấm khác 3 chữ số, phần nguyên là
      "0" hay dài hơn 3 chữ số: "0.125", "10.2"), nên mọi số một dấu chấm đều là thập phân;
    - "ambiguous": mọi số một dấu chấm đều đúng dạng nhóm nghìn ("1.250"), không phân biệt được;
    - "none": không có số một dấu chấm. Số nhiều nhóm ("1.400.000") luôn là ngăn nghìn, không phải bằng chứng.

    ``text``: câu chứa các số; nếu có, số là ngày ("ngày 9.12", "9.12.2026") không tính là bằng chứng.
    """
    dates = date_tokens(text) if text else []
    dotted = []
    for r in raws:
        if r in dates:
            dates.remove(r)
        elif is_one_dot(r):
            dotted.append(r)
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


def format_plain(d: Decimal) -> str:
    """Số kiểu Việt, không dạng mũ, không cắt chữ số (khác ``format_decimal``: 1e-9 không thành 0)."""
    text = format(d, "f")
    return (text.rstrip("0").rstrip(".") if "." in text else text).replace(".", ",")


def format_significant(d: Decimal, digits: int = 7) -> str:
    """Như ``format_plain``, làm tròn còn ``digits`` chữ số có nghĩa."""
    return format_plain(Context(prec=digits).plus(d))
