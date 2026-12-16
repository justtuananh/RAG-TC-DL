"""Bảng đơn vị đóng trên pint.

Chữ người dùng KHÔNG đưa thẳng vào pint: pint đọc ``kg/cm2`` là khối lượng trên diện tích, ``rpm``
là radian mỗi phút, ``%RH`` là phần trăm nhân ronnahenry. Chỉ tên trong bảng mới được nhận.
``r/min`` và ``Hz`` đếm số vòng (1/phút, 1/s), không tính radian.
"""

from __future__ import annotations

from decimal import Decimal
from functools import lru_cache

from formula_lab.engine import Invalid

# tên chuẩn: (loại đại lượng, biểu thức pint)
_UNITS = {
    "Pa": ("pressure", "pascal"),
    "kPa": ("pressure", "kilopascal"),
    "MPa": ("pressure", "megapascal"),
    "hPa": ("pressure", "hectopascal"),
    "bar": ("pressure", "bar"),
    "mbar": ("pressure", "millibar"),
    "psi": ("pressure", "psi"),
    "mmHg": ("pressure", "mmHg"),
    "kgf/cm2": ("pressure", "kilogram_force / centimeter ** 2"),
    "mL": ("volume", "milliliter"),
    "cm3": ("volume", "centimeter ** 3"),
    "L": ("volume", "liter"),
    "mm": ("length", "millimeter"),
    "cm": ("length", "centimeter"),
    "m": ("length", "meter"),
    "mm2": ("area", "millimeter ** 2"),
    "m2": ("area", "meter ** 2"),
    "g": ("mass", "gram"),
    "kg": ("mass", "kilogram"),
    "s": ("time", "second"),
    "min": ("time", "minute"),
    "h": ("time", "hour"),
    "Pa.s": ("viscosity", "pascal * second"),
    "mPa.s": ("viscosity", "millipascal * second"),
    "mm/min": ("speed", "millimeter / minute"),
    "mm/s": ("speed", "millimeter / second"),
    "L/h": ("flow", "liter / hour"),
    "L/min": ("flow", "liter / minute"),
    "m3/h": ("flow", "meter ** 3 / hour"),
    "°C": ("temperature", "degC"),
    "°F": ("temperature", "degF"),
    "Hz": ("frequency", "1 / second"),
    "r/min": ("frequency", "1 / minute"),
}
_ALIASES = {
    "kg/cm2": "kgf/cm2",
    "kg/cm²": "kgf/cm2",
    "l": "L",
    "cm³": "cm3",
    "lít": "L",
    "phút": "min",
    "giây": "s",
    "giờ": "h",
    "oC": "°C",
    "℃": "°C",
    "độ C": "°C",
    "độ F": "°F",
    "rpm": "r/min",
    "vòng/phút": "r/min",
}
_NAMES = {name: name for name in _UNITS} | _ALIASES
_BY_LOWER = {written.lower(): name for written, name in _NAMES.items()}


def lookup(written: str) -> str | None:
    """Tên chuẩn của một cách viết, ``None`` nếu ngoài bảng.

    Không phân biệt hoa thường, trừ hai chỗ dễ sai nghĩa: ký hiệu một chữ ("M" không phải mét) và
    tiền tố m/M viết lẫn hoa thường ("mPa" là mili, không phải "MPa").
    """
    if written in _NAMES:
        return _NAMES[written]
    name = _BY_LOWER.get(written.lower())
    if name is None or len(written) == 1:
        return None
    mixed = not (written.islower() or written.isupper())
    if mixed and written[0] != name[0] and written[0].lower() == name[0].lower() == "m":
        return None
    return name


def spellings() -> list[str]:
    """Mọi cách viết được nhận, dài trước (để dựng regex)."""
    return sorted(_NAMES, key=len, reverse=True)


def dimension(unit: str) -> str:
    return _spec(unit)[0]


def convert(value: Decimal, src: str, dst: str) -> Decimal:
    """Đổi ``value`` từ ``src`` sang ``dst`` (tên chuẩn). Khác loại đại lượng thì ``Invalid``."""
    (cat_src, expr_src), (cat_dst, expr_dst) = _spec(src), _spec(dst)
    if cat_src != cat_dst:
        raise Invalid(f"{src} và {dst} không cùng loại đại lượng.")
    if src == dst:
        return value
    if cat_src == "frequency":  # "1 / minute" là đơn vị kèm số, không phải tên đơn vị đích
        per_minute = {"Hz": Decimal(60), "r/min": Decimal(1)}
        return value * per_minute[src] / per_minute[dst]
    registry = _registry()
    return registry.Quantity(value, expr_src).to(expr_dst).magnitude


def factor(src: str, dst: str) -> Decimal | None:
    """Hệ số ``1 src = ? dst``; ``None`` khi phép đổi không phải phép nhân (nhiệt độ)."""
    if src != dst and dimension(src) == "temperature":
        return None
    return convert(Decimal(1), src, dst)


def _spec(unit: str) -> tuple[str, str]:
    if unit not in _UNITS:
        raise Invalid(f"Đơn vị chưa hỗ trợ: {unit}.")
    return _UNITS[unit]


@lru_cache(maxsize=1)
def _registry():
    """pint nạp khi dùng lần đầu (khoảng 0,5 s), không ghi cache ra đĩa."""
    import pint

    return pint.UnitRegistry(non_int_type=Decimal, cache_folder=None)
