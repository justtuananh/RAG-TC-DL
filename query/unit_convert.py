"""Quy đổi đơn vị thuần túy, tất định (không qua LLM, không cần công thức duyệt).

Câu chỉ có MỘT đại lượng ``<số> <đơn vị>`` và MỘT đơn vị đích ("quy đổi 5 bar sang kPa", "5 bar bằng
bao nhiêu kPa") thì không phải bài toán kiểm định: chỉ cần hệ số của bảng ``UNITS`` (bộ tính Decimal
``formula_lab.engine``). Câu có đại lượng thứ hai hoặc không đúng mẫu trả ``None`` để chat đi tiếp như cũ.

Cờ ``calc.extended_units`` đổi sang bảng ``query.units`` (psi, mbar, kg/cm², °C/°F, r/min...), nhận thêm
"bằng mấy", "ứng với bao nhiêu" và giữ dấu âm; tắt cờ thì như cũ.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Context, Decimal
from functools import lru_cache

from core.settings_loader import get_settings
from formula_lab.engine import UNITS, Invalid
from query import units
from query.chat_calc import _fmt
from query.numbers import NUMBER, normalize

_NON_UNITS = {"1", "%", "delta_degC"}
# Lưu lượng chỉ phục vụ quy đổi nên để ở đây, không thêm vào bảng UNITS dùng chung của sổ công thức.
# Gốc là L/h, hệ số nguyên để phép đổi không mất chữ số (1 L/min = 60 L/h).
_FLOW_UNITS = {"L/h": ("flow", "1"), "L/min": ("flow", "60"), "m3/h": ("flow", "1000")}
_TABLE = {**UNITS, **_FLOW_UNITS}
_BY_LOWER = {k.lower(): k for k in _TABLE if k not in _NON_UNITS}
_UNIT_ALIASES = {"phút": "min", "giây": "s", "giờ": "h"}
_BY_LOWER |= {k: v for k, v in _UNIT_ALIASES.items() if v in UNITS}
_UNIT = "|".join(re.escape(u) for u in sorted(_BY_LOWER, key=len, reverse=True))
_NUM = rf"({NUMBER})"
_END = r"(?![\w/.]*\w)"  # đơn vị không được dính tiếp chữ/số/'/' (tránh "bar" trong "barrel", "m" trong "mm/s")
_NUMBER_ANY = re.compile(rf"(?<![A-Za-z])(?:{NUMBER})")  # "3" trong "m3/h" không phải số liệu


_SIGNIFICANT = Context(prec=7)
_KGF_WRITTEN = {"kg/cm2", "kg/cm²"}
_TEMPERATURE_FORMULA = {("°C", "°F"): "°F = °C × 9/5 + 32", ("°F", "°C"): "°C = (°F − 32) × 5/9"}


@dataclass(frozen=True)
class Conversion:
    text: str


def _patterns(unit: str, num: str, lead: str, ask: str, asked_with: str) -> list[re.Pattern]:
    verbs = get_settings().calc.convert_verbs
    pre = r"(?:hãy\s+|vui lòng\s+|giúp\s+|cho\s+(?:tôi|mình)\s+|áp suất\s+|giá trị\s+)*"
    qty = rf"{num}\s*({unit}){_END}"
    target = rf"({unit}){_END}"
    return [
        re.compile(
            rf"^{lead}{pre}(?:{verbs})\s+{qty}\s+(?:sang|ra|thành|về|qua)\s+{target}\W*$", re.I
        ),
        re.compile(
            rf"^{lead}{pre}{qty}\s+(?:bằng|=|là|tương đương|{asked_with})\s+{ask}\s+{target}\W*$",
            re.I,
        ),
        re.compile(
            rf"^{lead}{pre}{qty}\s+(?:{verbs})\s+(?:sang|ra|thành)\s+{target}"
            r"(?:\s+(?:là|được|bằng)\s+bao nhiêu)?\W*$",
            re.I,
        ),
        re.compile(
            rf"^{lead}{pre}(?:{verbs})\s+{qty}\s+(?:sang|ra|thành|về|qua)\s+đơn vị\s+{target}\W*$",
            re.I,
        ),
    ]


def _match(message: str, patterns: list[re.Pattern]) -> re.Match | None:
    return next((m for pat in patterns if (m := pat.match(message.strip()))), None)


def try_convert(message: str) -> Conversion | None:
    cfg = get_settings().calc
    if not cfg.convert_enabled or len(_NUMBER_ANY.findall(message)) != 1:
        return None
    return _convert_extended(message) if cfg.extended_units else _convert_basic(message)


def _convert_basic(message: str) -> Conversion | None:
    m = _match(
        message,
        _patterns(_UNIT, _NUM, r"\W*", r"bao nhiêu", r"tương ứng(?:\s+với)?"),
    )
    if m is None:
        return None
    value, src, dst = m.group(1), _BY_LOWER[m.group(2).lower()], _BY_LOWER[m.group(3).lower()]
    num = Decimal(normalize(value))
    (cat_s, f_s), (cat_d, f_d) = _TABLE[src], _TABLE[dst]
    if cat_s != cat_d:
        return _mismatch(src, dst)
    factor = Decimal(f_s) / Decimal(f_d)
    return Conversion(
        f"{_fmt(num)} {src} = {_fmt(num * factor)} {dst} (hệ số: 1 {src} = {_fmt(factor)} {dst})."
    )


@lru_cache(maxsize=1)
def _extended_unit_pattern() -> str:
    return "|".join(re.escape(u) for u in units.spellings())


def _convert_extended(message: str) -> Conversion | None:
    # Đầu câu không được nuốt dấu trừ: "-5 độ C" mà đọc thành 5 là sai tự tin.
    m = _match(
        message,
        _patterns(
            _extended_unit_pattern(),
            rf"([+\-−]?{NUMBER})",
            r"[^\w+\-−]*",
            r"(?:bao nhiêu|mấy)",
            r"(?:tương\s+)?ứng(?:\s+với)?",
        ),
    )
    if m is None:
        return None
    src, dst = units.lookup(m.group(2)), units.lookup(m.group(3))
    if src is None or dst is None:
        return None
    num = Decimal(normalize(m.group(1).replace("−", "-")))
    try:
        result = units.convert(num, src, dst)
    except Invalid:
        return _mismatch(src, dst)
    text = f"{_plain(num)} {src} = {_rounded(result)} {dst}"
    factor = units.factor(src, dst)
    if factor is None:
        text += f" ({_TEMPERATURE_FORMULA[src, dst]})."
    else:
        text += f" (hệ số: 1 {src} = {_rounded(factor)} {dst})."
    if _KGF_WRITTEN & {m.group(2).lower(), m.group(3).lower()}:
        text += " (hiểu kg/cm² là kgf/cm²)"
    return Conversion(text)


def _mismatch(src: str, dst: str) -> Conversion:
    return Conversion(f"Không quy đổi được: {src} và {dst} không cùng loại đại lượng.")


def _plain(d: Decimal) -> str:
    """Số kiểu Việt, không dạng mũ, không cắt chữ số (khác ``_fmt``: 1e-9 không thành 0)."""
    text = format(d, "f")
    return (text.rstrip("0").rstrip(".") if "." in text else text).replace(".", ",")


def _rounded(d: Decimal) -> str:
    return _plain(_SIGNIFICANT.plus(d))
