"""Kiểm số liệu tất định: số trong câu trả lời phải có trong nguồn đã đưa cho model.

Model 7B thỉnh thoảng bịa số gần giống nguồn ("(65 ± 10) %" thay cho "(65 ± 15) %"). Hai loại
biểu thức được kiểm, đều tách biệt khỏi số hiệu mục ("6.3.1") và mã QTKĐ ("1.061"):
- ``a ± b``: cả cụm phải xuất hiện liền nhau trong ngữ cảnh (sau chuẩn hóa);
- ``số + đơn vị``: hai luật, chọn bằng ``llm.number_check.pair_mode``. ``warn`` (mặc định): chỉ cần số có
  trong ngữ cảnh, cặp số-đơn vị chưa thấy chỉ ghi log. ``enforce``: cả CẶP phải có trong ngữ cảnh, hoặc số
  nằm trong bảng mà tiêu đề / chú thích nêu đơn vị đó. Không quy đổi đơn vị. Số viết bằng chữ ("ba lần")
  nằm ngoài phạm vi, nên đơn vị "lần" không được kiểm.
``arithmetic`` bắt phép tính model tự làm ("= \\frac{52}{5} = 10,4"): số đứng cạnh phép toán mà không có trong
nguồn/câu hỏi. Chat không bao giờ để model tính, chỉ bộ tính Decimal với công thức đã duyệt.
Chỉ xử lý chuỗi; bảng tên đơn vị lấy từ ``llm.number_check.units``.
"""

from __future__ import annotations

import logging
import re
from functools import lru_cache

from core.settings_loader import get_settings

log = logging.getLogger(__name__)

_NUM = r"\d+(?:\.\d+)?"
_UNIT = (
    r"(?:mm/min|mm/s|r/min|mbar|bar|MPa|kPa|Pa|mm|cm|mL|ml|min|phút|giờ|giây|tháng|năm|ngày"
    r"|oC|°C|℃|kg|%|[hsLm])"
)
_PM = re.compile(rf"({_NUM})\s*±\s*({_NUM})")
_NUM_UNIT = re.compile(rf"(?<![\w.])({_NUM})\s*{_UNIT}(?![A-Za-zÀ-ỹ])")
_CITATION = re.compile(r"\[\d+\]")
_LATEX_CMD = re.compile(r"\\(?:left|right|text|mathrm|,|;|!)")


def _clean(text: str) -> str:
    """Bỏ LaTeX, đổi dấu phẩy thập phân thành dấu chấm, ghép nhóm nghìn ("1 400" -> "1400")."""
    t = text.replace("\\pm", "±").replace("\\%", "%").replace("\\times", "×")
    t = _LATEX_CMD.sub("", t).replace("$", "").replace("{", "").replace("}", "").replace(" ", " ")
    t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    t = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "", t)
    return t


def _canon(num: str) -> str:
    """'01' -> '1', '2.50' -> '2.5' để so số không phụ thuộc cách viết."""
    try:
        f = float(num)
    except ValueError:
        return num
    return str(int(f)) if f == int(f) else repr(f)


# Nối các số dùng chung một đơn vị: "(20 ± 5) °C", "từ 0.4 đến 60 MPa", "DN 50–65".
_CONNECT = r"(?:±|(?i:đến|tới)|÷|~|-|–|—)"
_VALUES = rf"{_NUM}(?:\s*\)?\s*{_CONNECT}\s*\(?\s*[-−]?\s*{_NUM})*"
_DN = re.compile(rf"(?<!\w)(DN)\s*(?:≤|<=|>=|≥|<|>|=|từ)?\s*({_VALUES})")
_UNIT_END = r"(?![A-Za-zÀ-ỹ0-9/³²])"


@lru_cache(maxsize=4)
def _unit_patterns(spellings: tuple[str, ...]) -> tuple[re.Pattern, re.Pattern]:
    """(số + đơn vị, đơn vị đứng một mình như trong tiêu đề bảng); tên dài được thử trước."""
    alt = "|".join(re.escape(s) for s in sorted(spellings, key=len, reverse=True))
    pair = re.compile(rf"(?<![\w.])({_VALUES})\s*\)?\s*({alt}){_UNIT_END}")
    mention = re.compile(rf"(?<![\w/])({alt}|DN){_UNIT_END}")
    return pair, mention


def _units() -> dict[str, str]:
    """Tên viết -> tên chuẩn."""
    table = get_settings().llm.number_check.units
    return {spelling: unit for unit, spellings in table.items() for spelling in (unit, *spellings)}


def _unit_text(text: str) -> str:
    """``_clean`` cộng cách viết đơn vị trong LaTeX: "^\\circ C" -> "°C", "m^3" -> "m³"."""
    t = re.sub(r"\^?\s*\{?\s*\\circ\s*\}?", "°", text).replace("\\leq", "≤").replace("\\le ", "≤ ")
    t = re.sub(r"\\[,;!]|~(?=\\mathrm)", " ", t)
    t = _clean(t).replace("^3", "³").replace("^2", "²")
    return re.sub(r"°\s+C(?![A-Za-zÀ-ỹ])", "°C", t)


def _found(text: str) -> list[tuple[str, str, str, str]]:
    """(số, đơn vị chuẩn, số như viết, đơn vị như viết) theo thứ tự xuất hiện."""
    names = _units()
    pair, _ = _unit_patterns(tuple(names))
    body = _unit_text(text)
    hits = [(m.start(1), m.group(1), names[m.group(2)], m.group(2)) for m in pair.finditer(body)]
    hits += [(m.start(2), m.group(2), "DN", "DN") for m in _DN.finditer(body)]
    return [
        (_canon(v), unit, v, written)
        for _, values, unit, written in sorted(hits, key=lambda h: h[0])
        for v in re.findall(_NUM, values)
    ]


def quantities(text: str) -> list[tuple[str, str]]:
    """Các cặp (số chuẩn hóa, đơn vị chuẩn) trong ``text``."""
    return [(value, unit) for value, unit, _, _ in _found(text)]


def _is_table_line(line: str) -> bool:
    """Bảng markdown hoặc dòng bảng đã tuyến tính hóa (retrieval/table_linearize.py)."""
    s = line.lstrip()
    return s.startswith(("|", "(Cột", "(Nhãn")) or " = " in s


def _header(table: list[str]) -> list[str]:
    """Các hàng tiêu đề của bảng markdown: đến trước hàng đầu tiên có ô chỉ là số (bảng nhiều tầng tiêu đề)."""
    for i, row in enumerate(table[1:], 1):
        if any(re.fullmatch(_NUM, cell.strip()) for cell in row.split("|")):
            return table[:i]
    return table[:1]


def _table_quantities(context: str) -> set[tuple[str, str]]:
    """Ô bảng thường chỉ có số, đơn vị nằm ở hàng tiêu đề hoặc chú thích bảng: ghép mọi số của bảng
    với các đơn vị nêu ở đó."""
    names = _units()
    _, mention = _unit_patterns(tuple(names))
    pairs: set[tuple[str, str]] = set()
    before: list[str] = []  # các dòng chữ ngay trên bảng (chú thích)
    table: list[str] = []
    for line in [*_unit_text(context).splitlines(), ""]:
        if _is_table_line(line):
            table.append(line)
            continue
        if table:
            linearized = not table[0].lstrip().startswith("|")
            header = " ".join(before[-3:] + (table if linearized else _header(table)))
            units = {names.get(m.group(1), m.group(1)) for m in mention.finditer(header)}
            values = {_canon(v) for row in table for v in re.findall(rf"(?<![\d.]){_NUM}", row)}
            pairs |= {(v, u) for v in values for u in units}
            table, before = [], []
        if line.strip():
            before.append(line)
    return pairs


def _unpaired(answer: str, context: str) -> list[str]:
    """Luật ``enforce``: cụm ``a ± b`` và từng cặp số-đơn vị phải có trong ``context``."""
    body = _CITATION.sub("", answer)
    bad = _unsupported_pm(_clean(body), _clean(context))
    pm_numbers = {_canon(n) for b in bad for n in re.findall(_NUM, b)}
    known = set(quantities(context)) | _table_quantities(context)
    for value, unit, written, unit_written in _found(body):
        if (value, unit) in known or value in pm_numbers:
            continue
        bad.append(f"DN {written}" if unit == "DN" else f"{written} {unit_written}")
    return list(dict.fromkeys(bad))


def unsupported(answer: str, context: str) -> list[str]:
    """Biểu thức số trong ``answer`` KHÔNG có trong ``context`` (rỗng = ổn)."""
    old = _unsupported_values(answer, context)
    new = _unpaired(answer, context)
    if get_settings().llm.number_check.pair_mode == "enforce":
        return new
    if extra := [b for b in new if b not in old]:
        log.warning("Cặp số-đơn vị chưa thấy trong nguồn (warn): %s", extra)
    return old


def _unsupported_pm(body: str, ctx: str) -> list[str]:
    ctx_pm = {(_canon(a), _canon(b)) for a, b in _PM.findall(ctx)}
    return [
        re.sub(r"\s+", " ", m.group(0))
        for m in _PM.finditer(body)
        if (_canon(m.group(1)), _canon(m.group(2))) not in ctx_pm
    ]


def _unsupported_values(answer: str, context: str) -> list[str]:
    """Luật ``warn``: cụm ``a ± b`` phải có; số kèm đơn vị chỉ cần số đó xuất hiện đâu đó trong nguồn."""
    body = _clean(_CITATION.sub("", answer))
    ctx = _clean(context)
    ctx_nums = {_canon(m) for m in re.findall(rf"(?<![\d.]){_NUM}", ctx)}
    bad = _unsupported_pm(body, ctx)
    pm_spans = [m.span() for m in _PM.finditer(body)]
    for m in _NUM_UNIT.finditer(body):
        if any(a <= m.start() < b for a, b in pm_spans):  # số trong "a ± b" đã kiểm cả cụm
            continue
        if _canon(m.group(1)) not in ctx_nums:
            bad.append(re.sub(r"\s+", " ", m.group(0)).strip())
    seen: set[str] = set()
    return [b for b in bad if not (b in seen or seen.add(b))]


_FRAC = re.compile(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")
_OPS = "=+×*/÷−"
# Số là toán hạng / kết quả: ngay sau hoặc ngay trước một phép toán (dấu "-" không tính: khoảng "(-40 đến ...)").
_OPERAND = re.compile(
    rf"(?:(?<=[{_OPS}])|(?<=[{_OPS}] ))(?<![\d.])({_NUM})(?![\d.])"
    rf"|(?<![\d.])({_NUM})(?![\d.])(?= ?[{_OPS}])"
)


def _numbers(text: str) -> set[str]:
    return {_canon(m) for m in re.findall(rf"(?<![\d.]){_NUM}", _clean(text))}


def arithmetic(answer: str, context: str) -> list[str]:
    """Số trong phép tính của ``answer`` (toán hạng hoặc kết quả) KHÔNG có trong ``context`` (rỗng = ổn)."""
    body = _FRAC.sub(r"(\1)/(\2)", _CITATION.sub("", answer))
    body = re.sub(r"\s+", " ", re.sub(r"[()\[\]]", " ", _clean(body)))
    known = _numbers(_FRAC.sub(r"(\1)/(\2)", context))
    out: list[str] = []
    for m in _OPERAND.finditer(body):
        num = _canon(m.group(1) or m.group(2))
        if num not in known and num not in out:
            out.append(num)
    return out
