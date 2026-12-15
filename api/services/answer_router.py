"""Bộ định tuyến câu trả lời: danh sách handler có thứ tự, handler đầu tiên trả lời được thì thắng.

Mỗi handler trả ``Decision`` hoặc ``None`` (bỏ qua, có thể kèm lý do ``ctx.note``). Không handler nào
khớp thì câu đi RAG (``api/services/chat_stream._rag_events``). Handler gọi bộ trả lời qua tên module để
test patch được một chỗ. Ở đây không dựng SSE và không dựng nguồn cho giao diện.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import quote

from sqlalchemy.orm import Session

from api.schemas import ChatRequest
from core.settings_loader import get_settings
from formula_registry.store import Registry
from llm.guards import CALC_MODE_NO_FORMULA, CALCULATION_GUIDE, is_calculation_request
from query import (
    basic_calc,
    chat_calc,
    doc_catalog,
    doc_overview,
    doc_sections,
    faq,
    kb_answer,
    limit_clarify,
    standard_requirement,
    synonyms,
    unit_convert,
)
from query.phieu import flow as phieu_flow
from query.phieu import formulas as phieu_formulas
from query.phieu import shortcut as phieu_shortcut
from retrieval import retriever

logger = logging.getLogger(__name__)

_UNSET = object()


@dataclass(frozen=True)
class TraceStep:
    handler: str
    outcome: str  # skip | answer | ask | abstain
    reason: str = ""
    ms: int = 0


@dataclass(frozen=True)
class Decision:
    route: str  # tên handler
    family: str  # tra_bang|hoi_lai|tong_hop|bieu_mau|trich_nguyen_van|danh_muc|tu_choi|rag
    answer: str | None  # None khi family == "rag"
    hits: list[dict]
    meta: dict = field(default_factory=dict)
    phieu_cho: dict | None = None  # phiếu chờ gửi lại giao diện (không ghi nhật ký)


class RouteContext:
    """Một câu hỏi đang được định tuyến: giá trị dùng chung giữa các handler, mỗi thứ tính một lần."""

    def __init__(self, req: ChatRequest, db: Session | None, is_admin: bool):
        self.req = req
        self.db = db
        self.is_admin = is_admin
        self.message = req.message  # câu người dùng gõ
        self.trace: list[TraceStep] = []
        self._turns = _turns(req)
        self._reason = ""
        self._expanded: str | None = None
        self._calc = _UNSET
        self._registry_plan = _UNSET
        self.flags: dict = {}  # cờ ghi nhật ký (``chat_route_log.flags``)
        self.yielded: tuple[str, list] | None = None  # câu trả lời đường tắt đã nhường cho phiếu

    @property
    def calc_mode(self) -> bool:
        return self.req.mode == "calc"

    @property
    def turns(self) -> list[list[str]]:
        """[[câu hỏi, câu trả lời], ...] của các lượt trước."""
        return self._turns

    @property
    def expanded(self) -> str:
        """Câu sau khi thêm tên gọi đồng nghĩa ("độ kín" → "độ tụt áp"); chế độ Tính toán giữ nguyên."""
        if self._expanded is None:
            self._expanded = self.message if self.calc_mode else synonyms.expand(self.message)
        return self._expanded

    def calc(self):
        """Kết quả bộ tính công thức đã duyệt (``None``: không công thức nào khớp)."""
        if self._calc is _UNSET:
            history = [tuple(t) for t in self.turns]
            forced = {"forced": True} if self.calc_mode else {}
            self._calc = chat_calc.try_calc(self.expanded, history=history, **forced)
        return self._calc

    def registry_plan(self):
        """Kế hoạch từ sổ đăng ký danh mục 877; chế độ Tính toán không tra."""
        if self._registry_plan is _UNSET:
            self._registry_plan = (
                None
                if self.calc_mode
                else _stream()._registry_plan(self.expanded, [u for u, _ in self.turns])
            )
        return self._registry_plan

    def routed_message(self) -> str:
        return _stream()._with_registry_hint(self.expanded, self.registry_plan())

    def note(self, reason: str) -> None:
        """Lý do handler đang xét bỏ qua câu này (đi vào nhật ký)."""
        self._reason = reason


Handler = Callable[[RouteContext], "Decision | None"]


def _stream():
    # Các hàm tra sổ đăng ký ở chat_stream (test patch ở đó); nạp muộn để không vòng import.
    from api.services import chat_stream

    return chat_stream


def _turns(req: ChatRequest) -> list[list[str]]:
    """Flatten flat message list → [[user, assistant], ...] for build_messages."""
    prior: list[list[str]] = []
    history = req.history
    i = 0
    while i + 1 < len(history):
        u, a = history[i], history[i + 1]
        if u.role == "user" and a.role == "assistant":
            prior.append([u.content, a.content])
        i += 2
    return prior


def pending_formula_answer(message: str, *, forced: bool = False) -> str | None:
    """Quản trị hỏi tính mà công thức phù hợp còn chờ duyệt: chỉ ra từng công thức kèm link mở thẳng nó.
    ``forced``: đã biết là câu tính (chế độ Tính toán, hoặc model đã tự tính)."""
    drafts = chat_calc.pending_matches(message, forced=forced)
    if not drafts:
        return None
    lines = []
    for d in drafts:
        title = d["proposal"]["title"].replace("[", "(").replace("]", ")")
        target = quote(d["source"]["document_id"], safe="") + "/" + quote(d["id"], safe="")
        lines.append(f"- [{title}](#cong-thuc/{target}) - {d['source']['file']}")
    return (
        "Chưa có công thức **đã duyệt** cho phép tính này. Công thức phù hợp đang chờ phê duyệt:\n\n"
        + "\n".join(lines)
        + "\n\nMở công thức, kiểm tra đủ năm bước rồi bấm **Duyệt**, sau đó hỏi lại để tính."
    )


# ── Handler ──────────────────────────────────────────────────────────────────


def _faq(ctx: RouteContext) -> Decision | None:
    known = faq.try_faq_answer(ctx.message)
    if known is None:
        return None
    return Decision("faq", "tra_bang", known.text, known.hits)


def _kb(ctx: RouteContext) -> Decision | None:
    # Nhận đúng câu người dùng gõ, trước khi thêm tên gọi đồng nghĩa.
    table = kb_answer.try_kb_answer(ctx.message, ctx.note)
    if table is None:
        return None
    if table.behavior == "ask":
        family = "hoi_lai"
    else:
        family = "tong_hop" if len(table.fact_ids) > 1 else "tra_bang"
    meta = {
        "fact_ids": list(table.fact_ids),
        "versions": list(table.versions),
        "approved": table.approved,
    }
    return Decision("kb", family, table.text, table.hits, meta)


def _standard_requirement(ctx: RouteContext) -> Decision | None:
    # "Chuẩn mẫu phải có đặc tính đo lường thế nào" cho thiết bị có phạm vi đo + cấp chính xác: phạm vi đo
    # và giới hạn sai số của chuẩn tính tất định, tỷ số lấy từ bảng phương tiện kiểm định của văn bản.
    requirement = standard_requirement.try_answer(ctx.expanded)
    if requirement is None:
        return None
    return Decision("standard_requirement", "bieu_mau", requirement.text, requirement.hits)


def _basic_calc(ctx: RouteContext) -> Decision | None:
    # Phép tính cơ bản (trung bình, hiệu...) chỉ là lưới đỡ khi KHÔNG có công thức đã duyệt: công thức
    # đã duyệt của văn bản được nêu (QTKĐ 1.021: t̄c) giữ nguồn, điều kiện, số hiệu chính của nó. Câu quy đổi
    # đơn vị thuần không bao giờ đi qua kho công thức.
    if get_settings().calc.extended_units and unit_convert.try_convert(ctx.expanded) is not None:
        ctx.note("câu quy đổi đơn vị: nhường unit_convert")
        return None
    basic = basic_calc.try_basic_calc(ctx.expanded, retriever.retrieve)
    if basic is None:
        return None
    if unit_convert.try_convert(ctx.expanded) is None and _formula_wins(ctx):
        ctx.note("công thức đã duyệt thắng phép tính cơ bản")
        return None
    answer, hits = basic
    if _phieu_on() and (unused := _unused_numbers(ctx, answer)):
        ctx.yielded = (answer, hits)
        ctx.note(f"nhường phiếu tính: số {', '.join(unused)} chưa dùng")
        return None
    # Quản trị vẫn được chỉ tới công thức chờ duyệt khớp câu hỏi: kết quả cơ bản trả lời ngay, còn link giúp
    # duyệt công thức của văn bản để lần sau tính đủ nguồn, điều kiện, hiệu chính.
    pending = pending_formula_answer(ctx.expanded, forced=ctx.calc_mode) if ctx.is_admin else None
    if pending:
        answer = answer.rstrip() + "\n\n" + pending
    return Decision("basic_calc", "bieu_mau", answer, hits)


def _phieu_on() -> bool:
    return get_settings().calc.phieu.enabled


def _unused_numbers(ctx: RouteContext, answer: str) -> list[str]:
    def answer_of(question: str) -> str | None:
        found = basic_calc.try_basic_calc(question, lambda _q: [])
        return found[0] if found else None

    return phieu_shortcut.unused_numbers(ctx.expanded, answer_of, answer)


def _formula_wins(ctx: RouteContext) -> bool:
    """Công thức đã duyệt khớp câu (đường cũ). Khi bật phiếu, công thức nằm trong danh mục phiếu: không gọi model hai lần."""
    return not _phieu_on() and _formula_applies(ctx.calc())


def _formula_applies(calc: chat_calc.CalcOutcome | None) -> bool:
    """Công thức chỉ khớp theo tên, không số liệu nào gán được: không được che kết quả của phép tính cơ bản."""
    return calc is not None and (calc.kind != "ask" or calc.matched)


def _limit_clarify(ctx: RouteContext) -> Decision | None:
    # "Có đạt không" mà giới hạn tra bảng theo thông số chưa nêu (loại, độ chia, kiểu nhúng...): hỏi lại.
    previous = tuple(ctx.turns[-1]) if ctx.turns else None
    clarify = limit_clarify.try_clarify(ctx.expanded, previous)
    if clarify is None:
        return None
    family = "hoi_lai" if "?" in clarify.text else "tra_bang"
    return Decision("limit_clarify", family, clarify.text, clarify.hits)


def _unit_convert(ctx: RouteContext) -> Decision | None:
    conv = unit_convert.try_convert(ctx.expanded)
    if conv is None:
        return None
    return Decision("unit_convert", "bieu_mau", conv.text, [])


def _recheck_answer(calc: chat_calc.CalcOutcome) -> str:
    return (
        "Đã tính lại bằng công thức đã được phê duyệt (bộ tính Decimal), theo số liệu mới nhất trong hội thoại:\n\n"
        + "\n\n".join(calc.summary.splitlines())
        + "\n\nKết quả do bộ tính xác định từ số liệu đầu vào, không theo con số nêu trong câu hỏi. "
        "Nếu vẫn thấy khác, hãy kiểm tra lại số liệu và đơn vị đầu vào."
        + (f"\n\n{calc.steps}" if calc.steps else "")
    )


def _calc_hits(calc: chat_calc.CalcOutcome) -> list[dict]:
    """Nguồn của lượt tính lại: đoạn trong chính tài liệu chứa công thức đã tính."""
    stems = sorted({r["formula"]["source"]["document_id"] for r in calc.results})
    try:
        hits = retriever.retrieve_pinned(calc.question, stems)
    except Exception as exc:  # noqa: BLE001 - không có nguồn vẫn trả kết quả tính
        logger.warning("Không tìm được nguồn cho kết quả tính lại: %s", exc)
        return []
    return [h for h in hits if h.get("payload", {}).get("file_stem") in stems]


def _document_hits(question: str, document_id: str) -> list[dict]:
    """Nguồn của câu trả lời công thức: đoạn trong chính tài liệu chứa công thức đã tính."""
    try:
        hits = retriever.retrieve_pinned(question, [document_id])
    except Exception as exc:  # noqa: BLE001 - không có nguồn vẫn trả kết quả tính
        logger.warning("Không tìm được nguồn cho công thức đã tính: %s", exc)
        return []
    return [h for h in hits if h.get("payload", {}).get("file_stem") == document_id]


def _approved_formula(ctx: RouteContext) -> Decision | None:
    """Tính toán chỉ bằng công thức ĐÃ DUYỆT (bộ tính Decimal): hỏi lại số liệu, số liệu không hợp lệ,
    tính lại thì trả lời ngay; kết quả tính bình thường đi tiếp để RAG diễn đạt."""
    calc = ctx.calc()
    if calc is None:
        ctx.note("không khớp công thức đã duyệt")
        return None
    if calc.kind in ("ask", "invalid"):
        return Decision("approved_formula", "hoi_lai", calc.text, [])
    if calc.kind == "answer" and calc.recheck:
        # Người dùng báo tính sai / sửa số liệu: trả kết quả của bộ tính, không để model diễn đạt
        # (model hay xin lỗi rồi nhận con số người dùng nêu là đúng).
        return Decision("approved_formula", "bieu_mau", _recheck_answer(calc), _calc_hits(calc))
    ctx.note("đã tính, để RAG diễn đạt kèm nguồn")
    return None


def _calculation_guide(ctx: RouteContext) -> Decision | None:
    if (not _phieu_on() and ctx.calc() is not None) or not is_calculation_request(ctx.expanded):
        return None
    if chat_calc.is_method_question(ctx.expanded):
        return None
    # Chỉ quản trị duyệt được công thức nên chỉ quản trị thấy công thức nháp và link tới nó.
    pending = pending_formula_answer(ctx.expanded) if ctx.is_admin else None
    return Decision("calculation_guide", "tu_choi", pending or CALCULATION_GUIDE, [])


def _calc_no_formula(ctx: RouteContext) -> Decision | None:
    if not _phieu_on() and ctx.calc() is not None:
        return None
    pending = pending_formula_answer(ctx.expanded, forced=True) if ctx.is_admin else None
    return Decision("calc_no_formula", "tu_choi", pending or CALC_MODE_NO_FORMULA, [])


def _registry(ctx: RouteContext) -> Decision | None:
    # Tầng 1: sổ đăng ký danh mục 877. Câu hỏi chung trả lời xong ở đây (nguyên văn, không qua LLM);
    # câu hỏi sâu nhận danh sách tài liệu cần tìm (docs/KIEN_TRUC_DANH_MUC_877.md).
    plan = ctx.registry_plan()
    if plan is None:
        return None
    if plan.mode != "answer":
        ctx.note(f"sổ đăng ký chỉ tài liệu cần tìm ({plan.mode})")
        return None
    return Decision("registry", "danh_muc", plan.text, plan.hits)


def _verbatim(route: str, family: str, direct, ctx: RouteContext) -> Decision | None:
    """Câu trả lời nguyên văn từ tài liệu, ghép phần trả lời chung của sổ đăng ký nếu có."""
    if direct is None:
        return None
    text, hits = direct.text, direct.hits
    plan = ctx.registry_plan()
    if plan is not None:
        text, hits = _stream()._registry_direct(plan, text, hits)
    return Decision(route, family, text, hits)


def _doc_catalog(ctx: RouteContext) -> Decision | None:
    direct = doc_catalog.try_catalog_answer(ctx.expanded)
    return _verbatim("doc_catalog", "danh_muc", direct, ctx)


def _scope_listing(ctx: RouteContext) -> Decision | None:
    # "những thiết bị chuẩn mẫu nào có trong kho": đủ cả nhóm
    direct = doc_catalog.try_scope_listing(ctx.expanded)
    return _verbatim("scope_listing", "danh_muc", direct, ctx)


def _doc_sections(ctx: RouteContext) -> Decision | None:
    direct = doc_sections.try_section_answer(ctx.routed_message())
    return _verbatim("doc_sections", "trich_nguyen_van", direct, ctx)


def _doc_overview(ctx: RouteContext) -> Decision | None:
    direct = doc_overview.try_document_answer(ctx.routed_message())
    return _verbatim("doc_overview", "trich_nguyen_van", direct, ctx)


def _user_texts(ctx: RouteContext) -> list[str]:
    return [m.content for m in ctx.req.history if m.role == "user"]


_FORMULA_CACHE: dict = {}
_FORMULA_TTL_S = 20.0


def _formula_records() -> tuple[list[dict], list[dict]]:
    """(đã duyệt, đã kiểm máy chưa duyệt) của kho công thức; đọc lại sau ``_FORMULA_TTL_S`` giây."""
    now = time.monotonic()
    hit = _FORMULA_CACHE.get("v")
    if hit and now - hit[0] < _FORMULA_TTL_S:
        return hit[1]
    try:
        registry = Registry()
        value = (
            registry.approved(),
            registry.machine_checked() if get_settings().calc.phieu.unreviewed_formulas else [],
        )
    except Exception as exc:  # noqa: BLE001 - kho công thức hỏng: phiếu chỉ còn phép cơ bản
        logger.warning("Không đọc được kho công thức cho phiếu tính: %s", exc)
        value = ([], [])
    _FORMULA_CACHE["v"] = (now, value)
    return value


def _formula_ops(question: str) -> tuple:
    approved, checked = _formula_records()
    return phieu_formulas.select(
        question, approved, checked, allow_unreviewed=get_settings().calc.phieu.unreviewed_formulas
    )


def _all_formula_ops() -> tuple:
    approved, checked = _formula_records()
    return tuple(phieu_formulas.to_op(r, unreviewed=False) for r in approved) + tuple(
        phieu_formulas.to_op(r, unreviewed=True) for r in checked
    )


def _phieu_decision(ctx: RouteContext, out: phieu_flow.Outcome) -> Decision:
    kinds = {"answer": ("phieu.answer", "bieu_mau"), "ask": ("phieu.ask", "hoi_lai")}
    route, family = kinds.get(out.kind, ("phieu.refuse", "tu_choi"))
    ctx.flags["phieu"] = {**out.flags, **({"shortcut_yield": True} if ctx.yielded else {})}
    hits = out.hits
    if out.kind == "answer" and out.flags.get("document") and not hits:
        hits = _document_hits(ctx.expanded, out.flags["document"])
    return Decision(
        route,
        family,
        out.text,
        hits,
        {"phieu": {"phep": out.flags.get("phep", "")}},
        out.phieu_cho,
    )


def _phieu_tiep(ctx: RouteContext) -> Decision | None:
    """Trả lời của người dùng cho câu hỏi lại của phiếu tính (phiếu chờ do giao diện gửi lại, máy chủ kiểm lại)."""
    last = ctx.req.history[-1] if ctx.req.history else None
    if last is None or last.role != "assistant" or last.phieu is None:
        return None
    out = phieu_flow.follow(
        ctx.message,
        pending=last.phieu,
        user_texts=_user_texts(ctx),
        retrieve=retriever.retrieve,
        formula_ops=_all_formula_ops(),
    )
    if out is None:
        ctx.note("bỏ phiếu đang chờ")
        return None
    return _phieu_decision(ctx, out)


def _phieu(ctx: RouteContext) -> Decision | None:
    out = phieu_flow.first(
        ctx.message,
        turn=len(_user_texts(ctx)),
        calc_mode=ctx.calc_mode,
        retrieve=retriever.retrieve,
        formula_ops=_formula_ops(ctx.expanded),
    )
    if out.kind == "passthrough":
        if out.reason != "cong_dong":
            ctx.flags["phieu"] = {**out.flags, "ly_do": out.reason, "fallthrough": True}
        if ctx.yielded:  # không lập được phiếu: chạy như khi tắt cờ
            answer, hits = ctx.yielded
            return Decision("phieu.shortcut_yield", "bieu_mau", answer, hits)
        ctx.note(f"phiếu bỏ qua ({out.reason})")
        return None
    return _phieu_decision(ctx, out)


def _rag(ctx: RouteContext) -> Decision:
    return Decision("rag", "rag", None, [])


AUTO: tuple[tuple[str, Handler], ...] = (
    ("faq", _faq),
    ("kb", _kb),
    ("standard_requirement", _standard_requirement),
    ("basic_calc", _basic_calc),
    ("limit_clarify", _limit_clarify),
    ("unit_convert", _unit_convert),
    ("approved_formula", _approved_formula),
    ("calculation_guide", _calculation_guide),
    ("registry", _registry),
    ("doc_catalog", _doc_catalog),
    ("scope_listing", _scope_listing),
    ("doc_sections", _doc_sections),
    ("doc_overview", _doc_overview),
    ("rag", _rag),
)

# Chế độ Tính toán (nút trên khung hỏi đáp): chỉ các bộ tính tất định. Công thức đã duyệt đã tính xong
# (không phải hỏi lại) thì không handler nào khớp: RAG diễn đạt kết quả.
CALC: tuple[tuple[str, Handler], ...] = (
    ("standard_requirement", _standard_requirement),
    ("basic_calc", _basic_calc),
    ("unit_convert", _unit_convert),
    ("approved_formula", _approved_formula),
    ("calc_no_formula", _calc_no_formula),
)

# Khi bật ``calc.phieu.enabled`` (spec phiếu tính mục 8): phiếu đứng trước công thức đã duyệt; đường tắt
# quy đổi đơn vị đứng trước phép tính cơ bản và nhường phiếu khi còn số chưa dùng.
AUTO_PHIEU: tuple[tuple[str, Handler], ...] = (
    ("faq", _faq),
    ("kb", _kb),
    ("standard_requirement", _standard_requirement),
    ("phieu_tiep", _phieu_tiep),
    ("unit_convert", _unit_convert),
    ("basic_calc", _basic_calc),
    ("limit_clarify", _limit_clarify),
    ("phieu", _phieu),
    ("calculation_guide", _calculation_guide),
    ("registry", _registry),
    ("doc_catalog", _doc_catalog),
    ("scope_listing", _scope_listing),
    ("doc_sections", _doc_sections),
    ("doc_overview", _doc_overview),
    ("rag", _rag),
)
CALC_PHIEU: tuple[tuple[str, Handler], ...] = (
    ("standard_requirement", _standard_requirement),
    ("phieu_tiep", _phieu_tiep),
    ("unit_convert", _unit_convert),
    ("basic_calc", _basic_calc),
    ("phieu", _phieu),
    ("calc_no_formula", _calc_no_formula),
)


def handlers(calc_mode: bool) -> tuple[tuple[str, Handler], ...]:
    """Danh sách handler của chế độ; cờ tắt thì đúng danh sách cũ."""
    if _phieu_on():
        return CALC_PHIEU if calc_mode else AUTO_PHIEU
    return CALC if calc_mode else AUTO


_OUTCOMES = {"hoi_lai": "ask", "tu_choi": "abstain"}


def decide(ctx: RouteContext) -> Decision:
    """Xét lần lượt các handler của chế độ; không handler nào khớp thì đi RAG."""
    for name, handler in handlers(ctx.calc_mode):
        ctx.note("")
        started = time.monotonic()
        decision = handler(ctx)
        ms = int((time.monotonic() - started) * 1000)
        if decision is None:
            ctx.trace.append(TraceStep(name, "skip", ctx._reason, ms))
            continue
        ctx.trace.append(TraceStep(name, _OUTCOMES.get(decision.family, "answer"), "", ms))
        return decision
    return Decision("rag", "rag", None, [])
