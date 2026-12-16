"""Một lượt phiếu tính và hỏi lại phía máy chủ (spec mục 3 và 7). Hàm thuần, không đọc DB, không biết API.

Máy chủ không giữ trạng thái: phiếu chờ do giao diện gửi lại trong ``ChatMessage.phieu`` và được dựng lại
từ chính các lượt của người dùng; số nào không nằm đúng trong lượt nó khai thì bỏ cả phiếu.
"""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from core.settings_loader import get_settings
from query import chat_calc
from query.chat_calc import _DOC_CODE, _NUMBER_TOKEN
from query.phieu import answer, check, extract
from query.phieu import verdict as verdict_text
from query.phieu.catalog import OPS, Op

MAX_ROUNDS = 2
_VERDICT_WORDS = re.compile(r"\bđạt\s+không\b", re.I)
_MAX_ITEMS = 20
Extractor = Callable[..., "dict | None"]
Retrieve = Callable[[str], list]


@dataclass(frozen=True)
class Outcome:
    kind: str  # answer | ask | refuse | passthrough
    text: str = ""
    reason: str = ""
    flags: dict = field(default_factory=dict)
    phieu_cho: dict | None = None  # phiếu chờ gửi lại cho giao diện (chỉ khi còn hỏi tiếp được)
    hits: list = field(default_factory=list)  # nguồn trích giới hạn của câu có kết luận


def _numbers(text: str) -> list[str]:
    return _NUMBER_TOKEN.findall(_DOC_CODE.sub(lambda m: " " * len(m.group()), text))


def gate_open(question: str, *, calc_mode: bool = False) -> bool:
    """Chỉ gọi model khi câu có số liệu, động từ tính, "đạt không" hoặc đang ở chế độ Tính toán."""
    if calc_mode:
        return True
    if chat_calc.is_method_question(question):
        return False
    cfg = get_settings().calc
    return bool(
        _numbers(question)
        or re.search(cfg.intent_pattern, question, re.I)
        or _VERDICT_WORDS.search(question)
    )


def _flags(verdict: check.Verdict, *, model_ms: int, rounds: int) -> dict:
    op = verdict.op
    formula = op is not None and op.formula is not None
    return {
        "ly_do": verdict.reason,
        "phep": op.id if op else "",
        "thieu": [v.key for v in verdict.missing],
        "formula_id": op.formula["id"] if formula else "",
        "document": op.formula["source"]["document_id"] if formula else "",
        "unreviewed": bool(formula and op.unreviewed),
        "model_ms": model_ms,
        "vong": rounds,
    }


def _outcome(
    verdict: check.Verdict,
    *,
    model_ms: int,
    rounds: int,
    pending: dict | None,
    retrieve: Retrieve | None = None,
) -> Outcome:
    flags = _flags(verdict, model_ms=model_ms, rounds=rounds)
    if verdict.status == "passthrough":
        return Outcome("passthrough", reason=verdict.reason, flags=flags)
    if verdict.status == "compute" and verdict.op.kind == "verdict":
        text, hits = verdict_text.render(verdict, retrieve or (lambda _q: []))
        return Outcome("answer", text, "", flags, hits=hits)
    text = answer.render(verdict)
    if verdict.status == "ask":
        return Outcome("ask", text, verdict.reason, flags, pending)
    kind = "answer" if verdict.status == "compute" else "refuse"
    return Outcome(kind, text, verdict.reason, flags)


def first(
    question: str,
    *,
    turn: int,
    calc_mode: bool = False,
    extractor: Extractor | None = None,
    retrieve: Retrieve | None = None,
    formula_ops: tuple[Op, ...] = (),
) -> Outcome:
    """Lượt đầu của một phép tính. ``turn``: số thứ tự của câu này trong các lượt người dùng.

    ``formula_ops``: công thức của tài liệu khớp câu (``formulas.select``), thêm vào danh mục phép cơ bản."""
    if not gate_open(question, calc_mode=calc_mode):
        return Outcome("passthrough", reason="cong_dong")
    started = time.monotonic()
    ops = OPS + formula_ops
    slip = (extractor or extract.extract)(question, ops)
    model_ms = int((time.monotonic() - started) * 1000)
    verdict = check.check(question, slip, ops)
    pending = None
    if verdict.status == "ask" and verdict.reason == "thieu_bien" and verdict.op:
        pending = {
            "phep": verdict.op.id,
            "vong": 1,
            "luot": turn,
            "da_co": [{"ten": v.key, "so": v.raw, "luot": turn} for v in verdict.values],
            "thieu": [v.key for v in verdict.missing],
        }
        if verdict.op.formula is not None:
            pending["revision"] = verdict.op.formula["revision"]
    return _outcome(verdict, model_ms=model_ms, rounds=1, pending=pending, retrieve=retrieve)


# ── Hỏi lại ──────────────────────────────────────────────────────────────────


def _valid(
    pending: object, user_texts: list[str], ops: tuple[Op, ...] = OPS
) -> tuple[Op, list[dict]] | None:
    """Phiếu chờ đã khai đúng: phép trong danh mục, mỗi số nằm trong đúng lượt nó khai."""
    if not isinstance(pending, dict):
        return None
    op = next((o for o in ops if o.id == pending.get("phep")), None)
    if (
        op is not None
        and op.formula is not None
        and pending.get("revision") != op.formula["revision"]
    ):
        return None  # công thức đã đổi hoặc không còn đủ điều kiện từ lúc hỏi
    rounds, items, missing = pending.get("vong"), pending.get("da_co"), pending.get("thieu")
    if op is None or rounds not in range(1, MAX_ROUNDS + 1):
        return None
    if not isinstance(items, list) or not isinstance(missing, list) or len(items) > _MAX_ITEMS:
        return None
    keys = {v.key for v in op.variables}
    if not all(isinstance(k, str) and k in keys for k in missing):
        return None
    for item in items:
        if not isinstance(item, dict) or item.get("ten") not in keys:
            return None
        turn, written = item.get("luot"), item.get("so")
        if not isinstance(turn, int) or isinstance(turn, bool) or not 0 <= turn < len(user_texts):
            return None
        if not isinstance(written, str) or written not in _numbers(user_texts[turn]):
            return None
    return op, items


def _blank(text: str, written: str) -> str:
    """Xoá số cũ của biến bị sửa khỏi lượt nó nằm, để bộ kiểm không coi là số thừa."""
    for m in _NUMBER_TOKEN.finditer(_DOC_CODE.sub(lambda m: " " * len(m.group()), text)):
        if m.group() == written:
            return text[: m.start()] + " " * len(written) + text[m.end() :]
    return text


def follow(
    message: str,
    *,
    pending: object,
    user_texts: list[str],
    extractor: Extractor | None = None,
    retrieve: Retrieve | None = None,
    formula_ops: tuple[Op, ...] = (),
) -> Outcome | None:
    """Trả lời của người dùng cho câu hỏi lại. ``None``: bỏ phiếu chờ, câu đi đường bình thường.

    ``formula_ops``: mọi công thức còn dùng được (không lọc theo câu: phiếu chờ đã chỉ rõ công thức)."""
    ops = OPS + formula_ops
    parsed = _valid(pending, user_texts, ops)
    reply = _numbers(message)
    if parsed is None or not reply:  # phiếu giả, hoặc đổi chủ đề (không có số nào để điền)
        return None
    op, items = parsed
    rounds = pending["vong"]
    turn = len(user_texts)
    missing = list(pending["thieu"])
    texts = {i["luot"]: user_texts[i["luot"]] for i in items}
    slip_items = [{"ten": i["ten"], "so": i["so"], "don_vi": "", "trich": ""} for i in items]
    model_ms = 0
    correcting = re.search(get_settings().calc.recheck_pattern, message, re.I)
    if len(missing) == 1 and len(reply) == 1 and not correcting:
        slip_items.append({"ten": missing[0], "so": reply[0], "don_vi": "", "trich": ""})
        slip = {"loai": "tinh", "phep": op.id, "bien": slip_items}
    else:
        known = [f"{i['ten']}={i['so']}" for i in items]
        started = time.monotonic()
        model = (extractor or extract.extract)(
            message,
            OPS if op.formula is None else (op,),
            pending={"phep": op.id, "da_co": known, "thieu": missing},
        )
        model_ms = int((time.monotonic() - started) * 1000)
        if not isinstance(model, dict) or model.get("phep") != op.id:
            return None
        if model.get("loai") != "tinh" or not isinstance(model.get("bien"), list):
            return None
        fresh = [
            b
            for b in model["bien"]
            if isinstance(b, dict) and str(b.get("so", "")).strip() in reply
        ]
        replaced = {b["ten"] for b in fresh if "ten" in b}
        for item in items:
            if item["ten"] in replaced:
                texts[item["luot"]] = _blank(texts[item["luot"]], item["so"])
        slip_items = [s for s in slip_items if s["ten"] not in replaced] + fresh
        slip = {
            "loai": "tinh",
            "phep": op.id,
            "bien": slip_items,
            "don_vi_dich": model.get("don_vi_dich", ""),
        }
    order = sorted(texts)
    combined = " ".join([texts[t] for t in order] + [message])
    verdict = check.check(combined, slip, ops)
    if verdict.status == "passthrough":
        return None
    resumed = {"phep": op.id, "luot": turn, "vong": rounds + 1}
    if op.formula is not None:
        resumed["revision"] = op.formula["revision"]
    if verdict.status == "ask" and rounds < MAX_ROUNDS:
        if verdict.reason == "thieu_bien":
            offsets, at = {}, 0
            for t in order:
                offsets[t] = (at, at + len(texts[t]))
                at += len(texts[t]) + 1

            def turn_of(span: tuple[int, int]) -> int:
                return next((t for t, (a, b) in offsets.items() if a <= span[0] < b), turn)

            resumed["da_co"] = [
                {"ten": v.key, "so": v.raw, "luot": turn_of(v.span)} for v in verdict.values
            ]
            resumed["thieu"] = [v.key for v in verdict.missing]
        else:  # hỏi lại vì số/đơn vị chưa rõ: giữ nguyên phiếu chờ cũ
            resumed["da_co"] = items
            resumed["thieu"] = missing
        return _outcome(
            verdict, model_ms=model_ms, rounds=rounds + 1, pending=resumed, retrieve=retrieve
        )
    out = _outcome(verdict, model_ms=model_ms, rounds=rounds + 1, pending=None, retrieve=retrieve)
    if verdict.status == "ask":  # hết số lượt hỏi: nói rõ còn thiếu gì rồi dừng
        wanted = [m.key for m in verdict.missing] or missing
        left = [v.label for v in op.variables if v.key in wanted]
        tail = f"Mình vẫn còn thiếu: **{', '.join(left)}**. Bạn gửi lại câu hỏi với đủ số liệu và đơn vị giúp mình."
        return Outcome("ask", f"{out.text}\n\n{tail}", out.reason, out.flags, None)
    return out
