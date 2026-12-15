"""Luồng SSE của /api/chat/stream: truy hồi văn bản và stream LLM.

Tách nguyên từ api_server.py. Gọi qua tên module (retriever.retrieve,
generator.stream_ollama) để test chỉ cần patch một chỗ. Câu hỏi đi thẳng pipeline
RAG; xử lý câu hỏi mơ hồ thiết bị nằm ở nhánh văn bản.
"""

from __future__ import annotations

import json
import logging
import re
import time
from collections.abc import Iterator
from dataclasses import replace

from sqlalchemy.orm import Session

from api.schemas import ChatMessage, ChatRequest
from api.services import answer_router, route_log
from core.degree import fix_degree_text
from core.latex import fix_latex, restore_formulas
from core.settings_loader import get_settings
from knowledge.catalog_codes import parse_codes
from llm import citations, generator, number_check, required_points
from llm.guards import (
    CALCULATION_GUIDE,
    REFUSAL_SENTENCE,
    enforce_refusal_stop,
)
from llm.lang_guard import LANGUAGE_FALLBACK, CjkStreamGuard, strip_cjk
from llm.prompt import build_messages

# Một số bộ trả lời chỉ answer_router gọi; import ở đây để test patch được qua ``chat_stream.<module>``.
from query import (  # noqa: F401
    basic_calc,
    chat_calc,
    device_ambiguity,
    doc_catalog,
    doc_overview,
    doc_sections,
    extractive,
    faq,
    history_context,
    kb_answer,
    limit_clarify,
    multi_document,
    object_scope,
    registry_answer,
    standard_requirement,
    synonyms,
    table_lookup,
    unit_convert,
)
from retrieval import doc_pages, doc_scope, doc_titles, retriever, router
from retrieval.context_builder import build_context_and_citations, filter_by_confidence
from retrieval.quote import build_quote

logger = logging.getLogger(__name__)


def _sse(obj: dict) -> str:
    # Câu trả lời trích nguyên văn từ Markdown (mục, tổng quan, danh mục) và đầu ra LLM đều qua đây:
    # sửa ký hiệu độ sai (oC, ºC) tại điểm phát. Nguồn đã sửa từ truy xuất, nên không đụng tới
    # (vị trí đoạn trích tính theo văn bản nguồn).
    obj = {
        k: fix_degree_text(v) if k in ("text", "answer") and isinstance(v, str) else v
        for k, v in obj.items()
    }
    return f"data: {json.dumps(obj, ensure_ascii=False)}\n\n"


def _history_to_prior(history: list[ChatMessage]) -> list[list[str]]:
    """Flatten flat message list → [[user, assistant], ...] for build_messages."""
    prior: list[list[str]] = []
    i = 0
    while i + 1 < len(history):
        u, a = history[i], history[i + 1]
        if u.role == "user" and a.role == "assistant":
            prior.append([u.content, a.content])
        i += 2
    return prior


def _build_sources_payload(results: list[dict]) -> list[dict]:
    quote_anchors = get_settings().llm.context.quote_anchors
    out = []
    # Hit từ mục/tổng quan/danh mục đọc thẳng Markdown không qua retriever: sửa độ ở đây (idempotent).
    for i, r in enumerate(retriever.fix_degree_signs(results), 1):
        p = r["payload"]
        pp = r.get("parent_payload")
        child_text = p["text"]
        snippet = child_text[:220].replace("\n", " ")
        if len(child_text) > 220:
            snippet += "…"
        parent_text = pp["text"] if pp else child_text
        page, page_exact = doc_pages.page_for(p["file_stem"], p["section_path"])
        out.append(
            {
                "index": i,
                "file_stem": p["file_stem"],
                "section_path": r.get("cited_section_path") or p["section_path"],
                "page": page,
                "page_exact": page_exact,
                "kind": p.get("kind", "paragraph"),
                "snippet": snippet,
                "rerank_score": round(r.get("rerank_score", 0.0), 4),
                "parent_text": parent_text,
                "child_text": child_text,
                # Đoạn trích cho panel nguồn: các đoạn con khớp nhất + công thức chúng nói tới.
                "quote": build_quote(
                    parent_text, (r.get("anchor_texts") or [child_text])[:quote_anchors]
                ),
            }
        )
    return out


_CITATION_RE = re.compile(r"\[(\d+)\]")


def _shift_citations(text: str, offset: int) -> str:
    """Dời số [n] khi ghép hai danh sách nguồn (danh mục 877 sau nguồn RAG)."""
    return _CITATION_RE.sub(lambda m: f"[{int(m.group(1)) + offset}]", text) if offset else text


def _registry_plan(message: str, prior_questions: list[str]) -> registry_answer.RegistryPlan | None:
    """Tầng 1: tra sổ đăng ký danh mục 877. Lỗi bất kỳ thì ``None``: chat chạy như cũ."""
    try:
        plan = registry_answer.plan(message, prior_questions)
    except Exception as e:  # noqa: BLE001 - sổ đăng ký là lớp thêm, không được làm hỏng chat
        logger.warning("Tra sổ đăng ký danh mục thất bại: %s", e)
        return None
    if plan is None or plan.mode == "answer" and not plan.no_document:
        return plan
    # Câu nêu mã tài liệu mà kho ghim được ("QTKĐ 1.061 nói về gì"): mã thắng. Số trong danh mục có thể là
    # quy trình khác cùng số (danh mục: 1.061:2016 khí áp kế; kho: 1.061:2021 van an toàn).
    if (plan.no_document or any(c.prefix for c in parse_codes(message))) and _routed(message):
        if plan.kind != "selection":
            return None
        # Danh sách chuẩn (lọc theo lĩnh vực, dải đo) vẫn đúng; chỉ bỏ vùng ghim của danh mục để router ghim văn bản.
        return replace(
            plan,
            mode="both",
            no_document=False,
            stems=frozenset(),
            catalog_block="",
            note="",
            routing_hint="",
        )
    return plan


def _document_question(message: str, plan: registry_answer.RegistryPlan | None) -> str:
    """Câu đưa cho tìm sâu và LLM: phần sổ đăng ký đã trả lời thì chỉ hỏi phần thuộc về văn bản."""
    return plan.document_question if plan is not None and plan.document_question else message


def _routed(message: str) -> bool:
    try:
        return bool(router.route_files(message))
    except Exception as e:  # noqa: BLE001 - không định tuyến được thì coi như câu không nêu tài liệu
        logger.warning("Không định tuyến được câu hỏi: %s", e)
        return False


def _with_registry_hint(message: str, plan: registry_answer.RegistryPlan | None) -> str:
    """Nối mã tài liệu sổ đăng ký đã chọn vào câu hỏi để các bộ trả lời nguyên văn (mục tài liệu, hồ sơ)
    ghim đúng tài liệu; câu đã nêu mã thì giữ nguyên."""
    if plan is None or not plan.routing_hint or _routed(message):
        return message
    return f"{message} ({plan.routing_hint})"


def _registry_direct(plan: registry_answer.RegistryPlan, direct_text: str, direct_hits: list[dict]):
    """Ghép phần trả lời chung từ danh mục với câu trả lời nguyên văn của tài liệu đã ghim."""
    text = direct_text
    if plan.text:
        text = plan.text + "\n\n" + _shift_citations(direct_text, len(plan.hits))
    if plan.note:
        text += "\n\n" + plan.note
    return text, plan.hits + direct_hits


def _detect_device_ambiguity(
    db: Session | None, question: str
) -> device_ambiguity.DeviceAmbiguity | None:
    """Câu hỏi nêu loại thiết bị chung chung (khớp nhiều QTKĐ)? None nếu không/không đọc được DB.

    Câu thuộc loại ưu tiên ("thiết bị chuẩn mẫu áp kế píttông") đã có nhóm tài liệu riêng: không ép về
    các QTKĐ cùng tên loại thiết bị."""
    if db is None or doc_scope.asks_priority(question):
        return None
    try:
        catalog = device_ambiguity.load_device_procedures(db)
    except Exception as e:  # noqa: BLE001 - thiếu danh mục thì trả lời như cũ
        logger.warning("Không đọc được danh mục QTKĐ để kiểm tra câu hỏi mơ hồ: %s", e)
        return None
    return device_ambiguity.find_device_ambiguity(question, catalog)


def _object_out_of_scope(question: str, results: list[dict]) -> bool:
    """Hỏi quy trình/điều kiện kiểm định của đối tượng không thuộc QTKĐ nào trong kho?"""
    cfg = get_settings().object_scope
    if not cfg.enabled or not object_scope.object_phrase(question, cfg):
        return False
    try:
        if router.route_files(question):
            return False  # nêu số QTKĐ hoặc thiết bị đã biết: đối tượng thuộc kho
        objects = [doc_titles.title_for(stem) for stem in router.known_files()]
        objects += list(router.device_aliases())
    except Exception as e:  # noqa: BLE001 - không dựng được tập đối tượng thì trả lời như cũ
        logger.warning("Không dựng được tập đối tượng kiểm định: %s", e)
        return False
    scope_re = re.compile(cfg.scope_section_pattern, re.IGNORECASE)
    scopes = []
    for r in results:
        for payload in (r.get("payload") or {}, r.get("parent_payload") or {}):
            if scope_re.search(payload.get("section_path", "")):
                scopes.append(payload.get("text", ""))
    return object_scope.is_out_of_scope(question, objects, scopes, cfg)


def _names_device(question: str) -> bool:
    try:
        return multi_document.names_device(
            question,
            router.device_aliases(),
            get_settings().llm.multi_document.generic_device_words,
        )
    except Exception as e:  # noqa: BLE001 - không đọc được từ điển thiết bị thì coi như không nêu
        logger.warning("Không đọc được từ điển thiết bị: %s", e)
        return False


def _document_plan(question: str, results: list[dict]) -> list[multi_document.DocumentGroup] | None:
    """Tài liệu có thể cần hỏi bổ sung, hoặc None: chỉ trả lời một lượt như thường."""
    cfg = get_settings().llm.multi_document
    groups = multi_document.group_by_document([r["payload"]["file_stem"] for r in results])
    if not cfg.enabled or len(groups) < max(cfg.min_documents, 2):
        return None
    texts = [r["payload"].get("text", "") for r in results]
    texts += [r["parent_payload"].get("text", "") for r in results if r.get("parent_payload")]
    if multi_document.names_unknown_document(question, texts):
        return None  # văn bản ngoài kho: để nhánh một lượt từ chối như mốc
    try:
        named = router.route_files(question)
    except Exception as e:  # noqa: BLE001 - không định tuyến được thì trả lời như cũ
        logger.warning("Không định tuyến được câu hỏi cho nhánh nhiều tài liệu: %s", e)
        return None
    if not named and _names_device(question):
        return None  # nêu một loại thiết bị (chưa đủ để ghim file): trả lời một lượt, không tách tài liệu
    return multi_document.select_documents(
        groups, named, min_documents=cfg.min_documents, max_documents=cfg.max_documents
    )


def _supplement_uncovered(
    question: str,
    results: list[dict],
    groups: list[multi_document.DocumentGroup],
    general: str,
    started_at: float | None = None,
) -> tuple[str, str] | None:
    """Câu trả lời chung có trước; chỉ hỏi RIÊNG các tài liệu mà nó chưa có dòng khẳng định trích [n] tới.

    Ngữ cảnh mỗi lượt chỉ gồm nguồn của một tài liệu (giữ số [n] gốc). Lượt trả "không nêu" thì bỏ qua,
    không ghi đè lên câu chung. Trả (các dòng bổ sung, ngữ cảnh đã dùng) hoặc None khi không có gì thêm."""
    cfg = get_settings().llm.multi_document
    chat = get_settings().llm.chat
    try:
        named = len(router.route_files(question)) >= 2
    except Exception:  # noqa: BLE001 - không định tuyến được: coi như câu chung
        named = False
    missing = multi_document.followup_groups(
        multi_document.uncovered_groups(general, groups),
        [r.get("rerank_score", 0.0) for r in results],
        limit=cfg.max_followups_named if named else cfg.max_followups,
        min_score=0.0
        if named
        else cfg.min_followup_score,  # tài liệu được nêu đích danh luôn đáng hỏi
    )
    entries: list[tuple[str, str]] = []
    contexts: list[str] = []
    for group in missing:
        if started_at is not None and not multi_document.within_budget(
            time.monotonic() - started_at, cfg.time_budget_s
        ):
            break  # đã quá ngân sách thời gian: giữ p95
        subset = [results[i] for i in group.positions]
        ctx, _ = build_context_and_citations(
            subset,
            numbers=[i + 1 for i in group.positions],
            total_chars=cfg.context_chars,
            question=question,
        )
        title = doc_titles.title_for(group.stem)
        number = re.search(r"\d+\.\d+", group.stem)
        short = number.group(0) if number else group.stem
        label = f"{short} ({title})" if title else short
        messages = build_messages(question, ctx, [], guidance=multi_document.document_note(label))
        try:
            raw = generator.chat_once(
                messages, num_predict=cfg.num_predict, timeout_s=chat.timeout_s
            )
        except Exception as e:  # noqa: BLE001 - lỗi một tài liệu: giữ câu trả lời chung
            logger.warning("Hỏi riêng tài liệu %s thất bại: %s", group.stem, e)
            break
        text = _finalize_text(raw, ctx)
        if multi_document.is_empty_answer(text):
            continue
        contexts.append(ctx)
        entries.append((label, text))
    if not entries:
        return None
    if cfg.merge_identical:
        entries = multi_document.merge_identical(entries, cfg.merge_max_chars)
    return multi_document.render(entries), "\n\n---\n\n".join(contexts)


def _finalize_text(raw: str, context: str) -> str:
    """Lọc CJK, cắt sau câu từ chối, chuẩn hóa công thức: cùng đường xử lý cho bản stream và bản sinh lại."""
    stripped = strip_cjk(raw)
    partial = LANGUAGE_FALLBACK if stripped.empty else stripped.text
    return restore_formulas(fix_latex(enforce_refusal_stop(partial)), context)


def _verify_numbers(
    body: str, messages: list[dict], context: str, allowed_extra: str, *, annotate: bool = True
) -> tuple[str, list[str]]:
    """Số liệu trong câu trả lời phải có trong nguồn (hoặc trong câu hỏi/kết quả tính). Có số lạ thì
    sinh lại tối đa ``max_regen`` lần kèm danh sách số lạ; vẫn còn thì ghi chú để người dùng đối chiếu."""
    cfg = get_settings().llm.number_check
    if not cfg.enabled:
        return body, []
    chat = get_settings().llm.chat
    check_ctx = context + "\n" + allowed_extra
    bad = number_check.unsupported(body, check_ctx)
    for _ in range(cfg.max_regen if bad else 0):
        hint = (
            "\n\n(Kiểm tra số liệu: các số sau KHÔNG có trong các nguồn: "
            + "; ".join(bad)
            + ". Hãy trả lời lại, chỉ dùng số liệu trích NGUYÊN VĂN từ nguồn.)"
        )
        retry = messages[:-1] + [{"role": "user", "content": messages[-1]["content"] + hint}]
        try:
            text = generator.chat_once(
                retry, num_predict=chat.max_new_tokens, timeout_s=chat.timeout_s
            )
        except Exception as exc:  # noqa: BLE001 - giữ câu trả lời ban đầu
            logger.warning("Sinh lại để sửa số liệu thất bại: %s", exc)
            break
        cand = _finalize_text(text, context)
        cand_bad = number_check.unsupported(cand, check_ctx)
        if len(cand_bad) >= len(bad):
            break
        body, bad = cand, cand_bad
        if not bad:
            break
    if bad:
        logger.warning("Số liệu chưa có trong nguồn: %s", bad)
        if annotate:
            body += (
                "\n\n> Lưu ý: số liệu "
                + "; ".join(f"«{b}»" for b in bad)
                + " chưa tìm thấy trong các nguồn đã trích, cần đối chiếu trực tiếp với tài liệu."
            )
    return body, bad


def _required_points(question: str, body: str, sources: list[dict]) -> str:
    """Các câu nguyên văn của nguồn cho ý bắt buộc mà ``body`` còn thiếu ("" = đủ)."""
    found = required_points.missing(
        question,
        body,
        [(s["section_path"], s["parent_text"]) for s in sources],
        get_settings().llm.required_points,
    )
    return "\n".join(f"Bổ sung theo nguồn [{n}]: «{sentence}»" for sentence, n in found)


def _faq_events(known: faq.FaqAnswer) -> Iterator[str]:
    """Đáp án từ bộ câu hỏi - đáp án: chờ một lúc rồi hiện dần từng cụm từ như câu trả lời sinh ra.

    ``faq.show_sources`` tắt thì không gửi nguồn và không gắn [1] (giao diện ẩn cả nhãn lẫn chip nguồn).
    """
    cfg = get_settings().faq
    if cfg.show_sources:
        answer = f"{known.text} [1]"
        sources = _build_sources_payload(known.hits)
        yield _sse({"type": "sources", "sources": sources})
    else:
        answer, sources = known.text, []
    yield _sse({"type": "status", "text": "⏳ Đang tra cứu tài liệu…"})
    time.sleep(cfg.answer_delay_s)
    words = re.split(r"(\s+)", answer)
    step = cfg.stream_chunk_words * 2  # mỗi từ đi kèm khoảng trắng sau nó
    for start in range(0, len(words), step):
        yield _sse({"type": "delta", "text": "".join(words[start : start + step])})
        time.sleep(cfg.stream_interval_s)
    yield _sse({"type": "done", "answer": answer, "sources": sources})


def chat_stream_events(
    req: ChatRequest, db: Session | None = None, *, is_admin: bool = False
) -> Iterator[str]:
    """Định tuyến câu hỏi (``answer_router``) rồi phát SSE: câu tất định trả ngay, còn lại đi RAG."""
    ctx = answer_router.RouteContext(req, db, is_admin)
    decision = answer_router.decide(ctx)
    info = {
        "route": decision.route,
        "family": decision.family,
        "meta": decision.meta,
        "flags": ctx.flags,
    }
    events = _decided_events(ctx, decision, info)
    if req.recorded:
        events = route_log.recorded(events, ctx, info)
    yield from events


def _decided_events(
    ctx: answer_router.RouteContext, decision: answer_router.Decision, info: dict
) -> Iterator[str]:
    if decision.route == "faq":
        yield from _faq_events(faq.FaqAnswer(decision.answer, decision.hits))
    elif decision.family == "rag":
        yield from _rag_events(
            ctx.req.model_copy(update={"message": ctx.expanded}),
            ctx.db,
            ctx.calc(),
            ctx.registry_plan(),
            is_admin=ctx.is_admin,
            info=info,
        )
    else:
        sources = _build_sources_payload(decision.hits)
        done = {"type": "done", "answer": decision.answer, "sources": sources}
        if ctx.flags.get("phieu", {}).get(
            "unreviewed"
        ):  # câu trả lời dùng công thức chưa duyệt (đã kiểm máy)
            done["unreviewed"] = True
        if decision.phieu_cho:  # phiếu tính còn chờ số liệu: giao diện gửi lại ở lượt sau
            done["phieu_cho"] = decision.phieu_cho
        yield _sse(done)


def _mark(info: dict, route: str, family: str) -> None:
    info["route"], info["family"] = route, family


def _rag_events(
    req: ChatRequest,
    db: Session | None,
    calc: chat_calc.CalcOutcome | None,
    registry_plan: registry_answer.RegistryPlan | None,
    *,
    is_admin: bool = False,
    info: dict,
) -> Iterator[str]:
    """Tìm nguồn, dựng ngữ cảnh và để LLM diễn đạt (kèm khối KẾT QUẢ TÍNH khi đã tính bằng công thức đã duyệt)."""
    prior = _history_to_prior(req.history)

    # "Áp kế pít tông ..." khớp nhiều loại (kiểu H3000, tiêu chuẩn): không được trả lời
    # bằng số liệu của một loại như câu trả lời chung. Sổ đăng ký đã chọn đúng dòng danh mục thì bỏ qua.
    ambiguity = _detect_device_ambiguity(db, req.message) if registry_plan is None else None

    yield _sse({"type": "status", "text": "⏳ Đang nhúng câu hỏi (embedding)…"})

    retrieval_query = (
        device_ambiguity.scoped_retrieval_query(req.message, ambiguity)
        if ambiguity is not None
        else history_context.standalone_query(req.message, prior)
    )
    # Câu hỏi tiếp "còn cái thứ 2 thì sao": tìm kiếm và LLM cần tên đối tượng, không phải "cái thứ 2".
    llm_question = _document_question(req.message, registry_plan)
    if llm_question != req.message:
        retrieval_query = llm_question
    elif registry_plan is not None and registry_plan.subject:
        llm_question = f"{req.message} (đối tượng: {registry_plan.subject})"
        retrieval_query = f"{registry_plan.subject}: {req.message}"
    calc_stems: list[str] = []
    if calc is not None and calc.kind == "answer":
        calc_stems = sorted({r["formula"]["source"]["document_id"] for r in calc.results})
    if calc_stems:
        # Đã tính bằng công thức đã duyệt: ngữ cảnh và nguồn lấy từ chính tài liệu chứa công thức, theo câu
        # đã ghép (lượt chỉ bổ sung số liệu không có tên đại lượng để tìm), để LLM trích đúng công thức và nguồn.
        retrieval_query = llm_question = calc.question or req.message
    try:
        if calc_stems:
            results = retriever.retrieve_pinned(retrieval_query, calc_stems)
        elif registry_plan is not None and registry_plan.stems:
            # Tầng 2: chỉ tìm trong tài liệu sổ đăng ký chỉ ra; điểm thấp thì tự tìm toàn kho.
            results = retriever.retrieve_pinned(retrieval_query, registry_plan.stems)
        else:
            results = retriever.retrieve(retrieval_query)
    except Exception as e:
        yield _sse({"type": "error", "text": f"Lỗi tìm kiếm: {e}"})
        return

    if not results:
        _mark(info, "rag.no_results", "tu_choi")
        answer = "Không tìm thấy thông tin liên quan trong tài liệu QTKĐ."
        reg_sources: list[dict] = []
        if registry_plan is not None and registry_plan.text:
            answer = registry_plan.text + "\n\n" + answer
            reg_sources = _build_sources_payload(registry_plan.hits)
        yield _sse({"type": "done", "answer": answer, "sources": reg_sources})
        return

    # Cắt đuôi nguồn điểm thấp → panel + ngữ cảnh LLM chỉ còn nguồn uy tín ([n] khớp).
    results = filter_by_confidence(results)
    # Đối tượng có trong danh mục 877 thì không từ chối vì "ngoài phạm vi kho".
    if registry_plan is None and _object_out_of_scope(req.message, results):
        _mark(info, "rag.object_out_of_scope", "tu_choi")
        yield _sse({"type": "done", "answer": REFUSAL_SENTENCE, "sources": []})
        return
    # Nguồn danh mục 877 đứng SAU nguồn RAG để số [n] của LLM giữ nguyên; phần chung dời số theo.
    registry_hits = registry_plan.hits if registry_plan is not None else []
    sources = _build_sources_payload(results + registry_hits)
    reg_pre = ""
    reg_post = ""
    if registry_plan is not None:
        if registry_plan.text:
            reg_pre = _shift_citations(registry_plan.text, len(results)) + "\n\n"
        if registry_plan.note:
            reg_post = "\n\n" + registry_plan.note
    info["sources"] = sources
    yield _sse({"type": "sources", "sources": sources})
    if reg_pre:
        yield _sse({"type": "delta", "text": reg_pre})

    reference = extractive.reference_answer(results)
    if reference is not None:
        _mark(info, "rag.reference", "trich_nguyen_van")
        reference = citations.add_citations(reference, sources, doc_titles.title_for)
        yield _sse({"type": "delta", "text": reference + reg_post})
        yield _sse({"type": "done", "answer": reg_pre + reference + reg_post, "sources": sources})
        return

    if calc is None and get_settings().llm.multi_document.extractive_enabled:
        cell_answer = table_lookup.answer(req.message, results)
        if cell_answer is not None:
            _mark(info, "rag.table_cell", "tra_bang")
            cell_answer = citations.add_citations(cell_answer, sources, doc_titles.title_for)
            yield _sse({"type": "delta", "text": cell_answer + reg_post})
            yield _sse(
                {"type": "done", "answer": reg_pre + cell_answer + reg_post, "sources": sources}
            )
            return

    context_str, _ = build_context_and_citations(results, question=retrieval_query)
    facts = doc_sections.comparison_facts(req.message)
    if facts is not None:
        context_str = facts + "\n\n---\n\n" + context_str
    if registry_plan is not None and registry_plan.catalog_block:
        context_str = registry_plan.catalog_block + "\n\n---\n\n" + context_str
    if calc is not None and calc.kind == "answer":
        context_str = calc.block + "\n\n---\n\n" + context_str
    guidance = device_ambiguity.ambiguity_guidance(ambiguity) if ambiguity is not None else None
    plan = _document_plan(retrieval_query, results) if ambiguity is None and calc is None else None
    if ambiguity is not None and calc is None:
        plan = multi_document.group_by_document([r['payload']['file_stem'] for r in results])
    if plan is not None:
        quoted = extractive.answer(retrieval_query, results, plan)
        if quoted is not None:
            _mark(info, "rag.extractive", "trich_nguyen_van")
            if ambiguity is not None:
                quoted = (
                    device_ambiguity.ambiguity_preface(ambiguity)
                    + quoted
                    + device_ambiguity.ambiguity_closing(ambiguity)
                )
            # Exact quotations retain their original source index; no LLM rewrite.
            quoted = citations.add_citations(quoted, sources, doc_titles.title_for)
            yield _sse({"type": "delta", "text": quoted + reg_post})
            yield _sse({"type": "done", "answer": reg_pre + quoted + reg_post, "sources": sources})
            return
    if calc is not None and calc.kind == "answer":
        # Model nhỏ bám lượt người dùng cuối hơn system prompt: đặt kết quả đã xác minh ở đây.
        calc_note = (
            "Bộ tính đã tính sẵn (đã xác minh, KHÔNG tự tính lại, KHÔNG làm tròn khác đi):\n"
            + calc.summary
            + "\nTrình bày công thức, số liệu đầu vào và kết quả đúng như trên; chỉ dùng thêm các giới hạn "
            "trích từ nguồn [n] nếu câu hỏi cần kết luận."
        )
        guidance = f"{guidance}\n\n{calc_note}" if guidance else calc_note
    messages = build_messages(llm_question, context_str, prior, guidance=guidance)

    yield _sse({"type": "status", "text": "💭 Đang tổng hợp câu trả lời…"})

    preface = device_ambiguity.ambiguity_preface(ambiguity) if ambiguity is not None else ""
    closing = device_ambiguity.ambiguity_closing(ambiguity) if ambiguity is not None else ""
    if preface:
        yield _sse({"type": "delta", "text": preface})

    info["model"] = get_settings().models.llm_chat
    started_at = time.monotonic()
    guard = CjkStreamGuard()
    stream = generator.stream_ollama(messages)
    try:
        for delta in stream:
            emit, stop = guard.feed(delta)
            if emit:
                yield _sse({"type": "delta", "text": emit})
            if stop:  # đuôi dịch tiếng Trung đã rõ: ngắt luồng Ollama, khỏi sinh tiếp
                break
    except Exception as e:
        yield _sse({"type": "error", "text": f"Lỗi LLM: {e}"})
        return
    finally:
        close = getattr(stream, "close", None)
        if close is not None:
            close()
    # Tầng 3: lọc CJK tất định trên văn bản cuối (sự kiện ``done`` thay phần đã stream).
    if strip_cjk(guard.raw).fixed:
        logger.warning("Câu trả lời lẫn CJK đã được lọc")
    if closing:
        yield _sse({"type": "delta", "text": closing})

    body = _finalize_text(guard.raw, context_str)
    calc_answer = calc is not None and calc.kind == "answer"
    _mark(info, "rag.llm", "bieu_mau" if calc_answer else "rag")
    if calc is None and REFUSAL_SENTENCE in body:
        groups = multi_document.group_by_document([r['payload']['file_stem'] for r in results])
        quoted = extractive.answer(
            retrieval_query, results, groups, allow_single=True, replaces_refusal=True
        )
        if quoted is not None:
            body = quoted
            _mark(info, "rag.refusal_extractive", "trich_nguyen_van")
    allowed_extra = req.message + "\n" + "\n".join(u for u, _ in prior)
    # Câu hỏi phương pháp (không đưa số liệu): công thức và hằng số trong lời giải không phải model tự tính.
    computed = (
        []
        if calc_answer or chat_calc.is_method_question(req.message)
        else number_check.arithmetic(body, context_str + "\n" + allowed_extra)
    )
    if computed:
        # Model tự tính dù prompt cấm (7B cộng 10,2 + ... + 10,1 thành 52): không đưa kết quả đó ra.
        # Chỉ bộ tính Decimal với công thức đã duyệt được tính; quản trị thấy công thức chờ duyệt.
        logger.warning("Câu trả lời có phép tính của model, số không có trong nguồn: %s", computed)
        _mark(info, "rag.arithmetic_blocked", "tu_choi")
        pending = (
            answer_router.pending_formula_answer(req.message, forced=True) if is_admin else None
        )
        yield _sse({"type": "done", "answer": pending or CALCULATION_GUIDE, "sources": []})
        return
    body, bad_numbers = _verify_numbers(
        body, messages, context_str, allowed_extra, annotate=not calc_answer
    )
    if plan is not None and ambiguity is None and not calc_answer:
        extra = _supplement_uncovered(retrieval_query, results, plan, body, started_at)
        if extra is not None:
            lines, used_context = extra
            bad = number_check.unsupported(lines, used_context + "\n" + allowed_extra)
            if bad:
                logger.warning("Số liệu chưa có trong nguồn: %s", bad)
                lines += (
                    "\n\n> Lưu ý: số liệu "
                    + "; ".join(f"«{b}»" for b in bad)
                    + " chưa tìm thấy trong các nguồn đã trích, cần đối chiếu trực tiếp với tài liệu."
                )
            body = body.rstrip() + "\n\n" + lines
            yield _sse({"type": "delta", "text": "\n\n" + lines})
    if not calc_answer and REFUSAL_SENTENCE not in body:
        added = _required_points(req.message, body, sources[: len(results)])
        if added:
            info["flags"]["required_points_added"] = True
            body = body.rstrip() + "\n\n" + added
            yield _sse({"type": "delta", "text": "\n\n" + added})
    if calc_answer and bad_numbers:
        # Model diễn đạt kết quả tính bằng số lạ: chỉ giữ kết quả do bộ tính tạo ra (đã xác minh).
        body = "Kết quả tính bằng công thức đã được phê duyệt:\n" + calc.summary
    else:
        body = citations.add_citations(body, sources, doc_titles.title_for)
    if calc_answer and calc.steps:
        # Công thức gốc, nguồn và phép thay số do bộ tính viết: không phụ thuộc model có nêu hay không.
        body = body.rstrip() + "\n\n" + calc.steps
        yield _sse({"type": "delta", "text": "\n\n" + calc.steps})
    if REFUSAL_SENTENCE in body:
        _mark(info, info["route"], "tu_choi")
        info["flags"]["refusal"] = True
    if bad_numbers:
        info["flags"]["unsupported_numbers"] = bad_numbers
    if reg_post:
        yield _sse({"type": "delta", "text": reg_post})
    answer = reg_pre + preface + body + closing + reg_post
    yield _sse({"type": "done", "answer": answer, "sources": sources})
