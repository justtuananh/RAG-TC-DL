"""Tính trong chat bằng công thức ĐÃ DUYỆT (``formula_registry``).

Chat không tự tính: model 7B tính nhẩm sai và không kiểm đơn vị. Ở đây phép tính luôn do bộ tính
Decimal ``formula_lab.engine`` thực hiện trên công thức mà người duyệt đã phê duyệt đúng phiên bản
hiện tại; công thức nháp không bao giờ được dùng. Model chỉ làm một việc hẹp: đọc số liệu có sẵn
trong câu hỏi (JSON), và mỗi số trích ra phải xuất hiện NGUYÊN VĂN trong câu hỏi.

Kết quả của ``try_calc``:
- ``None``: không phải yêu cầu tính, hoặc chưa có công thức đã duyệt khớp -> luồng chat như cũ.
- ``ask``: khớp công thức nhưng thiếu số liệu -> hỏi lại đúng đại lượng còn thiếu.
- ``invalid``: bộ tính từ chối (đơn vị không tương thích, ngoài miền giá trị) -> nêu lý do.
- ``answer``: đã tính -> khối "KẾT QUẢ TÍNH" đưa vào ngữ cảnh để model diễn đạt và so với giới hạn.
Điều kiện áp dụng của công thức được nêu trong kết quả để người dùng tự đối chiếu.
"""

from __future__ import annotations

import json
import logging
import re
import unicodedata
from dataclasses import dataclass, field, replace
from decimal import Decimal, InvalidOperation

from core.settings_loader import get_settings
from formula_lab.engine import UNITS, Invalid
from formula_registry.analyze import GREEK_NAME, describe
from formula_registry.store import Registry
from llm import generator
from query.numbers import (
    NUMBER,
    dot_style,
    format_decimal,
    is_ambiguous_dot,
    normalize_dotted,
    normalize_minus,
)
from retrieval import router

logger = logging.getLogger(__name__)

_UNIT_ALIASES = {"phút": "min", "giây": "s", "giờ": "h", "oc": "°C", "℃": "°C", "độ c": "°C"}
_UNITS_BY_LOWER = {k.lower(): k for k in UNITS} | {
    k: v for k, v in _UNIT_ALIASES.items() if v in UNITS
}
_UNIT_ALT = "|".join(re.escape(u) for u in sorted(_UNITS_BY_LOWER, key=len, reverse=True))
_QTY = re.compile(rf"(?<![\w.,])(-?{NUMBER})\s*({_UNIT_ALT})(?![A-Za-zÀ-ỹ/])", re.IGNORECASE)
_NUMBER = re.compile(r"(?<![\w.,])-?\d+(?:[.,]\d+)?")
# Câu trả lời "hỏi lại số liệu" của chính module này: lượt sau chỉ gửi số liệu thì ghép với câu hỏi trước.
ASK_PREFIX = "Chưa đủ số liệu để tính theo công thức"
# Từ chức năng tiếng Việt: không dùng để khớp tên đại lượng.
_STOP = frozenset(
    "la cua va hay hoac co khong duoc bi bao nhieu gi nao the nhu sao nhung cac mot nay do khi thi "
    "ma de trong theo voi cho tu den ve can phai bang tai o neu rat hoi toi ban tinh cua".split()
)


@dataclass
class CalcOutcome:
    kind: str  # "answer" | "ask" | "invalid"
    text: str = ""  # trả lời tất định cho ask / invalid
    block: str = ""  # khối KẾT QUẢ TÍNH cho ngữ cảnh LLM (answer)
    summary: str = (
        ""  # cùng nội dung không kèm dòng hướng dẫn: câu trả lời tất định khi model diễn đạt sai số
    )
    results: list[dict] = field(default_factory=list)
    question: str = (
        ""  # câu hỏi đã ghép với lượt hỏi lại số liệu: dùng để tìm nguồn và hỏi LLM (answer)
    )
    recheck: bool = False  # lượt "tính sai / tính lại": trả lời tất định, không qua LLM
    steps: str = ""  # công thức của tài liệu, số liệu và phép thay số, nối vào câu trả lời (answer)
    matched: bool = False  # ask: đã gán được ít nhất một số liệu vào công thức


# Chữ Hy Lạp → tên, cùng bảng với bộ phân tích công thức (``analyze.GREEK_NAME``: Δ/∆, µ/μ, κ, ξ, ζ...) để chat và
# khoá biến khớp nhau. Khoá biến viết bằng tên ("delta_max"), người dùng gõ ký hiệu ("δmax", "ΔP", "∆P"). Thêm dạng
# chữ biến thể (ϕ ϵ ϑ ϱ ς) và π.
_GREEK = {g.lower(): name for g, name in GREEK_NAME.items()} | {
    "ϕ": "phi", "ϵ": "epsilon", "ϑ": "theta", "ϱ": "rho", "ς": "sigma", "π": "pi",
}  # fmt: skip
_GREEK_RE = re.compile("|".join(map(re.escape, _GREEK)))
# Tên → chữ thường chuẩn (delta → δ, mu → μ): chữ đầu tiên của bảng cho mỗi tên.
_GREEK_NAME = {n: g for g, n in reversed(list(_GREEK.items()))}


def _fold(text: str) -> str:
    """Bỏ dấu, chữ Hy Lạp thành tên ASCII như khóa biến của bộ tính ("δmax" -> "deltamax" khớp ``delta_max``)."""
    t = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return _GREEK_RE.sub(lambda m: _GREEK[m.group()], t)


def _key_forms(text: str) -> set[str]:
    """Các từ [a-z0-9]+ của câu và mọi cặp từ liền kề ghép lại ("δ max" → "deltamax"), để khớp khoá biến
    dù người dùng gõ liền, cách hoặc có gạch dưới."""
    words = re.findall(r"[a-z0-9]+", _fold(text))
    return set(words) | {a + b for a, b in zip(words, words[1:], strict=False)}


def _symbol(key: str) -> str:
    """Khoá bắt đầu bằng tên chữ Hy Lạp thì đổi phần đó thành chữ: delta_max → δ_max."""
    name = re.match(r"[a-z]+", key)
    if name and name.group() in _GREEK_NAME:
        return _GREEK_NAME[name.group()] + key[name.end() :]
    return key


def _key(name: str) -> str:
    """Khóa biến so được với ký hiệu: "delta_max", "δmax", "δ max" -> "deltamax"."""
    return re.sub(r"[^a-z0-9]", "", _fold(name))


def _tokens(text: str, min_len: int = 2) -> set[str]:
    """Từ đã bỏ dấu. Mã lẫn chữ và số ("PLT200") cho cả từ nguyên và từng phần ("plt", "200") để khớp
    cách viết có gạch nối ("PLT-200")."""
    words = set()
    for word in re.findall(r"[a-z0-9]+", _fold(text)):
        words.add(word)
        words.update(re.findall(r"[a-z]+|[0-9]+", word))
    return {t for t in words if len(t) >= min_len and t not in _STOP}


# Đuôi " - QTKĐ 1.159" / " — QTHC 1.025:2009 (…)" và số thứ tự "(1)", "(D.5)" trong tên công thức: không phải
# lời mô tả đại lượng, không tính vào tỷ lệ khớp tên.
_TITLE_SUFFIX = re.compile(r"\s+[-–—]\s+(?:QTK[ĐD]|QTHC|TCVN|ĐLVN|DLVN|A\d)\b.*$", re.IGNORECASE)
_TITLE_NUMBER = re.compile(r"\((?:[A-Z]\.)?\d+(?:\.\d+)*\)")


def _title_words(title: str) -> set[str]:
    return _tokens(_TITLE_NUMBER.sub(" ", _TITLE_SUFFIX.sub("", title)), min_len=1)


def _decimal(raw: object) -> Decimal | None:
    try:
        d = Decimal(str(raw).strip().replace(",", "."))
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


# Số đứng riêng trong câu (không dính vào chữ như "Pm100", "V2.1"), kèm dấu; đọc theo mẫu chung ``NUMBER``.
_NUMBER_TOKEN = re.compile(rf"(?<![\w.,])[+-]?{NUMBER}")


def _number_tokens(text: str) -> list[str]:
    return _NUMBER_TOKEN.findall(text)


def _dot_style(text: str) -> str:
    """Kiểu dấu chấm của các số trong câu (``query.numbers.dot_style``)."""
    t = normalize_minus(text)
    return dot_style(_number_tokens(t), t)


def _read_number(raw: str, style: str) -> Decimal | None:
    """Số trong câu theo kiểu dấu chấm của câu; "1.250" khi kiểu dấu chấm mơ hồ thì không đọc (None)."""
    if style == "ambiguous" and is_ambiguous_dot(raw):
        return None
    return _decimal(normalize_dotted(raw, style))


# Gạch ngang cách số bằng khoảng trắng mà không đứng sau chữ số ("lớn nhất là - 0,1", gạch đầu dòng "- 0,2"): không
# rõ là dấu âm hay gạch đầu dòng. normalize_minus chỉ nối dấu âm sau `=`, `:`, `(`; các chỗ khác số đó không vào tập
# số nguyên văn, để model trích (thường bỏ dấu) thì hỏi lại thay vì tính trên số đã đổi dấu.
_UNCLEAR_SIGN = re.compile(r"(?:^|(?<=[^\d\s.,]))[^\S\r\n]*[-–—][^\S\r\n]+$", re.MULTILINE)


def _message_numbers(message: str, style: str | None = None) -> set[Decimal]:
    """Các số NGUYÊN VĂN trong câu hỏi, so theo giá trị ("0.3" khớp "0,30"), giữ dấu âm. Đọc như bộ đọc tất định:
    "1 400" là 1400, "1.400.000" là 1400000; "1.250" khi kiểu dấu chấm mơ hồ thì không có trong tập (model trích
    số đó thì hỏi lại)."""
    text = normalize_minus(message)
    style = style or _dot_style(text)
    numbers = set()
    for m in _NUMBER_TOKEN.finditer(text):
        d = _read_number(m.group(), style)
        if d is not None and not _UNCLEAR_SIGN.search(text, 0, m.start()):
            numbers.add(d)
    return numbers


def _same_quantity(
    value: Decimal, unit: str, message: str, style: str | None = None
) -> tuple[str, str] | None:
    """Model đã tự đổi đơn vị ("4.903325 kPa" -> 4903.325 Pa): tìm lại đúng một đại lượng trong câu hỏi có cùng
    giá trị sau quy đổi và trả về số + đơn vị NGUYÊN VĂN của nó (bộ tính tự quy đổi)."""
    target = UNITS.get(unit)
    if target is None:
        return None
    found = []
    text = normalize_minus(message)
    style = style or _dot_style(text)
    for raw, raw_unit in _QTY.findall(text):
        u = _norm_unit(raw_unit)
        d = _read_number(raw, style)
        if u is None or d is None or UNITS[u][0] != target[0]:
            continue
        if abs(d * Decimal(UNITS[u][1]) - value * Decimal(target[1])) <= abs(
            value * Decimal(target[1])
        ) * Decimal("1e-9"):
            found.append((format(d, "f"), u))
    return found[0] if len(set(found)) == 1 else None


def _verbatim(raw: object, numbers: set[Decimal]) -> str | None:
    """Số model trích ra nếu nó có trong câu hỏi. Model hay bỏ dấu âm ("chiều cao -0.5 m" -> 0.5): khi chỉ
    số âm có trong câu hỏi thì lấy số âm, để bộ tính báo ngoài miền thay vì tính trên số đã đổi dấu."""
    d = _decimal(raw)
    if d is None:
        return None
    if d in numbers:
        return format(d, "f")
    if -d in numbers:
        return format(-d, "f")
    return None


def _norm_unit(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    u = raw.strip()
    return _UNITS_BY_LOWER.get(u.lower()) if u else None


# Biến không thứ nguyên (% hoặc 1): câu hỏi không ghi đơn vị thì nhận chính đơn vị của biến. Biến có thứ nguyên
# (Pa, bar, °C...) không bao giờ được đoán đơn vị.
_UNITLESS_DEFAULT = frozenset({"1", "%", "pH"})


def _resolve_unit(given: object, var_unit: str) -> str | None:
    unit = _norm_unit(given)
    if unit:
        return unit
    # Đơn vị gõ tay của biến ("r/min") không có trong bảng UNITS: chỉ nhận khi đúng y hệt đơn vị đó.
    if str(given or "").strip() == var_unit:
        return var_unit
    if not str(given or "").strip() and var_unit in _UNITLESS_DEFAULT:
        return var_unit
    return None


_ASSIGN = re.compile(
    rf"([^;,.\n=:]*?)\s*[=:]\s*([+-]?{NUMBER})(?:[^\S\r\n]*({_UNIT_ALT}|%)(?![A-Za-zÀ-ỹ/]))?",
    re.IGNORECASE,
)
# Vế phải là một số đơn chỉ khi sau số (và đơn vị) là: hết câu, xuống dòng, ")", "?", "!", dấu chấm không theo sau
# bởi chữ số hay dấu chấm, "," hoặc ";" rồi một từ/hết dòng, "(" rồi một từ (lời chú thích), hoặc khoảng trắng rồi một
# từ không thuộc _RHS_BAD_WORDS. Mọi thứ khác (dải số "0,2 – 0,3" / "0,2 ~ 0,3" / "0,2 đến 0,3", phép tính "1/2",
# "0,2 · 10⁻¹", số mũ "2e-3", danh sách "0,2, 0,3", "0,2...", "0,2 %FS") làm biến đó mơ hồ: bỏ cả số model trích
# để hỏi lại. Chỉ xét trong cùng dòng: gạch đầu dòng "- δmin = ..." của dòng sau không phải toán tử.
_RHS_PAREN_UNIT = re.compile(rf"[^\S\r\n]*\([^\S\r\n]*({_UNIT_ALT}|%)[^\S\r\n]*\)", re.IGNORECASE)
_RHS_END = re.compile(
    r"[^\S\r\n]*(?:$|[\r\n)?!]|\.(?![.\d])|[,;](?=[^\S\r\n]*(?:[^\W\d_]|\(|[\r\n]|$))|\((?=[^\W\d_]))"
)
_RHS_WORD = re.compile(r"[^\S\r\n]+([^\W\d_]+)")
_RHS_BAD_WORDS = frozenset("den toi hoac tro x nhan chia cong tru e".split())
# Vế trái là phép so sánh ("δmax <= 0,2", "δmin ≥ 0,1", "δ ≈ 0,2") hoặc vế phải là cận/xấp xỉ ("δmax = khoảng
# 0,2", "δmax: < 0,2"): số đó không phải giá trị của biến, biến mơ hồ.
_COMPARE = re.compile(rf"([^;,.\n=:<>≤≥≈~≠!]*?)[^\S\r\n]*[<>≤≥≈~≠!]=?[^\S\r\n]*[+-]?{NUMBER}")
_QUALIFIED = re.compile(
    r"([^;,.\n=:]*?)\s*[=:][^\S\r\n]*(?:[<>≤≥≈~±]|(?:khoảng|xấp xỉ|chừng|cỡ|tối đa|tối thiểu|dưới|trên"
    r"|không quá|nhỏ hơn|lớn hơn|gần)\b)",
    re.IGNORECASE,
)


# Từ ngay sau số mà bảng UNITS không biết ("0,2 ppm", "5 kgf/cm2", "3 (mbar)"): có dạng đơn vị thì là đơn vị người
# dùng ghi, không phải lời văn. Chỉ coi là đơn vị khi trông như ký hiệu: không dấu tiếng Việt, ngắn, không phải hư từ
# không dấu ("0,2 va ...", "0,2 thi ...") và không phải vế trái của phép gán kế tiếp ("x = 0,2 y = 0,3").
_RHS_TOKEN = re.compile(r"[^\S\r\n]+([^\s;,()?!=:]+)")
_RHS_PAREN_TOKEN = re.compile(r"[^\S\r\n]*\([^\S\r\n]*([^\s;,()?!=:]+)[^\S\r\n]*\)")
_UNIT_LIKE = re.compile(r"(?=\D*[A-Za-zµμΩ°%])[A-Za-z0-9µμΩ°%²³·^/._-]{1,12}")
_UNIT_SYMBOL = re.compile(r"[\d/°µμΩ%²³·^.]")
_PROSE_WORDS = (
    _STOP
    | _RHS_BAD_WORDS
    | frozenset(
        "con sau truoc lan nhe nha nhi a ah ok thoi roi nen vay vi di nao ha ta em anh chi tren duoi hon kem "
        "cung vs and or then with is are if so".split()
    )
)


def _unit_like(token: str) -> bool:
    if not _UNIT_LIKE.fullmatch(token):
        return False
    return bool(_UNIT_SYMBOL.search(token)) or token.lower() not in _PROSE_WORDS


def _written_unit(text: str, pos: int) -> tuple[str, int] | None:
    """Từ dạng đơn vị (bảng UNITS không biết) ngay sau số ở ``pos``, trần hoặc trong ngoặc: (từ, vị trí sau nó)."""
    m = _RHS_PAREN_TOKEN.match(text, pos)
    if m:
        return (m.group(1), m.end()) if _unit_like(m.group(1)) else None
    m = _RHS_TOKEN.match(text, pos)
    if not m:
        return None
    token = m.group(1).rstrip(".")
    after = m.start(1) + len(token)
    if not token or re.match(r"[^\S\r\n]*[=:]", text[after:]) or not _unit_like(token):
        return None
    return token, after


def _single_end(text: str, pos: int) -> bool:
    if _RHS_END.match(text, pos):
        return True
    word = _RHS_WORD.match(text, pos)
    return bool(word) and _fold(word.group(1)) not in _RHS_BAD_WORDS


# Hết vế của một phép gán: ";", xuống dòng, hết câu (". ? !") hoặc dấu gán / so sánh của phép gán kế tiếp
# ("δmax = 0,2 và δmin = 0,1": số 0,1 thuộc δmin).
_CLAUSE_END = re.compile(r"[;\r\n=:<>≤≥≈?!]|\.(?!\d)")
# Lời chú thích trong ngoặc mở đầu bằng chữ ("(đo 3 lần, lấy trung bình)").
_NOTE = re.compile(r"\((?=[^\W\d_])[^()\r\n]*\)")


def _another_number(text: str, pos: int, others: set[str] = frozenset()) -> bool:
    """Còn một số khác trong cùng vế sau giá trị vừa đọc ("δmax = 0,2 hay 0,3", "0,2 với 0,3", "0,2 or 0,3",
    "0,2 rồi sau đó 0,3"): không biết số nào là giá trị, biến mơ hồ, bất kể từ nối là gì. Ngoại lệ duy nhất: chữ
    giữa hai số gọi tên một biến KHÁC của công thức (``others``: "δmax = 0,2 và sai số nhỏ nhất 0,1"), số sau thuộc
    biến đó. Trong lời chú thích trong ngoặc, số đếm theo sau bởi một từ không phải đơn vị ("đo 3 lần") không tính;
    mã văn bản cũng không."""
    end = _CLAUSE_END.search(text, pos)
    clause = _DOC_CODE.sub(" ", text[pos : end.start() if end else len(text)])

    def note(m: re.Match) -> str:
        body = m.group()
        for n in reversed(list(_NUMBER_TOKEN.finditer(body))):
            word = re.match(r"[^\S\r\n]+([^\W\d_]+)", body[n.end() :])
            if word and _norm_unit(word.group(1)) is None:
                body = body[: n.start()] + " " * len(n.group()) + body[n.end() :]
        return body

    nxt = _NUMBER_TOKEN.search(_NOTE.sub(note, clause))
    if not nxt:
        return False
    between = clause[: nxt.start()]
    return not ((_tokens(between, min_len=1) | _key_forms(between)) & others)


def _naming_forms(v: dict) -> set[str]:
    """Các dạng (đã bỏ dấu) gọi tên một biến: từ của nhãn, khoá, ký hiệu đầu nhãn."""
    forms = _tokens(v.get("label") or "", min_len=1) | {_fold(v["key"]).replace("_", "")}
    head = _label_head(v)
    return forms | {head} if head else forms


def _label_head(v: dict) -> str | None:
    """Ký hiệu ở đầu nhãn biến ("δmax - Sai số tương đối lớn nhất" → "deltamax"): dạng người dùng gõ cho biến có
    khoá khác ký hiệu ("dmax")."""
    head = re.split(r"\s+[-–—]\s+", v.get("label") or "", maxsplit=1)
    if len(head) < 2 or not 0 < len(head[0].strip()) <= 12:
        return None
    return _key(head[0]) or None


def _assigned(message: str, variables: list[dict]) -> dict[str, tuple[str, str]]:
    return _read_assigned(message, variables)[0]


def _read_assigned(
    message: str, variables: list[dict], style: str | None = None
) -> tuple[dict[str, tuple[str, str]], set[str]]:
    """ "Ký hiệu = số [đơn vị]" trong câu hỏi, đọc tất định: vế trái là đoạn từ dấu ; , . xuống dòng gần nhất
    tới dấu = hay :; khớp khoá biến bằng từ cuối hoặc hai từ cuối ghép lại ("δ max" → "deltamax").

    Trả (giá trị đọc được, khoá mơ hồ). ``style``: kiểu dấu chấm (``query.numbers.dot_style``), mặc định tính
    trên chính câu này."""
    return _scan_assigned(message, variables, style)[:2]


def _scan_assigned(
    message: str, variables: list[dict], style: str | None = None
) -> tuple[dict[str, tuple[str, str]], set[str], list[tuple[int, int]]]:
    """Như ``_read_assigned``, kèm vị trí (trên câu đã chuẩn hoá dấu trừ) các phép gán đã đọc được."""
    singles = [v for v in variables if v.get("kind") != "series"]
    by_form = {h: v for v in singles if (h := _label_head(v))}
    by_form |= {_fold(v["key"]).replace("_", ""): v for v in singles}
    out: dict[str, tuple[str, str]] = {}
    ambiguous: set[str] = set()
    spans: list[tuple[int, int]] = []
    text = normalize_minus(message)
    style = style or _dot_style(text)

    def variable(left: str) -> dict | None:
        words = re.findall(r"[a-z0-9]+", _fold(left))
        forms = [words[-1]] if words else []
        if len(words) >= 2:
            forms.append(words[-2] + words[-1])
        return next((by_form[f] for f in forms if f in by_form), None)

    for m in (*_COMPARE.finditer(text), *_QUALIFIED.finditer(text)):
        v = variable(m.group(1))
        if v is not None:
            ambiguous.add(v["key"])
    for m in _ASSIGN.finditer(text):
        v = variable(m.group(1))
        if v is None:
            continue
        raw, unit_raw, end = m.group(2), m.group(3), m.end()
        if unit_raw is None:
            paren = _RHS_PAREN_UNIT.match(text, end)
            if paren:
                unit_raw, end = paren.group(1), paren.end()
            else:
                written = _written_unit(text, end)
                if written:
                    # Đơn vị ghi tay đúng y hệt đơn vị của biến ("r/min") thì nhận; đơn vị lạ ("ppm") không được coi
                    # như không ghi đơn vị (mặc định %): mơ hồ, bỏ cả số model trích để hỏi lại.
                    if written[0] != v["unit"]:
                        ambiguous.add(v["key"])
                        continue
                    unit_raw, end = written
        others = set().union(*(_naming_forms(w) for w in variables if w is not v)) - _naming_forms(
            v
        )
        if (
            not _single_end(text, end)
            or _another_number(text, end, others)
            or (style == "ambiguous" and is_ambiguous_dot(raw))
        ):
            # Vế phải không phải một số đơn, hoặc "1.250" không rõ thập phân hay nghìn: mơ hồ, bỏ cả số model trích.
            ambiguous.add(v["key"])
            continue
        unit = _resolve_unit(unit_raw, v["unit"])
        if unit:
            got = (normalize_dotted(raw, style), unit)
            # Cùng ký hiệu gán hai lần với hai giá trị khác nhau: mơ hồ, bỏ để hỏi lại (cùng giá trị thì giữ).
            if v["key"] in out and (Decimal(out[v["key"]][0]), out[v["key"]][1]) != (
                Decimal(got[0]),
                got[1],
            ):
                ambiguous.add(v["key"])
            out[v["key"]] = got
            spans.append((m.start(2), end))
    return {k: x for k, x in out.items() if k not in ambiguous}, ambiguous, spans


_fmt = format_decimal


# "Tính <đại lượng> của/với/khi/trên ...": đại lượng người dùng muốn tính (đã bỏ dấu).
_ASKED = re.compile(
    r"\btinh(?:\s+toan)?\s+(?:giup\s+|cho\s+(?:toi|em|minh)\s+)?(.+?)"
    r"(?=\s+(?:cua|voi|khi|tren|theo|tai|cho|biet|neu|la|bang|lan|o|duoc|va|hoac)\b|[,.:;?!(]|$)"
)


# Không phải tên đại lượng: lời nhờ, "kết luận", số đếm ("trung bình ba lần đo").
_ASK_FILLER = frozenset(
    "giup ho dum toi em minh ra lai nhe ket luan mot hai ba bon nam sau bay tam chin muoi cac nhung".split()
)
# "Tính giá trị γ" hỏi chính γ: bỏ cả cụm (chữ "gia" đứng riêng còn trong "gia tốc").
_VALUE_OF = re.compile(r"\bgia tri\b")


# Mã văn bản ("QTKĐ 1.021:2014", "TCVN 6165:2009", "ISO/IEC 17025:2017") không phải số liệu.
_DOC_CODE = re.compile(
    r"(?:\b(?:QTK[ĐD]|QTHC|ĐLVN|DLVN|TCVN)(?:\s+ISO/IEC)?|\bISO/IEC)[\s_]*\d+(?:[.:/_-]\d+)*",
    re.IGNORECASE,
)


def _given_values(message: str) -> int:
    """Số lượng số liệu trong câu hỏi, không kể mã văn bản."""
    return len(_NUMBER.findall(_DOC_CODE.sub(" ", message)))


def _wants_calc(message: str, cfg) -> bool:
    """Yêu cầu tính: có động từ tính, hoặc hỏi giá trị ("là bao nhiêu") kèm số liệu cho sẵn."""
    if re.search(cfg.intent_pattern, message, re.IGNORECASE):
        return True
    return bool(
        re.search(cfg.value_question_pattern, message, re.IGNORECASE)
        and _given_values(message) >= cfg.min_given_values
    )


def is_method_question(message: str) -> bool:
    """Hỏi phương pháp / cách xác định mà không đưa số liệu nào: câu hỏi về tài liệu, không phải yêu cầu tính."""
    pattern = get_settings().calc.method_pattern
    return bool(re.search(pattern, message, re.IGNORECASE)) and not _given_values(message)


# Ký hiệu có gạch ngang trên đầu ("t̄c") trong tên công thức: người hỏi không gõ được, không bắt buộc phải có.
_OVERLINED = re.compile(r"\S*[\u0304\u0305]\S*")


def _named_in_full(title: str, words: set[str]) -> bool:
    plain = _OVERLINED.sub(" ", unicodedata.normalize("NFD", title))
    return _title_words(unicodedata.normalize("NFC", plain)) <= words


def _generic_applies(message: str, formulas: list[dict], cfg) -> list[dict]:
    """Công thức tên chung ("Trung bình ...", "Hệ số chặn hồi quy") trùng chữ với nhiều phép tính thường: chỉ dùng
    khi câu nêu mã văn bản (đã lọc theo văn bản đó) hoặc đủ mọi từ của tên công thức."""
    words = _tokens(message, min_len=1)
    specific = [
        f
        for f in formulas
        if not re.search(cfg.generic_title_pattern, f["proposal"].get("title", ""), re.IGNORECASE)
        or _named_in_full(f["proposal"]["title"], words)
    ]
    if len(specific) == len(formulas):
        return formulas
    try:
        return formulas if router.names_number(message) else specific
    except Exception as exc:  # noqa: BLE001 - không xác định được tài liệu thì xét mọi công thức như cũ
        logger.warning("Không xác định được tài liệu câu hỏi nêu: %s", exc)
        return formulas


def _of_named_documents(message: str, formulas: list[dict]) -> list[dict]:
    """Câu hỏi nêu mã văn bản (QTKĐ/QTHC 1.021) thì chỉ công thức của văn bản đó được dùng, kể cả khi văn bản đó
    chưa có công thức nào được duyệt: không mượn công thức cùng tên của văn bản khác (QTHC 1.021 cho QTKĐ 1.021).
    Chỉ tên thiết bị thì không giới hạn: tên chung ("áp kế píttông chuẩn", "AKKĐ") trỏ cả văn bản anh em
    (1.159 / 1.160), giới hạn theo tên làm mất công thức đúng (đo trên 241 công thức đã duyệt của chatbotaime)."""
    try:
        if not router.names_number(message):
            return formulas
        named = router.route_files(message)
    except Exception as exc:  # noqa: BLE001 - không xác định được tài liệu thì xét mọi công thức như cũ
        logger.warning("Không xác định được tài liệu câu hỏi nêu: %s", exc)
        return formulas
    if not named:
        return formulas
    return [f for f in formulas if f["source"].get("document_id") in named]


def _asked_quantity(message: str) -> set[str]:
    m = _ASKED.search(_fold(message))
    return _tokens(_VALUE_OF.sub(" ", m.group(1))) - _ASK_FILLER if m else set()


def _symbol_tokens(text: str) -> set[str]:
    """Từ (đã bỏ dấu) của các chữ viết bằng ký hiệu Hy Lạp trong câu: "ΔP" → "deltap"."""
    return {
        t
        for w in re.findall(r"\w+", text)
        if _GREEK_RE.search(w.lower())
        for t in re.findall(r"[a-z0-9]+", _fold(w))
    }


def _names_symbol(proposal: dict) -> bool:
    """Công thức tự gọi tên bằng ký hiệu Hy Lạp (trong tên, nhãn hoặc khoá biến "delta_max")."""
    texts = [proposal.get("title", "")] + [
        v.get("label", "") for v in proposal.get("variables") or []
    ]
    return any(_GREEK_RE.search(t.lower()) for t in texts) or any(
        _symbol(v.get("key", "")) != v.get("key", "") for v in proposal.get("variables") or []
    )


def _rank(message: str, formulas: list[dict], cfg) -> list[dict]:
    """Công thức đã duyệt mà câu hỏi nhắc tới các biến của nó (nhãn hoặc ký hiệu)."""
    msg = _tokens(message)
    msg_single = _tokens(message, min_len=1)
    msg_keys = _key_forms(message)
    asked = _asked_quantity(message)
    symbols = _symbol_tokens(message)
    scored = []
    for f in formulas:
        p = f["proposal"]
        variables = p.get("variables") or []
        # Câu hỏi nêu đại lượng cần tính ("độ lệch chuẩn"): công thức phải nói tới đúng đại lượng đó trong tên
        # hoặc nhãn biến. Chỉ trùng nhãn biến ("số đọc") thì công thức tính đại lượng khác (trung bình).
        names = [p.get("title", "")] + [
            v.get("label", "") + " " + v.get("key", "") for v in variables
        ]
        # _key_forms: khoá "delta_p" cho cả "deltap" (người dùng gõ "ΔP").
        named = set().union(*(_tokens(x) | _key_forms(x) for x in names))
        missing = asked - named
        # Ký hiệu Hy Lạp người dùng thêm ("Tính ΔP", "Tính độ tụt áp ΔP") mà công thức không gọi tên bằng ký hiệu nào:
        # không dùng để loại. Công thức có ký hiệu riêng (γ, δ...) thì ký hiệu được hỏi vẫn phải khớp.
        if missing and not _names_symbol(p):
            missing -= symbols
        if missing:
            continue
        per_var = []
        for v in variables:
            label = _tokens(v.get("label", ""))
            hit = len(label & msg) / len(label) if label else 0.0
            key = _fold(v.get("key", "")).replace("_", "")
            head = _label_head(v)
            if any(len(k) >= 2 and (k in msg or k in msg_keys) for k in (key, head) if k):
                hit = 1.0
            per_var.append(hit)
        # Bản nháp chưa có biến chỉ khớp được theo tên; công thức đã duyệt luôn có biến.
        coverage = sum(per_var) / len(per_var) if per_var else 0.0
        # tên công thức so cả chữ đơn ("UCL biểu đồ X" khác "UCL biểu đồ R")
        title = _title_words(p.get("title", ""))
        title_hit = len(title & msg_single) / len(title) if title else 0.0
        by_title = title_hit >= cfg.min_title_coverage
        if coverage >= cfg.min_variable_coverage or by_title:
            # Ngưỡng tên chỉ để được xét; thứ tự theo tổng mức khớp biến và tên (mã thiết bị như "PLT200" khớp
            # nhãn biến nên công thức đúng thiết bị đứng trước công thức chỉ trùng từ chung "giá trị trung bình").
            scored.append((coverage + title_hit, len(variables), f))
    scored.sort(key=lambda x: x[:2], reverse=True)
    return [f for *_, f in scored[: cfg.max_formulas]]


def _shown(key: str) -> str:
    sym = _symbol(key)
    return f" (ký hiệu {sym})" if sym != key else ""


# Biến là một đại lượng sai lệch: số đọc hay giá trị chuẩn trần không được gán vào.
_ERROR_LABEL = re.compile(r"(?:sai so|sai lech|do lech)\b")
_ERROR_WORD = re.compile(r"sai|lech|delta")
_READING_WORD = re.compile(r"so chi|so doc|chi thi|gia tri chuan")


def _not_an_error_value(v: dict, value: str, text: str, style: str | None) -> bool:
    """Biến "sai số ..." được gán một số mà chữ đứng trước (tính từ số liền trước) nói đó là số chỉ / giá trị chuẩn."""
    if not _ERROR_LABEL.match(_fold(v.get("label", ""))):
        return False
    text = normalize_minus(text)
    style = style or _dot_style(text)
    done, reading, target = 0, False, Decimal(value)
    for m in _NUMBER_TOKEN.finditer(text):
        read = _read_number(m.group(), style)
        if read is not None and abs(read) == abs(target):
            before = _fold(text[done : m.start()])
            if _ERROR_WORD.search(before):
                return False
            reading = reading or bool(_READING_WORD.search(before))
        done = m.end()
    return reading


def _extract(
    message: str, cands: list[dict], cfg, style: str | None = None, verbatim: str | None = None
) -> dict[str, dict[str, tuple[str, str]]]:
    """{id công thức: {biến: (số, đơn vị chuẩn)}} từ số liệu NGUYÊN VĂN trong câu hỏi.

    ``verbatim``: đoạn chữ để kiểm số model trích (mặc định chính câu hỏi); ``_unassigned_text`` bỏ các số người
    dùng đã gán cho ký hiệu khác."""
    verbatim = message if verbatim is None else verbatim
    lines = []
    for n, f in enumerate(cands, 1):
        p = f["proposal"]
        vs = "; ".join(
            f'{v["key"]}{_shown(v["key"])} = "{v.get("label", "")}" (đơn vị {v["unit"]}'
            + (", danh sách số" if v.get("kind") == "series" else "")
            + ")"
            for v in p["variables"]
        )
        lines.append(f'F{n} — {p["title"]}: {vs}')
    prompt = (
        f"Câu hỏi: {message}\n\nCông thức:\n" + "\n".join(lines) + "\n\n"
        'Trả về JSON dạng {"F1": {"<biến>": {"value": "<số>", "unit": "<đơn vị>"}}}. Mỗi biến: lấy số và đơn vị '
        "NGUYÊN VĂN trong câu hỏi cho đúng đại lượng đó, giữ cả dấu âm; KHÔNG đổi đơn vị (500 mm thì ghi 500 và mm); "
        'biến danh sách số thì "value" là mảng các số; không suy đoán, không tính; không có thì null.'
    )
    raw = generator.chat_once(
        [
            {
                "role": "system",
                "content": "Bạn chỉ trích số liệu có sẵn trong câu hỏi và trả về JSON hợp lệ.",
            },
            {"role": "user", "content": prompt},
        ],
        num_predict=cfg.num_predict,
        timeout_s=cfg.timeout_s,
        json_mode=True,
    )
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    msg_numbers = _message_numbers(verbatim, style)
    out: dict[str, dict[str, tuple[str, str]]] = {}
    for n, f in enumerate(cands, 1):
        got = data.get(f"F{n}") if isinstance(data, dict) else None
        if not isinstance(got, dict):
            continue
        variables = f["proposal"]["variables"]
        if (
            len(variables) == 1 and "value" in got
        ):  # model bỏ tầng tên biến khi công thức chỉ có một biến
            got = {variables[0]["key"]: got}
        # Model hay ghi ký hiệu thay cho khóa biến ("δmax" cho delta_max): so theo dạng đã bỏ dấu.
        got = {_key(k): e for k, e in got.items()}
        keep: dict[str, tuple[str, str]] = {}
        rejected = (
            False  # có số kèm đơn vị model ghi nhưng sai loại: giữ mục (rỗng) để biết đã bị loại
        )
        misread = False
        for v in f["proposal"]["variables"]:
            e = got.get(_key(v["key"]))
            if e is None and _label_head(v):
                e = got.get(_label_head(v))
            if isinstance(e, (str, list)):
                e = {"value": e}
            if not isinstance(e, dict):
                continue
            given = e.get("unit")
            unit = _resolve_unit(given, v["unit"])
            rejected = rejected or (unit is None and bool(str(given or "").strip()))
            raw = e.get("value")
            if v.get("kind") != "series" and isinstance(raw, list) and len(raw) == 1:
                raw = raw[0]  # model đôi khi bọc một số trong mảng: "h": {"value": [0.5]}
            if v.get("kind") == "series":
                items = (
                    raw if isinstance(raw, list) else re.split(r"[;\s]+", str(raw or "").strip())
                )
                values = [_verbatim(x, msg_numbers) for x in items if str(x).strip()]
                value = values if values and None not in values else None
                # Danh sách số thường viết trần ("200, 200.2, 200.1"): nhận đơn vị model ghi khi nó ghi cạnh một số
                # trong danh sách, hoặc đúng đơn vị của chính biến; đơn vị khác không ghi trong câu thì không.
                written = value is not None and (
                    str(given or "").strip() == v["unit"]
                    or any(_unit_written(x, given, verbatim, style) for x in value)
                )
            else:
                value = _verbatim(raw, msg_numbers)
                written = value is not None and _unit_written(value, given, verbatim, style)
                d = _decimal(raw)
                if value is None and unit and d is not None:
                    # Đại lượng tìm lại trong câu mang chính đơn vị ghi cạnh số đó.
                    value, unit = _same_quantity(d, unit, verbatim, style) or (None, unit)
                    written = value is not None
            if value is not None and unit and not written:
                # Đơn vị model ghi mà câu hỏi không ghi cạnh số đó ("Pcd = 40" → model "40 bar"): không nhận; chỉ
                # biến không thứ nguyên (% / 1) mới lấy đơn vị mặc định, biến có thứ nguyên thì thiếu → hỏi lại.
                unit = _resolve_unit(None, v["unit"])
            if value is not None and unit:
                misread = misread or (
                    v.get("kind") != "series" and _not_an_error_value(v, value, verbatim, style)
                )
                keep[v["key"]] = (value, unit)
        if (
            misread
        ):  # gán nhầm loại đại lượng thì các số còn lại của công thức này cũng không đáng tin
            keep, rejected = {}, True
        if keep or rejected:
            out[f["id"]] = keep
    return out


_UNIT_AFTER = re.compile(rf"[^\S\r\n]*({_UNIT_ALT}|%)(?![A-Za-zÀ-ỹ/])", re.IGNORECASE)


def _unit_written(value: str, given: object, text: str, style: str | None = None) -> bool:
    """Đơn vị model ghi (``given``) có được viết ngay cạnh số ``value`` trong câu ("40 bar", "40 (bar)",
    "300 r/min"). Model không ghi đơn vị thì không có gì phải kiểm."""
    raw_given = str(given or "").strip()
    if not raw_given:
        return True
    target = _norm_unit(raw_given) or raw_given
    d = _decimal(value)
    if d is None:
        return False
    t = normalize_minus(text)
    style = style or _dot_style(t)
    for m in _NUMBER_TOKEN.finditer(t):
        n = _read_number(m.group(), style)
        if n is None or abs(n) != abs(d):
            continue
        qty = _UNIT_AFTER.match(t, m.end())
        paren = _RHS_PAREN_UNIT.match(t, m.end())
        found = (qty and qty.group(1)) or (paren and paren.group(1))
        if found and (_norm_unit(found) or found) == target:
            return True
        hand = _written_unit(t, m.end())
        if hand and hand[0] == raw_given:
            return True
    return False


def _constraint(v: dict) -> str:
    lo, hi = v.get("min"), v.get("max")
    parts = []
    if lo is not None:
        parts.append(("> " if v.get("exclusive_min") else "≥ ") + str(lo))
    if hi is not None:
        parts.append(("< " if v.get("exclusive_max") else "≤ ") + str(hi))
    return f" (miền cho phép: {_with_unit(', '.join(parts), v['unit'])})" if parts else ""


def _explain(err: Invalid, f: dict, inputs: dict) -> str:
    msg = str(err)
    for v in f["proposal"]["variables"]:
        if msg.endswith(": " + v["key"]):
            return f"{msg.split(':')[0]} đối với «{v.get('label', v['key'])}»{_constraint(v)}"
    return msg


def _with_unit(text: str, unit: str) -> str:
    """Số kèm đơn vị; đại lượng không thứ nguyên (đơn vị "1") không ghi đơn vị: "−0,8 1" hiển thị thành
    "−0,81" khi công thức được render."""
    return text if unit in ("1", "") else f"{text} {unit}"


def _alt_units(value: Decimal, unit: str) -> str:
    cat = UNITS.get(unit, ("",))[0]
    if cat != "pressure":
        return ""
    base = value * Decimal(UNITS[unit][1])
    alts = [f"{_fmt(base / Decimal(UNITS[u][1]))} {u}" for u in ("bar", "MPa") if u != unit]
    return " (= " + " = ".join(alts) + ")"


def _substituted(expression: str, normalized: dict) -> str:
    """Biểu thức với số thay cho tên biến, viết kiểu Việt: "4200000 − 4000000", "mean(10,2; 10,3)"."""

    def number(raw: str) -> str:
        text = _fmt(Decimal(raw))
        return f"({text})" if text.startswith("-") else text

    def value(m: re.Match) -> str:
        v = normalized.get(m.group())
        if v is None:
            return m.group()
        return "; ".join(number(x) for x in v) if isinstance(v, list) else number(v)

    text = re.sub(r"(\d)\.(\d)", r"\1,\2", expression.replace(",", ";"))
    text = re.sub(r"(?<![\d,])[a-z][a-z0-9_]*", value, text)
    text = text.replace("**", "^").replace("*", " × ").replace("-", " − ").replace("+", " + ")
    return re.sub(r"\( − ", "(-", text).strip()


def _steps(done: list[dict]) -> str:
    """Công thức của tài liệu (nguyên văn), số liệu người dùng và phép thay số của từng kết quả."""
    blocks = []
    for d in done:
        f, res = d["formula"], d["result"]
        p, source = f["proposal"], f["source"]
        where = source["file"] + (f", mục {source['section']}" if source.get("section") else "")
        lines = [f"**Cách tính: {p['title']}** ({where})"]
        latex = p.get("latex") or source.get("latex")
        if latex:
            lines.append(f"Công thức trong tài liệu: ${latex}$")
        given = "; ".join(
            f"{k} = "
            + _with_unit(
                "; ".join(_fmt(Decimal(x)) for x in v) if isinstance(v, list) else _fmt(Decimal(v)),
                u,
            )
            for k, (v, u) in ((x["key"], d["inputs"][x["key"]]) for x in p["variables"])
        )
        lines.append(f"Số liệu: {given}")
        result = _with_unit(_fmt(Decimal(res["value"])), res["unit"])
        lines.append(
            f"Thay số: {_substituted(p['expression'], res.get('normalized') or {})} = {result}"
        )
        blocks.append("\n\n".join(lines))
    return "\n\n".join(blocks)


def _ask(f: dict, missing: list[dict]) -> CalcOutcome:
    items = "\n".join(
        f"- {v.get('label', v['key'])} ({v['key']})"
        + ("" if v["unit"] in ("1", "") else f", đơn vị {v['unit']}")
        for v in missing
    )
    return CalcOutcome(
        "ask",
        text=(
            f"{ASK_PREFIX} «{f['proposal']['title']}» "
            f"({f['source']['file']}). Còn thiếu:\n\n{items}\n\n"
            "Vui lòng cho biết các giá trị này (kèm đơn vị) rồi hỏi lại."
        ),
    )


def _recheck_chain(message: str, turns: list[tuple[str, str]], cfg) -> list[str] | None:
    """Câu "sai rồi / nhầm, h = 0,5 m / tính lại với ...": các dòng [câu tính gốc, ..., câu này].

    Lùi qua lịch sử: lượt cũng là câu sửa, hoặc là số liệu trả lời câu hỏi lại, thì gom vào; gặp câu tính
    (có ý định tính, không phải hỏi cách tính) thì đó là câu gốc. Không có câu gốc thì không phải tính lại.
    """
    intent = lambda s: re.search(cfg.intent_pattern, s, re.IGNORECASE)  # noqa: E731
    fix = lambda s: re.search(cfg.recheck_pattern, s, re.IGNORECASE)  # noqa: E731
    if not turns or not fix(message):
        return None
    lines = [message]
    for i in range(len(turns) - 1, -1, -1):
        user = turns[i][0]
        after_ask = i > 0 and turns[i - 1][1].startswith(ASK_PREFIX)
        if fix(user) or (after_ask and not intent(user)):
            lines.insert(0, user)
            continue
        if intent(user) and not re.search(cfg.explain_pattern, user, re.IGNORECASE):
            lines.insert(0, user)
            return lines
        return None
    return None


def _same_kind(unit: str, var_unit: str) -> bool:
    return UNITS.get(unit, ("?",))[0] == UNITS.get(var_unit, ("!",))[0]


def _unassigned_text(message: str, spans: list[tuple[int, int]]) -> str:
    """Câu hỏi (đã chuẩn hoá dấu trừ) với vế phải các phép gán đã đọc được thay bằng khoảng trắng: số người dùng gán
    cho một ký hiệu ("δmax=0,2") không được model lấy cho biến khác ("sai số nhỏ nhất" → 0,2)."""
    text = list(normalize_minus(message))
    for a, b in spans:
        text[a:b] = " " * (b - a)
    return "".join(text)


def _extract_lines(
    lines: list[str], cands: list[dict], cfg
) -> dict[str, dict[str, tuple[str, str]]]:
    """Trích từng dòng theo thứ tự; dòng sau ghi đè đại lượng dòng trước (câu sửa số liệu).

    Mỗi dòng đọc "ký hiệu = số" tất định như câu hỏi đơn (``_read_assigned``): số tất định thắng số model trích,
    khoá mơ hồ trong dòng đó ("δmax = 0,25 – 0,3") bị bỏ cả giá trị dòng trước để hỏi lại. Kiểu dấu chấm tính trên
    cả chuỗi. Giá trị ở dòng sửa mà khác loại đơn vị với biến ("phải là 4903325 Pa" cho biến chiều cao) bị bỏ: đó là
    kết quả người dùng tự nêu, không phải số liệu đầu vào."""
    units = {f["id"]: {v["key"]: v["unit"] for v in f["proposal"]["variables"]} for f in cands}
    style = _dot_style("\n".join(lines))
    out: dict[str, dict[str, tuple[str, str]]] = {}
    for n, line in enumerate(lines):
        if not _NUMBER.search(line):
            continue
        scan = {f["id"]: _scan_assigned(line, f["proposal"]["variables"], style) for f in cands}
        # Model chỉ cần khi còn biến chưa có số, hoặc (dòng sửa) còn số ngoài các phép gán đã đọc.
        consumed = {i for got in scan.values() for a, b in got[2] for i in range(a, b)}
        leftover = any(
            m.start() not in consumed for m in _NUMBER_TOKEN.finditer(normalize_minus(line))
        )
        todo = [
            f
            for f in cands
            if (n and leftover)
            or any(
                v["key"] not in scan[f["id"]][0]
                and (n == 0 or v["key"] not in out.get(f["id"], {}))
                for v in f["proposal"]["variables"]
            )
        ]
        spans = [span for got in scan.values() for span in got[2]]
        llm = _extract(line, todo, cfg, style, _unassigned_text(line, spans)) if todo else {}
        for f in cands:
            fid = f["id"]
            got, ambiguous, _ = scan[fid]
            for key, (value, unit) in {**llm.get(fid, {}), **got}.items():
                if key in ambiguous:
                    continue
                if n and not isinstance(value, list) and not _same_kind(unit, units[fid][key]):
                    continue
                out.setdefault(fid, {})[key] = (value, unit)
            for key in ambiguous & set(out.get(fid, {})):
                del out[fid][key]
            if fid in out and not out[fid]:
                del out[fid]
    return out


def try_calc(
    message: str,
    *,
    prior: tuple[str, str] | None = None,
    history: list[tuple[str, str]] | None = None,
    registry: Registry | None = None,
    forced: bool = False,
) -> CalcOutcome | None:
    """``history``: các lượt (câu hỏi, câu trả lời) trước, cũ trước mới sau (``prior``: chỉ lượt ngay trước).
    Lượt trước hỏi lại số liệu thì câu này là phần số liệu bổ sung: ghép với câu hỏi trước rồi tính.
    Câu báo tính sai / sửa số liệu thì tính lại theo câu tính gần nhất, số liệu mới ghi đè.
    ``forced``: người dùng đã bật chế độ Tính toán, không cần động từ "tính" và câu "thế nào" vẫn được tính."""
    cfg = get_settings().calc
    if not cfg.enabled:
        return None
    turns = (
        [tuple(t) for t in history] if history is not None else ([tuple(prior)] if prior else [])
    )
    chain = _recheck_chain(message, turns, cfg)
    if chain:
        message = "\n".join(chain)
    elif (
        turns
        and turns[-1][1].startswith(ASK_PREFIX)
        and not re.search(cfg.intent_pattern, message, re.IGNORECASE)
    ):
        message = f"{turns[-1][0]}\n{message}"
    if not forced and not _wants_calc(message, cfg):
        return None
    if not forced and (
        re.search(cfg.explain_pattern, message, re.IGNORECASE) or is_method_question(message)
    ):
        return None
    try:
        formulas = (registry or Registry()).approved()
    except Exception as exc:  # noqa: BLE001 - không đọc được kho công thức thì chat như cũ
        logger.warning("Không đọc được kho công thức: %s", exc)
        return None
    formulas = _of_named_documents(message, formulas) if formulas else []
    cands = _rank(message, _generic_applies(message, formulas, cfg), cfg) if formulas else []
    if not cands:
        return None
    if not _NUMBER.search(message):  # chỉ nêu tên công thức: hỏi đủ số liệu của công thức khớp nhất
        return _ask(cands[0], cands[0]["proposal"]["variables"])
    try:
        if chain:
            extracted = llm = _extract_lines(chain, cands, cfg)
        else:
            # "ký hiệu = số" đọc tất định, thắng số model trích; LLM chỉ lo công thức còn thiếu biến.
            scan = {f["id"]: _scan_assigned(message, f["proposal"]["variables"]) for f in cands}
            read = {fid: (got, ambiguous) for fid, (got, ambiguous, _) in scan.items()}
            assigned = {fid: got for fid, (got, _) in read.items()}
            spans = [span for got in scan.values() for span in got[2]]
            todo = [
                f
                for f in cands
                if any(v["key"] not in assigned[f["id"]] for v in f["proposal"]["variables"])
            ]
            llm = (
                _extract(message, todo, cfg, verbatim=_unassigned_text(message, spans))
                if todo
                else {}
            )
            # Biến bị gán hai giá trị khác nhau là mơ hồ: bỏ cả số model trích để hỏi lại.
            extracted = {
                f["id"]: {
                    k: x
                    for k, x in {**llm.get(f["id"], {}), **assigned[f["id"]]}.items()
                    if k not in read[f["id"]][1]
                }
                for f in cands
            }
    except Exception as exc:  # noqa: BLE001
        logger.warning("Không trích được số liệu để tính: %s", exc)
        return None

    reg = registry or Registry()
    done: list[dict] = []
    errors: list[str] = []
    partial: tuple[int, dict, list[dict]] | None = None
    for f in cands:
        p = f["proposal"]
        got = extracted.get(f["id"], {})
        missing = [v for v in p["variables"] if v["key"] not in got]
        if missing:
            if got and (partial is None or len(got) > partial[0]):
                partial = (len(got), f, missing)
            continue
        inputs = {k: {"value": val, "unit": unit} for k, (val, unit) in got.items()}
        try:
            res = reg.compute(
                f["id"], f["revision"], inputs, {c["key"]: True for c in p["conditions"]}
            )
        except Invalid as exc:
            errors.append(f"«{p['title']}»: {_explain(exc, f, inputs)}")
            continue
        except Exception as exc:  # noqa: BLE001 - công thức hết hiệu lực, v.v.
            logger.warning("Không tính được công thức %s: %s", f["id"], exc)
            continue
        done.append({"formula": f, "inputs": got, "result": res})

    if done:
        lines = [
            "KẾT QUẢ TÍNH (bộ tính Decimal, công thức đã được người duyệt phê duyệt; dùng đúng các số này, không tự tính lại):"
        ]
        for d in done:
            f, res = d["formula"], d["result"]
            val = Decimal(res["value"])
            ins = "; ".join(
                f"{k} = "
                + _with_unit(
                    "; ".join(_fmt(Decimal(x)) for x in v)
                    if isinstance(v, list)
                    else _fmt(Decimal(v)),
                    u,
                )
                for k, (v, u) in d["inputs"].items()
            )
            conds = "; ".join(c["label"] for c in f["proposal"]["conditions"] if c.get("label"))
            lines.append(
                f"• {f['proposal']['title']} — {f['source']['file']} ({f['source'].get('section', '')}): "
                f"{f['proposal']['expression']} với {ins} → kết quả = {_with_unit(_fmt(val), res['unit'])}"
                f"{_alt_units(val, res['unit'])}."
                + (f" Điều kiện áp dụng (người dùng tự đối chiếu): {conds}" if conds else "")
            )
        if errors:
            lines.append("Không tính được: " + " | ".join(errors))
        return CalcOutcome(
            "answer",
            block="\n".join(lines),
            summary="\n".join(lines[1:]),
            results=done,
            question=message,
            recheck=bool(chain),
            steps=_steps(done),
        )
    if errors:
        return CalcOutcome(
            "invalid",
            text="Không tính được vì số liệu không hợp lệ: "
            + " | ".join(errors)
            + ". Vui lòng kiểm tra lại số liệu.",
        )
    if partial is not None:
        _, f, missing = partial
        # Còn thiếu chính đại lượng sai số: câu có thể chỉ cho số chỉ và giá trị chuẩn, để phép tính cơ bản trả lời.
        error_missing = any(_ERROR_LABEL.match(_fold(v.get("label", ""))) for v in missing)
        return replace(_ask(f, missing), matched=not error_missing)
    # LLM không trả mục nào cho công thức (khác "mục rỗng": số bị loại vì sai đơn vị, vẫn để luồng hướng dẫn): hỏi lại.
    if cands[0]["id"] not in llm:
        return _ask(cands[0], cands[0]["proposal"]["variables"])
    # Mọi số của công thức khớp nhất đều bị bỏ vì mơ hồ ("δmax = 0,2 ppm" đơn vị lạ, dải số): hỏi lại, không để
    # luồng chat tự tính.
    if not chain and read[cands[0]["id"]][1]:
        return _ask(cands[0], cands[0]["proposal"]["variables"])
    return None


# Đuôi "được tính theo công thức (3)" của dòng dẫn: không phải tên đại lượng.
_LEAD_IN_TAIL = re.compile(
    r"\s*(?:(?:(?:được|đuợc)\s+)?(?:tính|xác định)\s+)?(?:theo|bằng)\s+(?:các\s+)?(?:công|biểu)\s+thức.*$",
    re.IGNORECASE,
)
# "Xác định giá trị trung bình ..." / "Tính độ lệch chuẩn ...": động từ dẫn, không phải tên đại lượng.
_LEAD_IN_VERB = re.compile(r"^(?:xác định|tính)\s+", re.IGNORECASE)
_LEAD_IN_SYMBOL = re.compile(r"^\S{1,8}\s+là\s+", re.IGNORECASE)
# Tên tự đặt lúc tạo nháp ("F012 — Đánh giá độ không đảm bảo đo"): chỉ là mã + tên mục.
_GENERIC_TITLE = re.compile(r"^F\d+\s*[—–-]")


def _named(draft: dict) -> dict:
    """Bản nháp tên chung được đặt tên theo tài liệu (dòng dẫn / định nghĩa vế trái) để khớp câu hỏi."""
    title = draft["proposal"].get("title", "")
    if title and not _GENERIC_TITLE.match(title):
        return draft
    src = draft.get("source", {})
    named = _lead_in_name(
        describe(src.get("latex") or "", src.get("context") or "", src.get("fid") or "")
    )
    if not named:
        return draft
    return {**draft, "proposal": {**draft["proposal"], "title": named}}


def _lead_in_name(text: str) -> str:
    """Tên đại lượng từ dòng dẫn của tài liệu: bỏ động từ dẫn, đuôi "theo công thức / biểu thức sau" và ký hiệu
    ("ρa là khối lượng riêng ..." mất ký hiệu công thức khi trích thành "a là ...")."""
    name = _LEAD_IN_VERB.sub("", _LEAD_IN_SYMBOL.sub("", _LEAD_IN_TAIL.sub("", text.strip())))
    return name[0].upper() + name[1:] if name else ""


def pending_matches(
    message: str, *, registry: Registry | None = None, forced: bool = False
) -> list[dict]:
    """Bản nháp CHƯA DUYỆT khớp một yêu cầu tính: chat chỉ cho quản trị mở để duyệt, không tính bằng chúng.
    ``forced``: chế độ Tính toán, như ``try_calc``."""
    cfg = get_settings().calc
    if not cfg.enabled or not (forced or _wants_calc(message, cfg)):
        return []
    if not forced and re.search(cfg.explain_pattern, message, re.IGNORECASE):
        return []
    try:
        drafts = (registry or Registry()).pending()
    except Exception as exc:  # noqa: BLE001 - không đọc được kho công thức thì trả lời như cũ
        logger.warning("Không đọc được kho công thức: %s", exc)
        return []
    # Trả bản đã đặt tên theo tài liệu: tên đó cũng là chữ hiển thị trên link cho quản trị.
    drafts = _of_named_documents(message, drafts) if drafts else []
    return _rank(message, [_named(d) for d in drafts], cfg) if drafts else []
