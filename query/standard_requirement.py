"""Chuẩn mẫu phải có đặc tính đo lường thế nào để kiểm một thiết bị có phạm vi đo và cấp chính xác cho trước.

"Theo ĐLVN 08:2011, kiểm định áp kế lò xo phạm vi đo (0 đến 10) bar, cấp chính xác 2 thì chuẩn mẫu phải có
đặc tính đo lường như thế nào?" được trả lời tất định, không qua LLM:

1. phạm vi đo của chuẩn phải lớn hơn hoặc bằng phạm vi đo của thiết bị cần kiểm;
2. sai số cho phép của chuẩn không lớn hơn tỷ số × sai số cho phép của thiết bị cần kiểm, với
   sai số cho phép của thiết bị = (Max - Min) × cấp chính xác / 100 (bộ tính Decimal ``formula_lab.engine``).

Tỷ số (1/4, 1/3...) là giới hạn nghiệp vụ nên chỉ lấy từ mục "Phương tiện kiểm định" (Bảng 2) của chính văn
bản câu hỏi nêu, trích nguyên văn kèm [n]. Kho chưa có văn bản, mục không ghi tỷ số, hoặc ghi nhiều tỷ số mà
câu hỏi không đủ để chọn: nói rõ và không đưa ra con số giới hạn của chuẩn.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

from formula_lab.engine import UNITS, expression, number
from knowledge.catalog_codes import parse_codes
from query.numbers import NUMBER, format_decimal, normalize
from retrieval import doc_profile, doc_sections, registry_match, router
from retrieval.normalize import fold

_STANDARD_RE = re.compile(r"\bchuan\b")
_REQUIREMENT_RE = re.compile(r"\b(?:dac tinh|dac trung|yeu cau|phai co|phai dat|can co|can dat)\b")
_TESTING_RE = re.compile(r"\b(?:kiem dinh|hieu chuan)\b")
_UNITS = {u.lower(): u for u in UNITS}
_UNIT_TOKEN = "|".join(re.escape(u) for u in sorted(_UNITS, key=len, reverse=True))
_RANGE_RE = re.compile(
    rf"\(?\s*(?:tu\s+)?({NUMBER})\s*(?:den|-|–|÷)\s*({NUMBER})\s*\)?\s*({_UNIT_TOKEN})(?![\w/])"
)
_CLASS_RE = re.compile(rf"\bcap chinh xac\s*(?:la\s+)?({NUMBER})")
_EQUIPMENT_TITLE = r"^phuong tien kiem dinh"
_ALLOWED_ERROR = "sai so cho phep"
_RATIO_RE = re.compile(r"(?<![\d/,.])(\d+)\s*/\s*(\d+)(?![\d/])")
_CLAUSE_SPLIT_RE = re.compile(r";|\s/\s|\|")
# Điều kiện theo độ chính xác của thiết bị cần kiểm trong cùng vế ("độ chính xác > 0,02 % thì ... ≤ 1/4").
_CONDITION_RE = re.compile(
    rf"(?:do|cap) chinh xac\s*(khong lon hon|khong nho hon|lon hon|nho hon|>=|<=|≥|≤|>|<)?\s*({NUMBER})\s*%"
)
_COMPARE = {
    None: lambda a, b: a == b,
    ">": lambda a, b: a > b,
    "lon hon": lambda a, b: a > b,
    "<": lambda a, b: a < b,
    "nho hon": lambda a, b: a < b,
    "≥": lambda a, b: a >= b,
    ">=": lambda a, b: a >= b,
    "khong nho hon": lambda a, b: a >= b,
    "≤": lambda a, b: a <= b,
    "<=": lambda a, b: a <= b,
    "khong lon hon": lambda a, b: a <= b,
}


@dataclass(frozen=True)
class RequirementAnswer:
    text: str
    hits: list[dict]


@dataclass(frozen=True)
class _Device:
    low: Decimal
    high: Decimal
    unit: str
    accuracy_class: Decimal

    @property
    def range_text(self) -> str:
        return f"({format_decimal(self.low)} đến {format_decimal(self.high)}) {self.unit}"

    @property
    def allowed_error(self) -> Decimal:
        return expression("(b-a)*c/100", {"a": self.low, "b": self.high, "c": self.accuracy_class})


@dataclass(frozen=True)
class _Clause:
    text: str  # nguyên văn
    numerator: int
    denominator: int
    conditional: bool

    @property
    def ratio(self) -> str:
        return f"{self.numerator}/{self.denominator}"


def _device(q: str) -> _Device | None:
    """Phạm vi đo và cấp chính xác của thiết bị cần kiểm trong câu hỏi đã bỏ dấu."""
    span = _RANGE_RE.search(q)
    accuracy = _CLASS_RE.search(q)
    if span is None or accuracy is None:
        return None
    low, high = (number(normalize(span.group(i))) for i in (1, 2))
    if high <= low:
        return None
    return _Device(low, high, _UNITS[span.group(3)], number(normalize(accuracy.group(1))))


def _label(stem: str) -> str:
    profile = doc_profile.profile_for(stem)
    return profile.label if profile is not None else stem


def _documents(question: str) -> tuple[dict[str, str], list[str]]:
    """({file_stem: tên gọi}, mã câu hỏi nêu mà kho chưa có văn bản). Câu nêu mã thì chỉ dùng văn bản của mã đó
    và gọi văn bản bằng mã ("ĐLVN 08:2011"): hồ sơ tài liệu chỉ đọc được mã QTKĐ/TCVN, còn lại là tên tệp."""
    codes = [code for code in parse_codes(question) if code.prefix]
    if not codes:
        return {stem: _label(stem) for stem in sorted(router.route_files(question))}, []
    documents: dict[str, str] = {}
    missing: list[str] = []
    for code in codes:
        catalog = registry_match.procedure_for(code)
        links = registry_match.docs_for_code(code, catalog.title if catalog else None)
        found = {link.stem for link in links} | router.route_files(code.key)
        if not found:
            missing.append(code.key)
        for stem in sorted(found):
            documents.setdefault(stem, code.key)
    return documents, missing


def _clauses(section_text: str) -> list[_Clause]:
    """Các vế trong mục phương tiện kiểm định ghi tỷ số so với sai số cho phép của thiết bị cần kiểm."""
    clauses: list[_Clause] = []
    for line in section_text.splitlines():
        if _ALLOWED_ERROR not in fold(line):
            continue
        for piece in _CLAUSE_SPLIT_RE.split(line):
            folded = fold(piece)
            ratio = _RATIO_RE.search(folded)
            if ratio is None or _ALLOWED_ERROR not in folded:
                continue
            numerator, denominator = int(ratio.group(1)), int(ratio.group(2))
            if not 0 < numerator < denominator:
                continue
            text = " ".join(piece.strip(" -").split())
            if any(c.text == text for c in clauses):
                continue  # nhiều dòng của Bảng 2 ghi cùng một yêu cầu: trích một lần
            clauses.append(
                _Clause(text, numerator, denominator, bool(_CONDITION_RE.search(folded)))
            )
    return clauses


def _applies(clause: _Clause, accuracy_class: Decimal) -> bool:
    match = _CONDITION_RE.search(fold(clause.text))
    if match is None:
        return True
    return _COMPARE[match.group(1)](accuracy_class, number(normalize(match.group(2))))


def _applicable(clauses: list[_Clause], accuracy_class: Decimal) -> list[_Clause]:
    """Vế có điều kiện khớp cấp chính xác được ưu tiên hơn vế không điều kiện."""
    kept = [c for c in clauses if _applies(c, accuracy_class)]
    conditional = [c for c in kept if c.conditional]
    return conditional or kept


def _hit(stem: str, section_path: str, text: str) -> dict:
    payload = {"text": text, "file_stem": stem, "section_path": section_path, "kind": "paragraph"}
    return {"payload": payload, "rerank_score": 1.0}


def _ratio_lines(stem: str, label: str, device: _Device, hits: list[dict]) -> list[str]:
    markdown = doc_sections.read_markdown(stem)
    if markdown is None:
        return [f"   - Không đọc được văn bản {label} để tra tỷ số."]
    section = doc_sections.find_section(markdown, _EQUIPMENT_TITLE)
    if section is None:
        return [f"   - {label} không có mục Phương tiện kiểm định để tra tỷ số."]
    clauses = _applicable(_clauses(section.text), device.accuracy_class)
    if not clauses:
        return [f"   - Mục {section.label} của {label} không ghi tỷ số so với sai số cho phép."]
    hits.extend(_hit(stem, section.label, c.text) for c in clauses)
    first = len(hits) - len(clauses) + 1
    quotes = [f"     > {c.text} [{first + i}]" for i, c in enumerate(clauses)]
    ratios = list(dict.fromkeys(c.ratio for c in clauses))
    if len(ratios) > 1:
        return [
            f"   - Mục {section.label} của {label} ghi nhiều tỷ số ({', '.join(ratios)}) tùy phương tiện:",
            *quotes,
            "   - Chọn tỷ số đúng với loại chuẩn sử dụng, rồi nhân với sai số cho phép ở trên.",
        ]
    clause = clauses[0]
    limit = expression(
        "e*n/d",
        {
            "e": device.allowed_error,
            "n": Decimal(clause.numerator),
            "d": Decimal(clause.denominator),
        },
    )
    error = format_decimal(device.allowed_error)
    return [
        f"   - Tỷ số theo mục {section.label} của {label}: **{clause.ratio}**",
        *quotes,
        f"   - Sai số cho phép của chuẩn mẫu ≤ {clause.ratio} × {error} {device.unit} = "
        f"**{format_decimal(limit)} {device.unit}**.",
    ]


def try_answer(question: str) -> RequirementAnswer | None:
    """Câu trả lời tất định, hoặc ``None`` khi câu hỏi không phải dạng này (chat đi tiếp như cũ)."""
    q = fold(question)
    if not (_STANDARD_RE.search(q) and _REQUIREMENT_RE.search(q) and _TESTING_RE.search(q)):
        return None
    device = _device(q)
    if device is None:
        return None
    documents, missing = _documents(question)
    error = format_decimal(device.allowed_error)
    lines = [
        "Chuẩn mẫu phải thỏa mãn cả hai điều kiện:",
        "",
        f"1. **Phạm vi đo** lớn hơn hoặc bằng phạm vi đo của thiết bị cần kiểm: phủ **{device.range_text}**.",
        "2. **Sai số cho phép** nhỏ hơn hoặc bằng tỷ số (quy định tại bảng phương tiện kiểm định của quy "
        "trình) nhân sai số cho phép của thiết bị cần kiểm.",
        "   - Sai số cho phép của thiết bị cần kiểm = (Max − Min) × cấp chính xác / 100 = "
        f"({format_decimal(device.high)} − {format_decimal(device.low)}) × "
        f"{format_decimal(device.accuracy_class)} / 100 = **{error} {device.unit}**.",
    ]
    hits: list[dict] = []
    for stem, label in documents.items():
        lines.extend(_ratio_lines(stem, label, device, hits))
    if missing:
        lines.append(
            f"   - Tỷ số quy định trong {', '.join(missing)}; kho chưa có văn bản "
            f"{', '.join(missing)} nên chưa xác định được tỷ số. Với tỷ số 1/N: sai số cho phép của chuẩn "
            f"mẫu ≤ {error} {device.unit} / N."
        )
    elif not documents:
        lines.append(
            "   - Câu hỏi chưa nêu quy trình áp dụng: nêu mã quy trình (QTKĐ, ĐLVN...) để tra tỷ số. "
            f"Với tỷ số 1/N: sai số cho phép của chuẩn mẫu ≤ {error} {device.unit} / N."
        )
    return RequirementAnswer("\n".join(lines), hits)
