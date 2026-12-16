"""Kiểm phiếu (hàm thuần): câu hỏi + phiếu + danh mục -> tính / hỏi lại / từ chối / đi đường cũ.

Model chỉ gợi ý gán số vào biến; mã tự đọc số, đơn vị và vị trí từ câu hỏi (spec mục 5, luật 1-8).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from core.settings_loader import get_settings
from formula_lab.engine import Invalid
from query import basic_calc, units
from query.chat_calc import _DOC_CODE, _NUMBER_TOKEN, _UNCLEAR_SIGN, _written_unit
from query.numbers import dot_style, is_ambiguous_dot, normalize_dotted, normalize_minus
from query.phieu import answer, formulas, quantity
from query.phieu.catalog import Op, Var
from query.phieu.extract import LOAI

_APPROXIMATE = re.compile(r"(?:khoảng|xấp xỉ|chừng|\bcỡ|\bgần|[±≤≥<>~≈])\s*$", re.I)
_LABEL_NUMBER = re.compile(
    r"(?:\bmục|\bđiều|phụ lục|\bbảng|\bhình|\blần|\bcấp(?:\s+chính\s+xác)?)\s*$", re.I
)
# Chữ đổi giá trị của số mà bộ đọc số không đọc ("âm 5", "5 nghìn", "5 bar rưỡi"): hỏi lại, không tính.
_SPOKEN_SIGN = re.compile(r"(?<!\w)(?:âm|trừ)\s*$", re.I)
_SCALE_WORD = re.compile(
    r"\s*(?:(?:nghìn|ngàn|triệu|tỷ|tỉ|vạn|chục|trăm|rưỡi)(?!\w)|phần (?!trăm))", re.I
)
_HALF_AFTER_UNIT = re.compile(r"\s*[^\s.,;?!]+\s+rưỡi(?!\w)", re.I)
# Chữ đổi giá trị của số mà bộ đọc số không đọc ("âm 5", "5 nghìn", "5 bar rưỡi"): hỏi lại, không tính.
_SPOKEN_SIGN = re.compile(r"(?<!\w)(?:âm|trừ)\s*$", re.I)
_SCALE_WORD = re.compile(
    r"\s*(?:(?:nghìn|ngàn|triệu|tỷ|tỉ|vạn|chục|trăm|rưỡi)(?!\w)|phần (?!trăm))", re.I
)
_HALF_AFTER_UNIT = re.compile(r"\s*[^\s.,;?!]+\s+rưỡi(?!\w)", re.I)
_RANGE_AFTER = re.compile(r"\s*(?:đến|÷|~|-|–)\s*")
_SYMBOL = re.compile(r"(\w+)\s*[=:]\s*$")
_CLAUSE = re.compile(r"[.;,?!](?!\d)")
_ASKS_VERDICT = re.compile(r"\bđạt\b", re.I)
_TARGET_LEAD = r"(?:bao nhiêu|mấy|sang|ra|thành|về)\s+(?:đơn vị\s+)?"


@dataclass(frozen=True)
class Value:
    key: str
    raw: str
    value: Decimal
    unit: str  # tên chuẩn của query.units, "%", "%RH" hoặc "" (câu không ghi)
    span: tuple[int, int]


@dataclass(frozen=True)
class Verdict:
    status: str  # compute | ask | refuse | passthrough
    op: Op | None = None
    values: tuple[Value, ...] = ()
    missing: tuple[Var, ...] = ()
    reason: str = ""
    detail: str = ""
    target: str = ""  # đơn vị của kết quả
    asks_verdict: bool = False


@dataclass(frozen=True)
class _Token:
    raw: str
    value: Decimal
    span: tuple[int, int]
    unit: str | None  # None: không ghi; "?...": đơn vị ngoài bảng


def _unit_after(text: str, pos: int) -> str | None:
    if re.compile(r"\s*phần trăm(?!\w)", re.I).match(text, pos):
        return "%"
    if re.compile(r"\s*phần trăm(?!\w)", re.I).match(text, pos):
        return "%"
    pattern = "|".join(re.escape(u) for u in units.spellings())
    m = re.compile(rf"[^\S\r\n]*(%RH|%FS|%|(?:{pattern})(?![\w/²³^]|\.\w))", re.I).match(text, pos)
    if m:
        written = m.group(1)
        if written.startswith("%"):
            return "%RH" if written.upper() == "%RH" else "%"
    else:
        found = _written_unit(text, pos)
        if not found:
            return None
        written = found[0]
    return units.lookup(written) or f"?{written}"


def _tokens(text: str, style: str) -> list[_Token]:
    return [
        _Token(
            m.group(),
            Decimal(normalize_dotted(m.group(), style)),
            m.span(),
            _unit_after(text, m.end()),
        )
        for m in _NUMBER_TOKEN.finditer(text)
    ]


def _same_text(a: str, b: str) -> bool:
    return re.sub(r"\s", "", a) == re.sub(r"\s", "", b)


def _match(item: dict, tokens: list[_Token], used: set[int], text: str, style: str) -> int | None:
    """Số trong câu khớp ``so`` của mục phiếu; ưu tiên đúng chữ, đúng đơn vị, nằm trong ``trich``."""
    written = str(item.get("so", "")).strip()
    try:
        wanted = Decimal(normalize_dotted(written, style))
    except (InvalidOperation, ValueError):
        return None
    quote = str(item.get("trich", ""))
    at = text.find(quote) if quote else -1
    unit = units.lookup(str(item.get("don_vi", "")))

    def rank(i: int) -> tuple:
        t = tokens[i]
        quoted = at >= 0 and at <= t.span[0] < at + len(quote)
        return (not _same_text(t.raw, written), t.unit != unit, not quoted, i)

    candidates = [i for i, t in enumerate(tokens) if i not in used and t.value == wanted]
    return min(candidates, key=rank) if candidates else None


def _explained(token: _Token, text: str, op: Op, values: list[Value], used: list[_Token]) -> bool:
    """Số không gán cho biến nào nhưng bỏ qua được (luật 3)."""
    start, end = token.span
    if _LABEL_NUMBER.search(text[:start]):
        return True
    if any(
        m.start() <= start and end <= m.end()
        for phrase in op.ignore
        for m in re.finditer(re.escape(phrase), text)
    ):
        return True
    if re.match(r"\s*lần\b", text[end:]):
        counts = {sum(v.key == var.key for v in values) for var in op.variables if var.series}
        return token.value in counts
    # cận dưới 0 của "0 đến X" khi X đã được dùng
    gap = _RANGE_AFTER.match(text, end)
    if token.value == 0 and gap:
        return any(t.span[0] == gap.end() for t in used)
    return False


def _cue_hits(segment: str, keys: list[str], cues: dict) -> dict[str, list[int]]:
    hits = {}
    for key in keys:
        found = [
            m.start()
            for cue in cues[key]
            for m in re.finditer(rf"(?<!\w){re.escape(cue)}(?!\w)", segment, re.I)
        ]
        if found:
            hits[key] = found
    return hits


def _roles_ok(text: str, op: Op, values: list[Value], tokens: list[_Token]) -> bool:
    """Luật 5: ``Ký hiệu = số`` và từ gợi ý quanh số không được ngược với biến model gán."""
    keys = {re.sub("_", "", v.key).lower(): v.key for v in op.variables}
    for v in values:
        symbol = _SYMBOL.search(text[: v.span[0]])
        named = symbol and keys.get(symbol.group(1).replace("_", "").lower())
        if named and named != v.key:
            return False
    if op.id == "ti_so" and {v.key for v in values} == {"tu", "mau"}:
        by_key = {v.key: v.span[0] for v in values}
        return by_key["tu"] < by_key["mau"]
    cues = get_settings().calc.phieu.cues
    competing = [v.key for v in op.variables if v.key in cues]
    if len(competing) < 2:
        return True
    supported = []
    for v in values:
        if v.key not in competing:
            continue
        start, end = v.span
        before = max(
            [t.span[1] for t in tokens if t.span[1] <= start]
            + [m.end() for m in _CLAUSE.finditer(text, 0, start)]
            + [0]
        )
        clause = _CLAUSE.search(text, end)
        after = min(
            [t.span[0] for t in tokens if t.span[0] >= end]
            + [clause.start() if clause else len(text)]
        )
        hits = _cue_hits(text[before:start], competing, cues)
        nearest = max(hits, key=lambda k: max(hits[k])) if hits else None
        if nearest is None:
            hits = _cue_hits(text[end:after], competing, cues)
            nearest = min(hits, key=lambda k: min(hits[k])) if hits else None
        if nearest and nearest != v.key:
            return False
        supported.append(nearest == v.key)
    return len(supported) < 2 or any(supported)


def _target(text: str, slip: dict, values: list[Value], op: Op) -> str:
    """Đơn vị người hỏi muốn nhận, đọc từ câu; ``don_vi_dich`` của model chỉ dùng khi chữ đó có trong câu."""
    pattern = "|".join(re.escape(u) for u in units.spellings())
    m = re.search(rf"{_TARGET_LEAD}({pattern})(?![\w/²³^])", text, re.I)
    if m and units.lookup(m.group(1)):
        return units.lookup(m.group(1))
    wanted = str(slip.get("don_vi_dich", "")).strip()
    name = units.lookup(wanted)
    if (
        name
        and name not in {v.unit for v in values}
        and re.search(rf"(?<!\w){re.escape(wanted)}(?!\w)", text)
    ):
        return name
    if op.id == "doi_don_vi":
        return ""
    by_key = {v.key: v.unit for v in values}
    return (
        by_key.get("chuan")
        or by_key.get("gia_tri")
        or next((v.unit for v in values if v.unit != "%"), "")
    )


def _dimension(unit: str) -> str:
    return unit if unit.startswith("%") else units.dimension(unit)


def _valid(slip: object, ops: tuple[Op, ...]) -> Op | str | None:
    """Phép được chọn, ``"khong"``, hoặc ``None`` khi phiếu sai cấu trúc."""
    if not isinstance(slip, dict) or slip.get("loai") not in LOAI:
        return None
    items = slip.get("bien")
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        return None
    if slip.get("phep") == "khong":
        return "khong"
    op = next((o for o in ops if o.id == slip.get("phep")), None)
    if op is None or any(i.get("ten") not in {v.key for v in op.variables} for i in items):
        return None
    return op


def check(question: str, phieu: dict | None, ops: tuple[Op, ...]) -> Verdict:
    if phieu is None:
        return Verdict("passthrough", reason="model_loi")
    op = _valid(phieu, ops)
    if op is None:
        return Verdict("passthrough", reason="json_hong")
    if phieu["loai"] == "tra_cuu":
        return Verdict("passthrough")
    text = _DOC_CODE.sub(lambda m: " " * len(m.group()), normalize_minus(question))
    raws = _NUMBER_TOKEN.findall(text)
    style = dot_style(raws, text)
    if isinstance(op, Op) and op.id == "trung_binh" and not basic_calc.mean_is_asked(question):
        # Model hay chọn phép gần nhất ("độ lệch chuẩn" -> trung bình): danh mục không có phép được hỏi.
        return Verdict("refuse", op, reason="ngoai_danh_muc")
    if isinstance(op, Op) and (other := quantity.mismatch(question, op)):
        return Verdict("refuse", op, reason="dai_luong_khac", detail=other)
    if op == "khong":
        reason = "ngoai_danh_muc" if phieu["loai"] == "ngoai_danh_muc" else "khong_co_cong_thuc"
        return Verdict("refuse", reason=reason)
    # Model hay ghi "ngoài danh mục" khi câu chưa có số nào; có số mà ghi vậy thì tin lời từ chối.
    if phieu["loai"] == "ngoai_danh_muc" and raws:
        return Verdict("refuse", op, reason="ngoai_danh_muc")

    def stop(status: str, reason: str, detail: str = "", **kwargs) -> Verdict:
        return Verdict(status, op, tuple(values), reason=reason, detail=detail, **kwargs)

    values: list[Value] = []
    tokens = _tokens(text, style)
    used: set[int] = set()
    for item in phieu["bien"]:  # luật 2
        i = _match(item, tokens, used, text, style)
        if i is None:
            return stop("ask", "so_khong_co_trong_cau", str(item.get("so", "")))
        used.add(i)
        t = tokens[i]
        values.append(Value(item["ten"], t.raw, t.value, t.unit or "", t.span))
    values.sort(key=lambda v: v.span)
    by_key = {v.key: v for v in op.variables}
    for v in values:
        if style == "ambiguous" and is_ambiguous_dot(v.raw):
            return stop("ask", "dau_cham_mo_ho", v.raw)
        lead = text[: v.span[0]]
        end = v.span[1]
        if (
            _UNCLEAR_SIGN.search(lead)
            or _SPOKEN_SIGN.search(lead)
            or _SCALE_WORD.match(text, end)
            or _HALF_AFTER_UNIT.match(text, end)
            or (_APPROXIMATE.search(lead) and not by_key[v.key].tolerance)
        ):
            return stop("ask", "so_khong_giai_thich", v.raw)
    if any(not v.series and sum(x.key == v.key for x in values) > 1 for v in op.variables):
        return stop("ask", "vai_tro_mo_ho")

    assigned = [tokens[i] for i in used]
    leftover = [
        t
        for i, t in enumerate(tokens)
        if i not in used and not _explained(t, text, op, values, assigned)
    ]
    if leftover:  # luật 3
        return stop("ask", "so_khong_giai_thich", ", ".join(t.raw for t in leftover))

    # luật 4: số trong dãy không ghi đơn vị dùng đơn vị ghi ở số sau cùng
    following: dict[str, str] = {}
    for i in range(len(values) - 1, -1, -1):
        v = values[i]
        if by_key[v.key].series:
            if v.unit:
                following[v.key] = v.unit
            else:
                values[i] = Value(v.key, v.raw, v.value, following.get(v.key, ""), v.span)
    if op.formula is not None:
        # Đơn vị khai của công thức có thể ngoài bảng query.units (kg/m3, m/s2, mm/min): viết đúng như khai thì nhận.
        values = [
            Value(v.key, v.raw, v.value, v.unit[1:], v.span)
            if v.unit.startswith("?") and v.unit[1:] == by_key[v.key].declared
            else v
            for v in values
        ]
    for v in values:
        if v.unit.startswith("?"):
            return stop("ask", "don_vi_la", v.unit[1:])
    for v in values:
        if by_key[v.key].unit == "%" and v.unit != "%":
            return stop("ask", "don_vi_thieu", v.raw)
    quantities = [v for v in values if by_key[v.key].unit != "%"]
    if op.formula is not None:
        # Mỗi biến của công thức có đơn vị khai riêng (ρ·g·h): số phải quy đổi được về đơn vị đó.
        for v in values:
            declared = by_key[v.key].declared
            if declared in ("1", ""):
                continue
            if not v.unit:
                return stop("ask", "don_vi_thieu", v.raw)
            if not formulas.convertible(v.unit, declared):
                return stop("ask", "don_vi_khac_loai", f"{v.unit}, {declared}")
    else:
        if any(v.unit for v in quantities) or op.id == "doi_don_vi":
            bare = [v for v in quantities if not v.unit]
            if bare:
                return stop("ask", "don_vi_thieu", bare[0].raw)
        if len({_dimension(v.unit) if v.unit else "" for v in quantities}) > 1:
            return stop("ask", "don_vi_khac_loai", ", ".join(v.unit for v in quantities))

    if not _roles_ok(text, op, values, tokens):  # luật 5
        return stop("ask", "vai_tro_mo_ho")

    present = {v.key for v in values}
    missing = tuple(v for v in op.variables if v.key not in present)
    if missing:  # luật 6
        return stop("ask", "thieu_bien", missing=missing)

    target = (
        op.formula["proposal"]["unit"]
        if op.formula is not None
        else _target(text, phieu, values, op)
    )
    if op.id == "doi_don_vi" and not target:
        return stop("ask", "don_vi_thieu", "đơn vị cần đổi sang")
    unit = quantities[0].unit if quantities else ""
    if op.formula is None and target and unit and _dimension(target) != _dimension(unit):
        return stop("refuse", "don_vi_khac_loai", f"{unit}, {target}")
    verdict = Verdict(
        "compute", op, tuple(values), target=target, asks_verdict=bool(_ASKS_VERDICT.search(text))
    )
    if op.kind in ("basic", "formula"):
        try:
            answer.compute(verdict)  # luật 7
        except Invalid as exc:
            return stop("refuse", "mien_gia_tri", str(exc))
    return verdict
