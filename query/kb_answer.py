"""Trả lời theo bảng tri thức đã duyệt, đứng trước RAG (docs/superpowers/specs/2026-12-11-kb-tra-bang-design.md).

Bảng (PostgreSQL ``kb_*``, query/kb_store.py; nạp từ Sheet bằng scripts/kb_from_xlsx.py rồi scripts/kb_import.py) gồm dòng tri thức, ô bảng tra nhiều
chiều và các cách hỏi. Câu hỏi được đọc thành quy trình · thông số · điều kiện bằng quy tắc và từ điển:
khớp nguyên văn cách hỏi trước, rồi điều kiện đặc trưng của bảng tra, cuối cùng độ tương đồng bge-m3 (chỉ
nhận khi đủ điểm và cách xa ứng viên thứ hai). Câu trả lời là câu mẫu đã duyệt điền giá trị, không qua mô
hình sinh. Không chắc chắn, quy trình khác hay câu cần tính thì trả ``None`` để các nhánh sau xử lý.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import re
import time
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
_NUM = r"(\d+(?:[.,]\d+)?)"
_PRESSURE = _NUM + r"\s*(bar|mpa|kpa)\b"
_DOC_CODE_RE = re.compile(r"\b(?:qtkd|qthc|dlvn|tcvn)\s*[\d.:]+|\b\d\.\d{3}(?::\d{4})?\b")
_OTHER_CODE_RE = re.compile(r"\b(\d\.\d{3})\b")
# Cụm điều kiện kèm giá trị: bỏ khỏi câu trước khi so cách hỏi (giữ "áp suất chỉnh đặt" khi không có số).
_CONDITION_PHRASE_RE = re.compile(
    r"(?:(?:co\s+)?van\s+)?(?:co\s+)?dn\s*(?:tu\s*\d+\s*(?:den|-)|<=|≤|<|=|nho hon hoac bang|den)?\s*\d+"
    r"|(?:(?:ap suat\s+)?chinh dat|ap suat)?\s*(?:la|bang|lon hon|nho hon|tren|duoi|>|<)?\s*"
    + _PRESSURE
    + r"|duong kinh trong\s*(?:la|bang|nho hon|<)?\s*"
    + _NUM
    + r"\s*mm"
)
_REF_RE = re.compile(
    r"\(QTKĐ[^)]*\)|\b(?:mục|bảng|điều|phụ lục|công thức)\s*\(?[\dA-Z.]+\)?|\(\d+(?:\.\d+)+\)"
)


@dataclass(frozen=True)
class KbAnswer:
    text: str
    hits: list[dict]
    fact_ids: list[str]
    behavior: str  # answer | ask | out_of_range


@dataclass
class KnowledgeBase:
    facts: dict[str, dict] = field(default_factory=dict)
    lookup: dict[str, list[dict]] = field(default_factory=dict)
    aliases: list[dict] = field(default_factory=list)
    procedures: dict[str, str] = field(default_factory=dict)  # mã quy trình -> file_stem
    known: set[str] = field(
        default_factory=set
    )  # mọi mã dòng / nhóm của bảng, kể cả dòng chưa dùng được
    problems: list[str] = field(default_factory=list)


def _num(v: float) -> str:
    return f"{v:g}".replace(".", ",")


def _float(s: str) -> float:
    return float(s.replace(",", "."))


def read_conditions(question: str) -> dict:
    """Điều kiện trong câu hỏi: dn, pcd / pcd_gt / pcd_lt (bar), bore / bore_lt (mm), incompressible, non_adjustable."""
    t = _DOC_CODE_RE.sub(" ", fold(question))
    c: dict = {}
    if m := re.search(r"\bdn\s*tu\s*\d+\s*(?:den|-)\s*(\d+)", t):
        c["dn"] = float(m.group(1))  # "DN từ 50 đến 65": dải 50 < DN ≤ 65
    elif m := re.search(r"\bdn\s*(?:<=|≤|<|=|nho hon hoac bang|den)?\s*(\d+)", t):
        c["dn"] = float(m.group(1))
    if m := re.search(r"(?:lon hon|tren|>)\s*" + _PRESSURE, t):
        c["pcd_gt"] = _float(m.group(1)) * _UNIT_BAR[m.group(2)]
    elif m := re.search(r"(?:nho hon|duoi|<)\s*" + _PRESSURE, t):
        c["pcd_lt"] = _float(m.group(1)) * _UNIT_BAR[m.group(2)]
    elif m := re.search(_PRESSURE, t):
        c["pcd"] = round(_float(m.group(1)) * _UNIT_BAR[m.group(2)], 6)
    if m := re.search(r"duong kinh trong\s*(nho hon|<)?\s*(?:la|bang)?\s*" + _NUM + r"\s*mm", t):
        c["bore_lt" if m.group(1) else "bore"] = _float(m.group(2))
    if "chat long khong chiu nen" in t:
        c["incompressible"] = True
    if "khong dieu chinh duoc" in t:
        c["non_adjustable"] = True
    return c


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


def _markdown_for(stem: str) -> str | None:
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
        markdown = _markdown_for(data["file_stem"])
        if markdown is None:
            kb.problems.append(f"{procedure}: không tìm thấy tài liệu nguồn, bỏ cả bảng")
            continue
        kb.procedures[procedure] = data["file_stem"]
        # Tài liệu nguồn đổi sau khi duyệt: mọi dòng về chờ duyệt (như kho công thức).
        changed = data.get("doc_hash") != doc_hash(markdown)
        if changed:
            kb.problems.append(
                f"{procedure}: tài liệu nguồn đã đổi sau khi duyệt, mọi dòng về chờ duyệt"
            )
        all_quote_numbers = set().union(*(_numbers(f["quote"]) for f in data["facts"]))
        group_numbers: dict[str, set[str]] = {}
        for f in data["facts"]:
            if f.get("group"):
                group_numbers.setdefault(f["group"], set()).update(_numbers(f["quote"]))
        for fact in data["facts"]:
            fact = {**fact, "procedure_code": procedure, "components": _components(fact)}
            kb.known.add(fact["fact_id"])
            if fact.get("group"):
                kb.known.add(fact["group"])
            # Dòng tổng hợp gom số của mọi dòng; dòng trong nhóm được nhắc trường hợp của dòng cùng nhóm.
            extra = (
                all_quote_numbers
                if fact.get("is_summary")
                else group_numbers.get(fact.get("group"))
            )
            problems = check_fact(fact, markdown, extra)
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
        kb.aliases.extend(data["aliases"])
        kb.aliases.extend(
            {"phrase": a.phrase, "kind": "procedure", "target": a.target, "strip": a.strip}
            for a in cfg.extra_aliases
            if a.target == procedure
        )
    for p in kb.problems:
        log.warning("Bảng tri thức: %s", p)
    return kb


load_kb.cache_clear = _load_kb.cache_clear  # type: ignore[attr-defined]


def _has(text: str, phrase: str) -> bool:
    p = _norm(phrase)
    return bool(p) and re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", text) is not None


def _procedure(kb: KnowledgeBase, q: str) -> str | None:
    """Quy trình câu hỏi nhắc tới; số hiệu quy trình khác trong câu thì không dùng bảng này."""
    found = {a["target"] for a in kb.aliases if a["kind"] == "procedure" and _has(q, a["phrase"])}
    codes = {m for m in _OTHER_CODE_RE.findall(q)}
    known = {re.search(r"\d\.\d{3}", p).group(0) for p in kb.procedures}
    if codes - known or len(found) != 1:
        return None
    proc = found.pop()
    return proc if proc in kb.procedures else None


def _fold_same_length(text: str) -> str:
    """Như ``fold`` nhưng giữ nguyên độ dài (mỗi ký tự thành đúng một ký tự): xóa theo vị trí ở cả hai bản."""
    return "".join((fold(c) or " ")[:1] if not c.isspace() else " " for c in text)


def _strip_both(kb: KnowledgeBase, text: str) -> tuple[str, str]:
    """(bản bỏ dấu, bản giữ dấu) của câu đã bỏ tên quy trình, điều kiện kèm số, số hiệu và dấu câu."""
    orig = " ".join(text.lower().split())
    folded = _fold_same_length(orig)
    mask = [False] * len(orig)

    def drop(pattern: re.Pattern | str) -> None:
        for m in re.finditer(pattern, folded):
            mask[m.start() : m.end()] = [True] * (m.end() - m.start())

    drop(_CONDITION_PHRASE_RE)
    for a in sorted(
        (a for a in kb.aliases if a["kind"] == "procedure" and a.get("strip", True)),
        key=lambda a: -len(a["phrase"]),
    ):
        drop(r"(?<!\w)(?:(?:cua|cho|doi voi|ve)\s+)?" + re.escape(_norm(a["phrase"])) + r"(?!\w)")
    drop(_DOC_CODE_RE)
    drop(r"[?!,.:;]")

    def keep(s: str) -> str:
        return " ".join("".join(" " if m else c for c, m in zip(s, mask, strict=True)).split())

    return keep(folded), keep(orig)


def _strip(kb: KnowledgeBase, text: str) -> str:
    return _strip_both(kb, text)[0]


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


_DEFINITION_FORMS = (
    (re.compile(r"\s*(?:duoc )?dinh nghia (?:nhu )?the nao$"), " la gi"),
    (re.compile(r"\s*(?:co )?nghia la gi$"), " la gi"),
    (re.compile(r"^dinh nghia (.+)$"), r"\1 la gi"),
)


def _exact_targets(kb: KnowledgeBase, stripped: str) -> list[str]:
    """Các thông số có cách hỏi nằm nguyên văn trong câu (cụm dài trước, không chồng nhau)."""
    spans = []
    for a in kb.aliases:
        if a["kind"] not in ("fact", "group") or a["target"] not in kb.known:
            continue
        p = _strip(kb, a["phrase"])
        if p:
            for m in re.finditer(r"(?<!\w)" + re.escape(p) + r"(?!\w)", stripped):
                spans.append((m.start(), m.end(), a["target"]))
    taken: list[tuple[int, int]] = []
    targets: list[str] = []
    for start, end, target in sorted(spans, key=lambda x: x[0] - x[1]):
        if all(end <= s or start >= e for s, e in taken):
            taken.append((start, end))
            if target not in targets:
                targets.append(target)
    return targets


def _target(kb: KnowledgeBase, procedure: str, question: str, cond: dict) -> tuple[str | None, str]:
    """(mã dòng hoặc nhóm, cách khớp). Nguyên văn cách hỏi > điều kiện đặc trưng của bảng tra > ngữ nghĩa.

    Nhiều thông số khác nhau trong một câu, hoặc thông số mà dòng của nó chưa dùng được (chưa duyệt, không
    qua kiểm tra lúc nạp): ``None`` để RAG trả lời, không lấy dòng bên cạnh trả lời thay."""
    stripped, accented = _strip_both(kb, question)
    for pattern, repl in _DEFINITION_FORMS:
        stripped = pattern.sub(repl, stripped)
    exact = _exact_targets(kb, stripped)
    if len(exact) > 1:
        summary = [f["fact_id"] for f in kb.facts.values() if set(exact) <= set(f["components"])]
        if len(summary) != 1:
            return None, f"nhiều thông số {exact}"
        exact = summary
    if exact:
        return (
            (exact[0], "cách hỏi")
            if _usable(kb, exact[0])
            else (None, f"{exact[0]} chưa dùng được")
        )
    by_dims = [
        f["fact_id"]
        for f in kb.facts.values()
        if f.get("required_dims")
        and "dn" in cond
        and f["procedure_code"] == procedure
        and "dn" in f["required_dims"]
    ]
    if len(by_dims) == 1:
        return by_dims[0], "điều kiện"
    if not stripped:
        return None, "rỗng"
    candidates = [
        a for a in kb.aliases if a["kind"] in ("fact", "group") and a["target"] in kb.known
    ]
    cfg = get_settings().kb
    try:
        scores = _similarities(accented, [a["phrase"] for a in candidates])
    except Exception as exc:  # noqa: BLE001 - dịch vụ nhúng lỗi: để RAG trả lời
        log.warning("Bảng tri thức: không tính được độ tương đồng: %s", exc)
        return None, "lỗi nhúng"
    best: dict[str, float] = {}
    for a, s in zip(candidates, scores, strict=False):
        best[a["target"]] = max(best.get(a["target"], 0.0), s)
    ranked = sorted(best.items(), key=lambda x: -x[1])
    if not ranked:
        return None, "không có"
    second = ranked[1][1] if len(ranked) > 1 else 0.0
    top, score = ranked[0]
    how = f"ngữ nghĩa {score:.2f} (kế {second:.2f})"
    if score < cfg.min_score or score - second < cfg.min_margin:
        return None, how + " thấp"
    return (top, how) if _usable(kb, top) else (None, f"{top} chưa dùng được")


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


def _cond_text(cond: dict, question: str) -> str:
    parts = []
    if "dn" in cond:
        le = re.search(r"\bdn\s*(?:<=|≤|nho hon hoac bang)", fold(question))
        parts.append(f"DN ≤ {_num(cond['dn'])}" if le else f"DN {_num(cond['dn'])}")
    for key, fmt in (
        ("pcd", "Pcđ {} bar"),
        ("pcd_gt", "Pcđ > {} bar"),
        ("pcd_lt", "Pcđ < {} bar"),
        ("bore", "đường kính trong {} mm"),
        ("bore_lt", "đường kính trong < {} mm"),
    ):
        if key in cond:
            parts.append(fmt.format(_num(cond[key])))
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
    return KbAnswer(text, hits, [f["fact_id"] for f in facts], behavior)


def _lookup_answer(kb, procedure, fact, cond, question) -> KbAnswer:
    rows = kb.lookup.get(fact["fact_id"], [])
    pressure = cond.get("pcd", cond.get("pcd_gt"))
    missing = [
        d
        for d in fact["required_dims"]
        if (d == "pcd" and pressure is None) or (d == "dn" and "dn" not in cond)
    ]
    if missing or not rows:
        need = " và ".join(_DIM_NAMES[d] for d in missing) or "điều kiện tra"
        body = (
            f"Để tra {fact['source_ref']} cần biết {need} của van. "
            f"Bạn cho biết {need} để tra đúng ô; hệ thống không đoán một giá trị."
        )
        return _render(kb, procedure, [fact], body, cond, question, behavior="ask")
    max_dn = max(r["dn_le"] for r in rows)
    max_p = max(r["pcd_le"] for r in rows)
    if cond["dn"] > max_dn or pressure >= max_p or cond["dn"] <= 0:
        body = (
            f"Điều kiện nằm ngoài phạm vi {fact['source_ref']}: bảng chỉ có cỡ van đến DN {_num(max_dn)} "
            f"và áp suất chỉnh đặt đến {_num(max_p)} bar. Không lấy giá trị của ô gần nhất để trả lời thay."
        )
        return _render(kb, procedure, [fact], body, cond, question, behavior="out_of_range")
    gt = "pcd_gt" in cond and "pcd" not in cond
    row = next(
        r
        for r in rows
        if r["dn_gt"] < cond["dn"] <= r["dn_le"]
        and (
            (r["pcd_gt"] <= pressure < r["pcd_le"])
            if gt
            else (r["pcd_gt"] < pressure <= r["pcd_le"])
        )
    )
    dn_text = _cond_text({"dn": cond["dn"]}, question)
    p_text = f"lớn hơn {_num(pressure)}" if gt else _num(pressure)
    body = (
        fact["answer_tpl"]
        .replace("{DN}", dn_text)
        .replace("{Pcđ}", p_text)
        .replace("{phút}", _num(row["value"]))
    )
    return _render(kb, procedure, [fact], body, cond, question, cells=[row["source_cell"]])


def try_kb_answer(question: str) -> KbAnswer | None:
    """Câu trả lời tất định từ bảng tri thức, hoặc ``None`` để nhánh sau (công thức, RAG) xử lý."""
    cfg = get_settings().kb
    if not cfg.enabled or (cfg.source == "files" and not cfg.files):
        return None
    kb = load_kb()
    q = _norm(question)
    procedure = _procedure(kb, q)
    if procedure is None:
        return None
    cond = read_conditions(question)
    target, how = _target(kb, procedure, question, cond)
    log.info("Bảng tri thức: %r -> %s (%s) %s", question, target, how, cond)
    if target is None:
        return None
    if target in kb.facts:
        fact = kb.facts[target]
        if any(d in cond for d in fact.get("calc_dims", [])):
            return None  # phép tính trên số liệu của câu hỏi: biểu mẫu công thức đã duyệt
        if fact.get("required_dims"):
            return _lookup_answer(kb, procedure, fact, cond, question)
        return _render(kb, procedure, [fact], fact["answer_tpl"], cond, question)
    group = [f for f in kb.facts.values() if f.get("group") == target]
    chosen = [f for f in group if f.get("select") is not None and _satisfies(f["select"], cond)]
    if not chosen:
        chosen = [f for f in group if f.get("is_summary")]
    if not chosen:
        return None
    body = "\n\n".join(f["answer_tpl"] for f in chosen)
    return _render(kb, procedure, chosen, body, cond, question)
