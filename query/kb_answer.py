"""Trả lời theo bảng tri thức đã duyệt, đứng trước RAG (docs/superpowers/specs/2026-12-11-kb-tra-bang-design.md).

Bảng (PostgreSQL ``kb_*``, query/kb_store.py) gồm dòng tri thức, ô bảng tra nhiều chiều và các cách hỏi.
Chỉ trả lời khi HIỂU HẾT câu hỏi (kế hoạch 2026-12-13, bước 3):

1. câu nêu quy trình (số hiệu đúng năm, hoặc cách gọi đã duyệt);
2. một cách hỏi đã duyệt nằm nguyên văn trong câu (độ tương đồng bge-m3 không bao giờ tự trả lời, chỉ ghi
   ứng viên vào nhật ký);
3. ngoài tên quy trình, điều kiện và cách hỏi chỉ còn từ đệm (``kb.filler_words``);
4. mọi con số đều được giải thích và mỗi chiều đúng một giá trị (dải phải nằm trọn một ô);
5. đúng loại câu hỏi: câu hỏi định nghĩa (``kb.definition_patterns``) chỉ dùng dòng định nghĩa.

Câu trả lời là câu mẫu đã duyệt điền giá trị, không qua mô hình sinh. Không đạt thì trả ``None`` (hoặc hỏi
lại khi bảng tra thiếu điều kiện) để các nhánh sau xử lý.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import re
import time
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from core.settings_loader import REPO_ROOT, get_settings
from embedding.embedder import embed_texts
from retrieval.normalize import fold

log = logging.getLogger(__name__)

APPROVED = "approved"
USABLE_DRAFT = ("draft", "review")
_DIM_NAMES = {"dn": "cỡ van DN", "pcd": "áp suất chỉnh đặt (bar)"}
_UNIT_BAR = {"bar": 1.0, "mpa": 10.0, "kpa": 0.01}
_NUM = r"((?:\d{1,3}(?: \d{3})+|\d+)(?:[.,]\d+)?)"  # "1 400" là một số
_SEP = r"\s*(?:-|–|—|÷|den|toi)\s*"
_DOC_CODE_RE = re.compile(
    r"\b(?:qtkd|qthc|dlvn|tcvn)\s*[\d.]+(?:\s*:\s*\d{4})?|\b\d\.\d{3}(?:\s*:\s*\d{4})?\b"
)
_OTHER_CODE_RE = re.compile(r"\b(\d\.\d{3})\b")
_YEAR_CODE_RE = re.compile(r"\b(\d\.\d{3})\s*:\s*(\d{4})\b")
# Văn bản loại khác được nêu: bảng quy trình kiểm định không trả lời thay.
_OTHER_STANDARD_RE = re.compile(r"\b(?:tcvn|dlvn|qthc|iso|oiml)\b")
_DN_RE = re.compile(
    r"(?:(?:co\s+)?van\s+)?(?:co\s+)?(?:\bdn|duong kinh danh nghia(?:\s+dn)?)\s*"
    r"(?:tu\s*)?(?:<=|≤|<|=|nho hon hoac bang|den|la|bang)?\s*(\d+)"
    r"(?:" + _SEP + r"(?:dn\s*)?(\d+))?(?![\d.,]*\d)"
)
_PRESSURE_RE = re.compile(
    r"(?:ap suat\s+)?(?:(chinh dat|lam viec|thu|dong|mo|xa)\s+)?(?:cua van\s+)?(?:(?:la|bang)\s+)?"
    r"(?:(lon hon|tren|nho hon|duoi|>|<)\s*)?(?:tu\s+)?(?:den\s+)?(?<![\d.,])"
    + _NUM
    + r"(?:"
    + _SEP
    + _NUM
    + r")?\s*(bar|mpa|kpa)\b"
)
_BORE_RE = re.compile(r"duong kinh trong\s*(nho hon|duoi|<)?\s*(?:la|bang)?\s*" + _NUM + r"\s*mm\b")
_INCOMPRESSIBLE_RE = re.compile(r"(?:moi chat (?:la )?)?chat long khong chiu nen")
_NON_ADJUSTABLE_RE = re.compile(r"khong dieu chinh duoc")
_REF_RE = re.compile(
    r"\(QTKĐ[^)]*\)|\b(?:mục|bảng|điều|phụ lục|công thức)\s*\(?[\dA-Z.]+\)?|\(\d+(?:\.\d+)+\)"
)
_PUNCT_RE = re.compile(r"[?!,.:;/\"“”«»()]")

Note = Callable[[str], None]


@dataclass(frozen=True)
class KbAnswer:
    text: str
    hits: list[dict]
    fact_ids: list[str]
    behavior: str  # answer | ask | out_of_range
    versions: tuple[int, ...] = ()
    approved: bool = False


@dataclass
class KnowledgeBase:
    facts: dict[str, dict] = field(default_factory=dict)
    lookup: dict[str, list[dict]] = field(default_factory=dict)
    aliases: list[dict] = field(default_factory=list)
    procedures: dict[str, str] = field(default_factory=dict)  # mã quy trình -> file_stem
    labels: dict[str, str] = field(default_factory=dict)  # mã quy trình -> "QTKĐ 1.061:2021"
    known: set[str] = field(
        default_factory=set
    )  # mọi mã dòng / nhóm của bảng, kể cả dòng chưa dùng được
    problems: list[str] = field(default_factory=list)


def _num(v: float) -> str:
    return f"{v:g}".replace(".", ",")


def _float(s: str) -> float:
    return float(s.replace(" ", "").replace(",", "."))


def _fold_same_length(text: str) -> str:
    """Như ``fold`` nhưng giữ nguyên độ dài (mỗi ký tự thành đúng một ký tự): xóa theo vị trí ở cả hai bản."""
    return "".join((fold(c) or " ")[:1] if not c.isspace() else " " for c in text)


def _prepare(text: str) -> tuple[str, str]:
    """(bản bỏ dấu, bản giữ dấu) cùng độ dài, chữ thường, khoảng trắng đơn."""
    accented = " ".join(unicodedata.normalize("NFC", text).lower().split())
    return _fold_same_length(accented), accented


def _mask(text: str, spans: list[tuple[int, int]]) -> str:
    chars = list(text)
    for start, end in spans:
        chars[start:end] = " " * (end - start)
    return "".join(chars)


def read_conditions(question: str) -> tuple[dict, list[tuple[int, int]]]:
    """Điều kiện trong câu hỏi và các đoạn ký tự (theo ``_prepare``) đã đọc.

    ``dn``, ``pcd``, ``bore``: một số hoặc dải ``(a, b)``; ``pcd_gt``/``pcd_lt``/``bore_lt``: nửa khoảng;
    ``incompressible``, ``non_adjustable``. ``unclear``: chiều có nhiều giá trị khác nhau, hoặc áp suất
    không phải áp suất chỉnh đặt (làm việc, thử...): phải hỏi lại, không lấy số đầu."""
    folded, _ = _prepare(question)
    t = _mask(folded, [m.span() for m in _DOC_CODE_RE.finditer(folded)])
    spans: list[tuple[int, int]] = []
    seen: dict[str, set] = {}
    unclear: set[str] = set()

    def add(dim: str, key: str, value) -> None:
        seen.setdefault(dim, set()).add((key, value))

    for m in _DN_RE.finditer(t):
        spans.append(m.span())
        a = float(m.group(1))
        add("dn", "dn", (a, float(m.group(2))) if m.group(2) else a)
    t = _mask(t, spans)
    for m in _BORE_RE.finditer(t):
        spans.append(m.span())
        add("bore", "bore_lt" if m.group(1) else "bore", _float(m.group(2)))
    t = _mask(t, spans)
    for m in _PRESSURE_RE.finditer(t):
        spans.append(m.span())
        kind, op, a, b, unit = m.groups()
        scale = _UNIT_BAR[unit]
        value = round(_float(a) * scale, 6)
        if kind not in (None, "chinh dat"):
            unclear.add("pcd")
            add("pcd", kind, value)
        elif b:
            add("pcd", "pcd", (value, round(_float(b) * scale, 6)))
        elif op in ("lon hon", "tren", ">"):
            add("pcd", "pcd_gt", value)
        elif op:
            add("pcd", "pcd_lt", value)
        else:
            add("pcd", "pcd", value)
    cond: dict = {}
    for dim, values in seen.items():
        if len(values) > 1:
            unclear.add(dim)
        elif dim not in unclear:
            key, value = next(iter(values))
            cond[key] = value
    for pattern, key in (
        (_INCOMPRESSIBLE_RE, "incompressible"),
        (_NON_ADJUSTABLE_RE, "non_adjustable"),
    ):
        for m in pattern.finditer(t):
            spans.append(m.span())
            cond[key] = True
    if unclear:
        cond["unclear"] = unclear
    return cond, spans


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", fold(text)).strip()


def _numbers(text: str) -> set[str]:
    return {n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", text)}


def check_fact(fact: dict, markdown: str, allowed_numbers: set[str] | None = None) -> list[str]:
    """Kiểm tra lúc nạp: nguyên văn có trong tài liệu; mọi số của câu trả lời mẫu có trong nguyên văn."""
    problems = []
    quote = fact["quote"]
    doc = _norm(markdown)
    if not quote.startswith("Xem "):
        for part in re.split(r"\.\.\.|…|\s\|\s|;\s", quote):
            seg = _norm(part).strip(" ;.,:")
            if seg and seg not in doc:
                problems.append(
                    f"{fact['fact_id']}: nguyên văn không có trong tài liệu: «{part.strip()}»"
                )
    allowed = (
        _numbers(quote) | _numbers(fact.get("source_ref", "")) | _numbers(fact.get("procedure", ""))
    )
    allowed |= allowed_numbers or set()
    template = re.sub(r"\{[^}]*\}", " ", _REF_RE.sub(" ", fact["answer_tpl"]))
    for n in sorted(_numbers(template) - allowed, key=template.find):
        problems.append(
            f"{fact['fact_id']}: số {n} trong câu trả lời mẫu không có trong nguyên văn"
        )
    return problems


def fact_problems(facts: list[dict], markdown: str) -> dict[str, list[str]]:
    """Lỗi kiểm tra của từng dòng một quy trình. Dòng tổng hợp gom số của mọi dòng; dòng trong nhóm được
    nhắc trường hợp của dòng cùng nhóm."""
    all_quote_numbers = set().union(set(), *(_numbers(f["quote"]) for f in facts))
    group_numbers: dict[str, set[str]] = {}
    for f in facts:
        if f.get("group"):
            group_numbers.setdefault(f["group"], set()).update(_numbers(f["quote"]))
    out = {}
    for f in facts:
        extra = all_quote_numbers if f.get("is_summary") else group_numbers.get(f.get("group"))
        out[f["fact_id"]] = check_fact(f, markdown, extra)
    return out


def check_lookup(rows: list[dict]) -> list[str]:
    """Bảng tra không chồng lấn, không hở khoảng: theo áp suất trong mỗi dải DN, và giữa các dải DN."""
    problems = []
    bands: dict[tuple[float, float], list[dict]] = {}
    for r in rows:
        bands.setdefault((r["dn_gt"], r["dn_le"]), []).append(r)
    for (lo, hi), cells in sorted(bands.items()):
        cells.sort(key=lambda r: r["pcd_gt"])
        for a, b in zip(cells, cells[1:], strict=False):
            if a["pcd_le"] != b["pcd_gt"]:
                problems.append(
                    f"bảng tra: DN ({lo:g}, {hi:g}] hở hoặc chồng áp suất ở {a['pcd_le']:g} / {b['pcd_gt']:g}"
                )
    keys = sorted(bands)
    for (_, hi), (lo, _) in zip(keys, keys[1:], strict=False):
        if hi != lo:
            problems.append(f"bảng tra: hở hoặc chồng cỡ van ở DN {hi:g} / {lo:g}")
    return problems


def doc_hash(markdown: str) -> str:
    return hashlib.sha256(markdown.encode("utf-8")).hexdigest()


def markdown_for(stem: str) -> str | None:
    path = get_settings().paths.markdown_dir / f"{stem}.md"
    return path.read_text(encoding="utf-8") if path.exists() else None


def _components(fact: dict) -> list[str]:
    """Các dòng mà dòng tổng hợp gom lại ("Xem 1061-03 đến 1061-06")."""
    m = re.search(r"(\d{4})-(\d{2}) đến \1-(\d{2})", fact.get("quote", ""))
    if not fact.get("is_summary") or not m:
        return []
    return [f"{m.group(1)}-{i:02d}" for i in range(int(m.group(2)), int(m.group(3)) + 1)]


def _source() -> str:
    return get_settings().kb.source


def _bundles_from_files() -> list[dict]:
    out = []
    for name in get_settings().kb.files:
        path = Path(name) if Path(name).is_absolute() else REPO_ROOT / name
        out.append(json.loads(path.read_text(encoding="utf-8")))
    return out


def _db_session():
    from db import SessionLocal

    return SessionLocal()


def _bundles_from_db() -> list[dict]:
    from query import kb_store

    session = _db_session()
    try:
        return kb_store.load_bundles(session)
    finally:
        session.close()


def load_kb() -> KnowledgeBase:
    """Bảng tri thức hiện hành; đọc lại kho sau mỗi ``kb.reload_seconds`` để dòng mới duyệt có hiệu lực."""
    ttl = max(get_settings().kb.reload_seconds, 1)
    return _load_kb(int(time.monotonic() // ttl))


@lru_cache(maxsize=1)
def _load_kb(_epoch: int) -> KnowledgeBase:
    """Nạp mọi quy trình từ PostgreSQL (``kb.source: db``) hoặc ``kb.files``; dòng không qua kiểm tra lúc nạp
    hoặc chưa duyệt thì không dùng. Kho lỗi: bảng rỗng, mọi câu đi RAG."""
    cfg = get_settings().kb
    usable = (APPROVED, *USABLE_DRAFT) if cfg.allow_draft else (APPROVED,)
    kb = KnowledgeBase()
    try:
        bundles = _bundles_from_db() if _source() == "db" else _bundles_from_files()
    except Exception as exc:  # noqa: BLE001 - kho không đọc được: không dùng bảng, không làm hỏng chat
        log.warning("Bảng tri thức: không đọc được kho (%s): %s", _source(), exc)
        return kb
    for data in bundles:
        procedure = next(a["target"] for a in data["aliases"] if a["kind"] == "procedure")
        markdown = markdown_for(data["file_stem"])
        if markdown is None:
            kb.problems.append(f"{procedure}: không tìm thấy tài liệu nguồn, bỏ cả bảng")
            continue
        kb.procedures[procedure] = data["file_stem"]
        kb.labels[procedure] = data.get("procedure", "")
        # Tài liệu nguồn đổi sau khi duyệt: mọi dòng về chờ duyệt (như kho công thức).
        changed = data.get("doc_hash") != doc_hash(markdown)
        if changed:
            kb.problems.append(
                f"{procedure}: tài liệu nguồn đã đổi sau khi duyệt, mọi dòng về chờ duyệt"
            )
        problems_by_fact = fact_problems(data["facts"], markdown)
        for fact in data["facts"]:
            fact = {**fact, "procedure_code": procedure, "components": _components(fact)}
            kb.known.add(fact["fact_id"])
            if fact.get("group"):
                kb.known.add(fact["group"])
            problems = problems_by_fact[fact["fact_id"]]
            kb.problems.extend(problems)
            if changed and fact["status"] == APPROVED:
                fact["status"] = "review"
            if not problems and fact["status"] in usable:
                kb.facts[fact["fact_id"]] = fact
        rows = data.get("lookup", [])
        table_problems = check_lookup(rows)
        kb.problems.extend(table_problems)
        if not table_problems:
            for r in rows:
                kb.lookup.setdefault(r["fact_id"], []).append(r)
        kb.aliases.extend(a for a in data["aliases"] if a.get("status", "draft") in usable)
    for p in kb.problems:
        log.warning("Bảng tri thức: %s", p)
    return kb


load_kb.cache_clear = _load_kb.cache_clear  # type: ignore[attr-defined]


def _phrase_re(phrase: str) -> str:
    return r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"


def _procedure_spans(kb: KnowledgeBase, folded: str) -> dict[str, list[tuple[int, int]]]:
    """Cách gọi quy trình có trong câu: {quy trình: các đoạn (kèm "của", "cho", "theo quy trình"...)}."""
    found: dict[str, list[tuple[int, int]]] = {}
    for a in sorted(
        (a for a in kb.aliases if a["kind"] == "procedure"), key=lambda a: -len(a["phrase"])
    ):
        pattern = (
            r"(?<!\w)(?:(?:cua|cho|doi voi|ve)\s+)?" + re.escape(_norm(a["phrase"])) + r"(?!\w)"
        )
        spans = [m.span() for m in re.finditer(pattern, folded)]
        if spans:
            found.setdefault(a["target"], []).extend(spans)
    return found


def _procedure(kb: KnowledgeBase, folded: str, note: Note) -> str | None:
    """Quy trình câu hỏi nhắc tới. Số hiệu quy trình khác, năm ban hành khác, hay văn bản loại khác trong
    câu thì không dùng bảng."""
    found = _procedure_spans(kb, folded)
    if len(found) != 1:
        note("không rõ quy trình")
        return None
    proc = next(iter(found))
    if proc not in kb.procedures:
        return None
    number = re.search(r"\d\.\d{3}", proc).group(0)
    years = {m.group(2) for m in _YEAR_CODE_RE.finditer(folded)}
    year = re.search(r":(\d{4})", kb.labels.get(proc, ""))
    if (
        set(_OTHER_CODE_RE.findall(folded)) - {number}
        or _OTHER_STANDARD_RE.search(folded)
        or (years and (not year or years != {year.group(1)}))
    ):
        note("câu nêu văn bản khác")
        return None
    return proc


def _strip(kb: KnowledgeBase, question: str) -> tuple[str, str]:
    """(bỏ dấu, giữ dấu), cùng độ dài: câu đã che điều kiện kèm số, tên quy trình, số hiệu và dấu câu."""
    folded, accented = _prepare(question)
    _, spans = read_conditions(question)
    masked = _mask(folded, spans)
    for found in _procedure_spans(kb, masked).values():
        spans.extend(found)
    spans.extend(m.span() for m in _DOC_CODE_RE.finditer(masked))
    spans.extend(m.span() for m in _PUNCT_RE.finditer(folded))
    return _mask(folded, spans), _mask(accented, spans)


def _phrase(kb: KnowledgeBase, phrase: str) -> str:
    """Cách hỏi ở cùng dạng với câu đã che (không tên quy trình, điều kiện, dấu câu)."""
    return " ".join(_strip(kb, phrase)[0].split())


def _matches(stripped: str, phrases: list[tuple[str, str]]) -> list[tuple[int, int, str]]:
    """(đầu, cuối, đích) của các cách hỏi nằm nguyên văn trong câu; cụm dài trước, không chồng nhau."""
    text = " ".join(stripped.split())
    # Vị trí trong bản gộp khoảng trắng → vị trí trong bản đã che.
    index = [i for i, c in enumerate(stripped) if c != " "]
    position, k = [], 0
    for c in text:
        position.append(index[k] if c != " " else -1)
        k += c != " "
    spans = [
        (m.start(), m.end(), target)
        for phrase, target in phrases
        if phrase
        for m in re.finditer(_phrase_re(phrase), text)
    ]
    taken: list[tuple[int, int, str]] = []
    for start, end, target in sorted(spans, key=lambda x: x[0] - x[1]):
        if all(end <= s or start >= e for s, e, _ in taken):
            taken.append((start, end, target))
    return [(position[s], position[e - 1] + 1, t) for s, e, t in sorted(taken)]


def _residual(accented: str) -> list[str]:
    """Từ còn lại sau khi bỏ từ đệm."""
    text = " ".join(accented.split())
    for filler in sorted(get_settings().kb.filler_words, key=len, reverse=True):
        text = re.sub(_phrase_re(unicodedata.normalize("NFC", filler)), " ", text)
    return text.split()


def _definition(accented: str) -> list[tuple[int, int]]:
    return [
        m.span()
        for pattern in get_settings().kb.definition_patterns
        for m in re.finditer(unicodedata.normalize("NFC", pattern), accented)
    ]


def _similarities(text: str, phrases: list[str]) -> list[float]:
    """Cosine bge-m3 giữa câu hỏi đã lược và từng cách hỏi."""
    vecs = _phrase_vectors(tuple(phrases))
    q = embed_texts([text], timeout=get_settings().embedding.query_timeout_s)[0]
    qn = math.sqrt(sum(x * x for x in q)) or 1.0
    return [sum(a * b for a, b in zip(q, v, strict=True)) / (qn * n) for v, n in vecs]


@lru_cache(maxsize=4)
def _phrase_vectors(phrases: tuple[str, ...]) -> list[tuple[list[float], float]]:
    vecs = embed_texts(list(phrases), timeout=get_settings().embedding.batch_timeout_s)
    return [(v, math.sqrt(sum(x * x for x in v)) or 1.0) for v in vecs]


def _nearest(kb: KnowledgeBase, accented: str) -> str:
    """Ứng viên gần nghĩa nhất, chỉ để ghi nhật ký cho người duyệt thêm cách hỏi. Không dùng để trả lời."""
    candidates = [a for a in kb.aliases if a["kind"] in ("fact", "group")]
    text = " ".join(accented.split())
    if not text or not candidates:
        return ""
    try:
        scores = _similarities(text, [a["phrase"] for a in candidates])
    except Exception as exc:  # noqa: BLE001 - dịch vụ nhúng lỗi: chỉ mất gợi ý trong nhật ký
        log.warning("Bảng tri thức: không tính được độ tương đồng: %s", exc)
        return ""
    score, alias = max(zip(scores, candidates, strict=True), key=lambda x: x[0])
    return f"; gần nhất {alias['target']} «{alias['phrase']}» {score:.2f}"


def _target(kb: KnowledgeBase, question: str, note: Note) -> str | None:
    """Mã dòng hoặc nhóm được hỏi, khi một cách hỏi đã duyệt khớp nguyên văn VÀ phần còn lại chỉ là từ đệm."""
    folded, accented = _strip(kb, question)
    definition = _definition(accented)
    folded, accented = _mask(folded, definition), _mask(accented, definition)
    aliases = [a for a in kb.aliases if a["kind"] in ("fact", "group") and a["target"] in kb.known]
    phrases = [(_phrase(kb, a["phrase"]), a["target"]) for a in aliases]
    if definition:
        # "khái niệm X", "X được định nghĩa thế nào": chỉ dòng định nghĩa, tên thuật ngữ là cách hỏi bỏ "là gì".
        rows = {i for i, f in kb.facts.items() if f.get("answer_type") == "definition"}
        phrases = [
            (re.sub(r"(?: la gi$)|(?:^dinh nghia )", "", p), t) for p, t in phrases if t in rows
        ]
    found = _matches(folded, phrases)
    targets = list(dict.fromkeys(t for _, _, t in found))
    if not targets:
        note("không có cách hỏi đã duyệt" + _nearest(kb, accented))
        return None
    left = _residual(_mask(accented, [(s, e) for s, e, _ in found]))
    if left:
        note(f"còn từ lạ: {' '.join(left)}" + _nearest(kb, accented))
        return None
    if len(targets) > 1:
        summary = [f["fact_id"] for f in kb.facts.values() if set(targets) <= set(f["components"])]
        if len(summary) != 1:
            note(f"nhiều thông số {targets}")
            return None
        targets = summary
    if not _usable(kb, targets[0]):
        note(f"{targets[0]} chưa dùng được")
        return None
    return targets[0]


def _usable(kb: KnowledgeBase, target: str) -> bool:
    return target in kb.facts or any(f.get("group") == target for f in kb.facts.values())


def _satisfies(select: dict, cond: dict) -> bool:
    for key, want in select.items():
        if key == "pcd_lt":
            ok = ("pcd" in cond and cond["pcd"] < want) or (
                "pcd_lt" in cond and cond["pcd_lt"] <= want
            )
        elif key == "bore_lt":
            ok = ("bore" in cond and cond["bore"] < want) or (
                "bore_lt" in cond and cond["bore_lt"] <= want
            )
        else:
            ok = cond.get(key) == want
        if not ok:
            return False
    return bool(select)


def _range_text(value) -> str:
    return f"{_num(value[0])}–{_num(value[1])}" if isinstance(value, tuple) else _num(value)


def _cond_text(cond: dict, question: str) -> str:
    parts = []
    if "dn" in cond:
        le = re.search(r"\bdn\s*(?:<=|≤|nho hon hoac bang)", fold(question))
        parts.append(f"DN ≤ {_num(cond['dn'])}" if le else f"DN {_range_text(cond['dn'])}")
    for key, fmt in (
        ("pcd", "Pcđ {} bar"),
        ("pcd_gt", "Pcđ > {} bar"),
        ("pcd_lt", "Pcđ < {} bar"),
        ("bore", "đường kính trong {} mm"),
        ("bore_lt", "đường kính trong < {} mm"),
    ):
        if key in cond:
            parts.append(fmt.format(_range_text(cond[key])))
    if cond.get("incompressible"):
        parts.append("chất lỏng không chịu nén")
    if cond.get("non_adjustable"):
        parts.append("không điều chỉnh được độ chênh áp")
    return ", ".join(parts)


def _hit(stem: str, fact: dict, cell: str = "") -> dict:
    section = fact["source_ref"] + (f", ô «{cell}»" if cell else "")
    payload = {
        "text": fact["quote"],
        "file_stem": stem,
        "section_path": section,
        "kind": "paragraph",
    }
    return {"payload": payload, "rerank_score": 1.0}


def _render(kb, procedure, facts, body, cond, question, cells=None, behavior="answer") -> KbAnswer:
    approved = all(f["status"] == APPROVED for f in facts)
    label = "Tra bảng đã duyệt" if approved else "Tra bảng (bản nháp, chưa duyệt)"
    param = facts[0]["param"] if len(facts) == 1 else facts[0]["param"].split(":")[0]
    understood = " · ".join(p for p in (procedure, param, _cond_text(cond, question)) if p)
    stem = kb.procedures[procedure]
    cells = cells or [""] * len(facts)
    sources = "\n".join(
        f"Nguồn [{i}]: {f['source_ref']}{f', ô «{c}»' if c else ''}: «{f['quote']}»"
        for i, (f, c) in enumerate(zip(facts, cells, strict=True), 1)
    )
    text = f"**{label}**\n\nHiểu câu hỏi: {understood}\n\n{body}\n\n{sources}"
    hits = [_hit(stem, f, c) for f, c in zip(facts, cells, strict=True)]
    ids = [f["fact_id"] for f in facts]
    versions = tuple(f.get("version", 1) for f in facts)
    return KbAnswer(text, hits, ids, behavior, versions, approved)


def _within(value, row_gt: float, row_le: float) -> bool:
    """Giá trị (hoặc cả dải) nằm trọn trong ô (row_gt, row_le]."""
    if isinstance(value, tuple):
        return row_gt <= value[0] < value[1] <= row_le
    return row_gt < value <= row_le


def _lookup_answer(kb, procedure, fact, cond, question) -> KbAnswer:
    rows = kb.lookup.get(fact["fact_id"], [])
    gt = "pcd" not in cond and "pcd_gt" in cond
    pressure = cond.get("pcd_gt") if gt else cond.get("pcd")
    dn = cond.get("dn")
    missing = [
        d
        for d in fact["required_dims"]
        if (d == "pcd" and pressure is None) or (d == "dn" and dn is None)
    ]

    def ask(dims: list[str]) -> KbAnswer:
        need = " và ".join(_DIM_NAMES[d] for d in dims) or "điều kiện tra"
        body = (
            f"Để tra {fact['source_ref']} cần biết {need} của van. "
            f"Bạn cho biết {need} để tra đúng ô; hệ thống không đoán một giá trị."
        )
        return _render(kb, procedure, [fact], body, cond, question, behavior="ask")

    if missing or not rows:
        return ask(missing)
    max_dn = max(r["dn_le"] for r in rows)
    max_p = max(r["pcd_le"] for r in rows)
    low_dn, high_dn = dn if isinstance(dn, tuple) else (dn, dn)
    low_p, high_p = pressure if isinstance(pressure, tuple) else (pressure, pressure)
    if high_dn > max_dn or high_p > max_p or (gt and pressure >= max_p) or low_dn <= 0:
        body = (
            f"Điều kiện nằm ngoài phạm vi {fact['source_ref']}: bảng chỉ có cỡ van đến DN {_num(max_dn)} "
            f"và áp suất chỉnh đặt đến {_num(max_p)} bar. Không lấy giá trị của ô gần nhất để trả lời thay."
        )
        return _render(kb, procedure, [fact], body, cond, question, behavior="out_of_range")
    cells = [r for r in rows if _within(dn, r["dn_gt"], r["dn_le"])]
    if not cells:
        return ask(["dn"])  # dải cỡ van vắt qua hai ô
    if gt:  # "lớn hơn X": chỉ đọc được khi cả khoảng trên X nằm trong một ô (ô áp suất cuối)
        cells = [r for r in cells if r["pcd_gt"] <= pressure and r["pcd_le"] == max_p]
    else:
        cells = [r for r in cells if _within(pressure, r["pcd_gt"], r["pcd_le"])]
    if not cells:
        return ask(["pcd"])
    row = cells[0]
    dn_text = _cond_text({"dn": dn}, question)
    p_text = f"lớn hơn {_num(pressure)}" if gt else _range_text(pressure)
    body = (
        fact["answer_tpl"]
        .replace("{DN}", dn_text)
        .replace("{Pcđ}", p_text)
        .replace("{phút}", _num(row["value"]))
    )
    return _render(kb, procedure, [fact], body, cond, question, cells=[row["source_cell"]])


def _keys(dims: set[str]) -> set[str]:
    """Mọi khóa điều kiện của một chiều (pcd → pcd, pcd_gt, pcd_lt)."""
    return {d + suffix for d in dims for suffix in ("", "_gt", "_lt")}


def try_kb_answer(question: str, note: Note = lambda reason: None) -> KbAnswer | None:
    """Câu trả lời tất định từ bảng tri thức, hoặc ``None`` để nhánh sau (công thức, RAG) xử lý.
    ``note`` nhận lý do bỏ qua (đi vào nhật ký định tuyến)."""
    cfg = get_settings().kb
    if not cfg.enabled or (cfg.source == "files" and not cfg.files):
        return None
    kb = load_kb()
    procedure = _procedure(kb, _prepare(question)[0], note)
    if procedure is None:
        return None
    target = _target(kb, question, note)
    if target is None:
        return None
    cond, _ = read_conditions(question)
    unclear = cond.pop("unclear", set())
    log.info("Bảng tri thức: %r -> %s %s %s", question, target, cond, unclear)
    given = set(cond)

    def reject(reason: str) -> None:
        note(f"{target}: {reason}")

    if target in kb.facts:
        fact = kb.facts[target]
        if fact.get("required_dims"):
            if (given | _keys(unclear)) - _keys(set(fact["required_dims"])):
                return reject("câu có điều kiện mà bảng tra không dùng")
            return _lookup_answer(kb, procedure, fact, cond, question)
        if given or unclear:
            # Kể cả phép tính trên số liệu của câu hỏi (calc_dims): biểu mẫu công thức đã duyệt.
            return reject("câu có điều kiện mà dòng này không dùng")
        return _render(kb, procedure, [fact], fact["answer_tpl"], cond, question)
    group = [f for f in kb.facts.values() if f.get("group") == target]
    used = {k.removesuffix("_lt") for f in group for k in f.get("select") or {}}
    if unclear or given - _keys(used) or any(isinstance(v, tuple) for v in cond.values()):
        return reject("câu có điều kiện mà nhóm này không dùng")
    chosen = [f for f in group if f.get("select") is not None and _satisfies(f["select"], cond)]
    if not chosen:
        chosen = [f for f in group if f.get("is_summary")]
    if not chosen:
        return reject("không dòng nào khớp điều kiện")
    body = "\n\n".join(f["answer_tpl"] for f in chosen)
    return _render(kb, procedure, chosen, body, cond, question)
