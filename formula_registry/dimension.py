"""Kiểm thứ nguyên và hệ số thang của một biểu thức công thức (hàm thuần, không đoán).

Mỗi biểu thức con có ``(dim, e)``: ``dim`` là số mũ (khối lượng, chiều dài, thời gian, nhiệt độ) và ``e`` là hệ số đổi
một đơn vị SỐ của giá trị biểu thức sang SI. Biến lấy ``e`` từ đơn vị đã khai. Hằng số 10^n ("/ 1000", "× 100") là hệ
số đổi đơn vị: nó làm số lớn lên c lần nên ``e`` chia c. Số thuần (2, 0,5, π) trung tính; hằng số khác mang đơn vị ẩn
nên không kiểm được (trượt). Kết quả đạt khi ``dim`` và ``e`` của biểu thức bằng của đơn vị kết quả:
ρ·g·h với h tính bằng mm mà kết quả ghi Pa thì ``e`` = 0,001 ≠ 1 (trượt); a/b × 100 ghi % thì ``e`` = 0,01 (đạt).
"""

from __future__ import annotations

import ast
import math
from fractions import Fraction

from formula_lab.engine import REGISTRY_UNITS as UNITS

# Loại đơn vị của engine -> (số mũ M, L, T, Θ, hệ số của đơn vị gốc của loại đó sang SI)
_KIND = {
    'pressure': ((1, -1, -2, 0), Fraction(1)),  # Pa
    'volume': ((0, 3, 0, 0), Fraction(1, 10**6)),  # mL
    'time': ((0, 0, 1, 0), Fraction(1)),  # s
    'viscosity': ((1, -1, -1, 0), Fraction(1)),  # Pa.s
    'speed': ((0, 1, -1, 0), Fraction(1, 60000)),  # mm/min
    'acceleration': ((0, 1, -2, 0), Fraction(1)),  # m/s2
    'temperature_difference': ((0, 0, 0, 1), Fraction(1)),
    'temperature': ((0, 0, 0, 1), Fraction(1)),
    'percent': ((0, 0, 0, 0), Fraction(1, 100)),
    'relative_humidity': ((0, 0, 0, 0), Fraction(1, 100)),
    'dimensionless': ((0, 0, 0, 0), Fraction(1)),
    'density': ((1, -3, 0, 0), Fraction(1)),
    'length': ((0, 1, 0, 0), Fraction(1)),
    'area': ((0, 2, 0, 0), Fraction(1)),
    'mass': ((1, 0, 0, 0), Fraction(1)),
    'inverse_pressure': ((-1, 1, 2, 0), Fraction(1)),
    'kinematic_viscosity': ((0, 2, -1, 0), Fraction(1, 10**6)),  # cSt = mm²/s
    'frequency': ((0, 0, -1, 0), Fraction(1)),  # Hz
    'rotation_rate': ((0, 0, -1, 0), Fraction(1, 60)),  # r/min
    'flow_rate': ((0, 3, -1, 0), Fraction(1, 3_600_000)),  # L/h; L/min = 60 L/h
    'ph': ((0, 0, 0, 0), Fraction(1)),  # pH: thang log, chỉ cộng/trừ với chính nó
    'inverse_temperature': ((0, 0, 0, -1), Fraction(1)),  # 1/°C
    'force': ((1, 1, -2, 0), Fraction(1)),  # N
    'surface_tension': ((1, 0, -2, 0), Fraction(1)),  # N/m
}
_NONE = (0, 0, 0, 0)
# Số thuần: không mang đơn vị. Hằng số vật lý biết rõ: (giá trị, dim, hệ số SI).
_PURE = {Fraction(n) for n in range(0, 13)} | {Fraction(1, 2), Fraction(1, 4), Fraction(3, 2)}
_PI = 3.141592653589793
_KNOWN = {Fraction('9.80665'): ((0, 1, -2, 0), Fraction(1))}


class Mismatch(ValueError):
    """Biểu thức không khớp đơn vị đã khai; thông điệp nói rõ vì sao."""


def unit_quantity(unit: str) -> tuple[tuple[int, ...], Fraction]:
    """(dim, hệ số SI của một đơn vị số) của đơn vị trong bảng engine; ngoài bảng thì ``Mismatch``."""
    if unit not in UNITS:
        raise Mismatch(f'đơn vị "{unit}" không có trong bảng quy đổi')
    kind, factor = UNITS[unit]
    dim, base = _KIND[kind]
    return dim, base * Fraction(factor)


def _power_of_ten(value: Fraction) -> bool:
    if value <= 0 or value == 1:
        return False
    n, d = value.numerator, value.denominator
    big = n if d == 1 else d
    if d != 1 and n != 1:
        return False
    while big % 10 == 0:
        big //= 10
    return big == 1


def _same(a: Fraction, b: Fraction) -> bool:
    return abs(float(a) - float(b)) <= 1e-9 * max(abs(float(a)), abs(float(b)), 1e-300)


def _mul(x, y):
    return tuple(a + b for a, b in zip(x[0], y[0], strict=True)), x[1] * y[1]


def _inv(x):
    return tuple(-a for a in x[0]), 1 / x[1]


def _pow(x, n: int):
    return tuple(a * n for a in x[0]), x[1] ** n


def quantity_of(expression: str, units: dict[str, str]) -> tuple[tuple[int, ...], Fraction]:
    """(dim, e) của biểu thức; ``units``: tên biến -> đơn vị đã khai (chuỗi trong bảng engine)."""
    tree = ast.parse(expression, mode='eval')

    def walk(n):
        if isinstance(n, ast.Expression):
            return walk(n.body)
        if isinstance(n, ast.Name):
            if n.id not in units:
                raise Mismatch(f'biến {n.id} chưa có đơn vị')
            return unit_quantity(units[n.id])
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            value = Fraction(str(n.value))
            if _power_of_ten(value):
                return _NONE, 1 / value  # hệ số đổi đơn vị
            if value in _KNOWN:
                return _KNOWN[value]
            if value in _PURE or abs(float(value) - _PI) < 1e-12:
                return _NONE, Fraction(1)
            raise Mismatch(f'hằng số {n.value} có thể mang đơn vị ẩn, không kiểm được')
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            return walk(n.operand)
        if isinstance(n, ast.BinOp):
            a, b = walk(n.left), walk(n.right)
            if isinstance(n.op, (ast.Add, ast.Sub)):
                if a[0] != b[0]:
                    raise Mismatch('cộng/trừ hai đại lượng khác thứ nguyên')
                if not _same(a[1], b[1]):
                    raise Mismatch('cộng/trừ hai số hạng khác đơn vị (hệ số thang lệch)')
                return a
            if isinstance(n.op, ast.Mult):
                return _mul(a, b)
            if isinstance(n.op, ast.Div):
                return _mul(a, _inv(b))
            if isinstance(n.op, ast.Pow) and isinstance(n.right, ast.Constant):
                return _pow(a, int(n.right.value))
            raise Mismatch('phép toán không kiểm được')
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            args = [walk(x) for x in n.args]
            name = n.func.id
            if name in ('abs', 'mean', 'rss') and len(args) == 1:
                return args[0]
            if name == 'max' and args:
                if any(x[0] != args[0][0] or not _same(x[1], args[0][1]) for x in args):
                    raise Mismatch('max của các đại lượng khác đơn vị')
                return args[0]
            if name == 'sqrt' and len(args) == 1:
                dim, e = args[0]
                if any(x % 2 for x in dim):
                    raise Mismatch('căn bậc hai của thứ nguyên lẻ')
                return tuple(x // 2 for x in dim), Fraction(math.sqrt(float(e))).limit_denominator(
                    10**12
                )
            if name == 'slope' and len(args) == 2:
                return _mul(args[1], _inv(args[0]))
        raise Mismatch('biểu thức có phần không kiểm được thứ nguyên')

    return walk(tree)


def check(expression: str, variable_units: dict[str, str], result_unit: str) -> None:
    """Không có gì nếu khớp; ``Mismatch`` (có lý do) nếu thứ nguyên hoặc hệ số thang sai."""
    try:
        dim, e = quantity_of(expression, variable_units)
    except SyntaxError as exc:
        raise Mismatch('biểu thức không hợp lệ') from exc
    want_dim, want_e = unit_quantity(result_unit)
    if dim != want_dim:
        raise Mismatch(
            f'thứ nguyên của biểu thức {dim} khác thứ nguyên của "{result_unit}" {want_dim}'
        )
    if not _same(e, want_e):
        raise Mismatch(
            f'hệ số thang lệch {float(e / want_e):g} lần so với đơn vị kết quả "{result_unit}" '
            '(đơn vị biến, hệ số 100 của %, hoặc hệ số đổi đơn vị)'
        )
