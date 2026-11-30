"""Document-scoped quotations selected by one batched cross encoder."""

from __future__ import annotations

import logging
import re
import unicodedata
from collections.abc import Iterable
from itertools import zip_longest

from core.settings_loader import get_settings
from core.table_focus import focus_equipment_tables, verification_mode_summary
from query.multi_document import DocumentGroup, names_unknown_document
from reranking import reranker
from retrieval import doc_titles
from retrieval.normalize import semantic_query

logger = logging.getLogger(__name__)


# Dòng định nghĩa ký hiệu sau "trong đó": "$x$ là ...", "$x$ - ..." hoặc ký hiệu trần "ρ là ...".
_DEFINITION = re.compile(r'^(?:\$[^$]+\$|[^\s$|#*+-][^\s$|#]{0,11})\s*(?:là\b|[-–])')
_LIST_ITEM = re.compile(r'^(?:[-*+] |\d+[.)] )')
_LEAD_IN_MAX_ITEMS = 12
_LEAD_IN_MAX_PLAIN = 2


def _is_plain(block: str) -> bool:
    """Đoạn văn tiếp nối thường (không phải tiêu đề, mục liệt kê, bảng, chú thích hình/bảng)."""
    return not (
        block.startswith('#')
        or _LIST_ITEM.match(block)
        or re.match(r'^(?:Hình|Bảng)\s', block)
        or any(line.lstrip().startswith('|') for line in block.splitlines())
    )


def _plain_after(blocks: list[str], i: int) -> list[str]:
    out = []
    j = i + 1
    while j < len(blocks) and len(out) < _LEAD_IN_MAX_PLAIN and _is_plain(blocks[j]):
        out.append(blocks[j])
        if blocks[j].endswith(':'):
            break
        j += 1
    return out


def _lead_in_continuation(blocks: list[str], i: int) -> list[str]:
    """Nội dung mà câu dẫn kết thúc bằng ":" giới thiệu.

    Câu dẫn đứng một mình ("tuân theo dãy sau:", "gồm các nội dung sau:") không trả lời được
    câu hỏi: kéo theo danh sách liệt kê ngay sau (mục nào cũng kết thúc bằng ":" thì kéo cả
    đoạn tiếp nối của mục đó), hoặc tối đa hai đoạn văn tiếp nối."""
    if i + 1 >= len(blocks):
        return []
    if not _LIST_ITEM.match(blocks[i + 1]):
        return _plain_after(blocks, i)
    out: list[str] = []
    j = i + 1
    items = 0
    while j < len(blocks) and _LIST_ITEM.match(blocks[j]) and items < _LEAD_IN_MAX_ITEMS:
        out.append(blocks[j])
        items += 1
        extra = _plain_after(blocks, j) if blocks[j].endswith(':') else []
        out.extend(extra)
        j += 1 + len(extra)
    return out


def evidence_units(text: str) -> list[str]:
    """Keep paragraphs intact, tables/formulas with adjacent qualifications."""
    return [quote for _, quote in _evidence_pairs(text)]


def _evidence_pairs(text: str) -> list[tuple[str, str]]:
    """Rank compact units; retain adjacent qualifications in displayed quotations."""
    blocks = [b.strip() for b in re.split(r'\n\s*\n', text) if b.strip()]
    conditions = {}
    active_conditions = ''
    for i, block in enumerate(blocks):
        if block.startswith('#'):
            active_conditions = ''
        if re.search(r'\btrong các điều kiện sau\s*:', block, re.IGNORECASE):
            end = i + 1
            while end < len(blocks) and re.match(r'^[-*+] ', blocks[end]):
                end += 1
            if end > i + 1:
                active_conditions = '\n\n'.join(blocks[i:end])
        if active_conditions:
            conditions[i] = active_conditions
    tables = {}
    for i, block in enumerate(blocks):
        caption = re.match(r'^(?:#+\s*)?Bảng\s+(\d+)\b', block, re.IGNORECASE)
        if caption is None:
            continue
        for end in range(i + 1, min(i + 5, len(blocks))):
            if any(line.lstrip().startswith('|') for line in blocks[end].splitlines()):
                tables[caption.group(1)] = '\n\n'.join(blocks[i : end + 1])
                break
            if blocks[end].startswith('#'):
                break
    formulas = {}
    for i, block in enumerate(blocks):
        is_formula = block.startswith('$$') or (
            '$' in block
            and ('=' in block or r'\frac' in block)
            and (block.startswith('$') or block.startswith('|'))
        )
        if not is_formula:
            continue
        start = i - 1 if i > 0 and blocks[i - 1].endswith(':') else i
        end = i + 1
        if end < len(blocks) and re.match(r'^trong đó\b', blocks[end], re.IGNORECASE):
            end += 1
            while end < len(blocks) and _DEFINITION.match(blocks[end]):
                end += 1
        for index in range(start, end):
            formulas[index] = '\n\n'.join(blocks[start:end])
    units = []
    seen = set()
    table_limit = get_settings().llm.multi_document.evidence_table_chars
    for i, block in enumerate(blocks):
        if block.startswith('#') and '\n' not in block:
            continue
        row_units = _table_row_units(block) if len(block) > table_limit else []
        if row_units:
            # Bảng dài (bộ hỏi đáp, danh mục): trích đúng dòng khớp, không đổ cả bảng.
            for unit in row_units:
                if unit not in seen:
                    units.append((unit, unit))
                    seen.add(unit)
            continue
        if i in formulas:
            block = formulas[i]
        elif any(line.lstrip().startswith('|') for line in block.splitlines()):
            start = max(0, i - 1)
            if start > 0 and re.match(r'^(?:#+\s*|Bảng\s)', blocks[start]):
                start -= 1
            block = '\n\n'.join(blocks[start : i + 2])
        elif blocks[i].endswith(':'):
            follow = _lead_in_continuation(blocks, i)
            if follow:
                block = '\n\n'.join([block, *follow])
        ranking_text = block
        if re.match(r'^(?:[-*+] |\d+[.)] )', blocks[i]):
            intro = i - 1
            while intro >= 0 and re.match(r'^(?:[-*+] |\d+[.)] )', blocks[intro]):
                intro -= 1
            if intro >= 0 and blocks[intro].endswith(':'):
                block = blocks[intro] + '\n\n' + block
        if i + 1 < len(blocks) and re.match(r'^CHÚ THÍCH\b', blocks[i + 1], re.IGNORECASE):
            if blocks[i + 1] not in block:
                block += '\n\n' + blocks[i + 1]
        if i in conditions and conditions[i] not in block:
            block = conditions[i] + '\n\n' + block
        for number in re.findall(r'\bBảng\s+(\d+)\b', ranking_text, re.IGNORECASE):
            table = tables.get(number)
            if table and table not in block:
                block += '\n\n' + table
        mode_summary = verification_mode_summary(block)
        if mode_summary:
            block = mode_summary + '\n\n' + block
        if ranking_text not in seen:
            units.append((ranking_text, block))
            seen.add(ranking_text)
    return units


_TABLE_SEPARATOR = re.compile(r'^\|\s*:?-{3,}')


def _table_row_units(block: str) -> list[str]:
    """Each row of a pure Markdown table with its header rows and continuation rows.

    A continuation row (first cell empty) belongs to the item above it. Returns ``[]``
    when the block is not a table with a header, so the caller keeps the block whole."""
    lines = block.split('\n')
    if (
        len(lines) < 3
        or not _TABLE_SEPARATOR.match(lines[1])
        or not all(line.lstrip().startswith('|') for line in lines)
    ):
        return []
    header = '\n'.join(lines[:2])
    items: list[list[str]] = []
    for row in lines[2:]:
        first_cell = row.strip().strip('|').split('|', 1)[0].strip()
        if items and not first_cell:
            items[-1].append(row)
        else:
            items.append([row])
    return [header + '\n' + '\n'.join(item) for item in items]


def _terms(text: str) -> list[str]:
    return re.findall(r'\w+', unicodedata.normalize('NFC', text).casefold())


def is_grounded(
    question: str,
    quoted: str,
    corpus: list[str],
    *,
    min_coverage: float,
    absent_coverage: float,
    stop_words: Iterable[str] = (),
) -> bool:
    """Quotations may stand in for an answer only if they are about what was asked.

    False when the question cites a document code that no source mentions, when too few of its
    keywords occur in the quotation (labels/titles included), or when a keyword is missing from
    every retrieved source (the asked object is not in the corpus) and coverage is not near total."""
    if names_unknown_document(question, corpus):
        return False
    stop = {w.casefold() for w in stop_words}
    keys = {w for w in _terms(question) if w not in stop}
    if not keys:
        return True
    quoted_terms = set(_terms(quoted))
    fused_quote = ''.join(_terms(quoted))
    corpus_terms = set(_terms('\n'.join(corpus)))
    fused_corpus = ''.join(_terms('\n'.join(corpus)))
    covered = {w for w in keys if w in quoted_terms or w in fused_quote}
    coverage = len(covered) / len(keys)
    if coverage < min_coverage:
        return False
    absent = [w for w in keys if w not in corpus_terms and w not in fused_corpus]
    return not (absent and coverage < absent_coverage)


def answer(
    question: str,
    results: list[dict],
    groups: list[DocumentGroup],
    *,
    allow_single: bool = False,
    replaces_refusal: bool = False,
) -> str | None:
    """Return source-bound quotes, or None to retain generation fallback.

    Quotes that are not grounded in the question (see ``is_grounded``) are dropped, so the
    generation step (and its refusal) stays authoritative; ``replaces_refusal`` applies the stricter bar."""
    quoted = _quotes(question, results, groups, allow_single=allow_single)
    if quoted is None:
        return None
    cfg = get_settings().llm.multi_document
    corpus = [f"{doc_titles.title_for(g.stem) or ''} {g.stem}" for g in groups]
    for hit in results:
        corpus.append(hit['payload'].get('text', ''))
        if hit.get('parent_payload'):
            corpus.append(hit['parent_payload'].get('text', ''))
    grounded = is_grounded(
        question,
        quoted,
        corpus,
        min_coverage=cfg.grounding_min_coverage_refusal
        if replaces_refusal
        else cfg.grounding_min_coverage,
        absent_coverage=cfg.grounding_absent_term_coverage,
        stop_words=cfg.grounding_stop_words,
    )
    if not grounded:
        logger.info('Quotation not grounded in the question; keeping generation path')
        return None
    return quoted


def _quotes(
    question: str, results: list[dict], groups: list[DocumentGroup], *, allow_single: bool = False
) -> str | None:
    cfg = get_settings().llm.multi_document
    if not cfg.extractive_enabled or not groups or (len(groups) < 2 and not allow_single):
        return None
    pools = []
    for group in groups:
        sources = []
        for pos in group.positions:
            hit = results[pos]
            parent = hit.get('parent_payload') or hit['payload']
            units = _evidence_pairs(parent['text'])
            anchors = hit.get('anchor_texts') or [hit['payload']['text']]
            # Đơn vị chứa đoạn con khớp tốt hơn (anchor đứng trước theo thứ hạng) được xét trước;
            # mục dài khớp gần hết đoạn con nên chỉ "có khớp hay không" thì bị cắt theo thứ tự văn bản.
            units.sort(
                key=lambda unit: next(
                    (
                        rank
                        for rank, anchor in enumerate(anchors)
                        if anchor.strip() and anchor[:80] in unit[0]
                    ),
                    len(anchors),
                )
            )
            sources.append(
                [
                    (group.stem, pos, quote, ranking_text)
                    for ranking_text, quote in units[: cfg.evidence_candidates_per_source]
                ]
            )
        pools.append([item for row in zip_longest(*sources) for item in row if item is not None])
    candidates = [item for row in zip_longest(*pools) for item in row if item is not None]
    candidates = candidates[: cfg.evidence_max_candidates]
    if not candidates:
        return None
    titles = {group.stem: doc_titles.title_for(group.stem) for group in groups}
    documents = [
        (f'{titles[stem]}\n' if titles.get(stem) else '')
        + f"{stem} — {results[pos]['payload']['section_path']}\n{focus_equipment_tables(text, question)}"
        for stem, pos, _, text in candidates
    ]
    try:
        scores = reranker.score_documents(semantic_query(question), documents)
        if len(scores) != len(candidates):
            raise ValueError('Incomplete evidence scores')
    except Exception:
        logger.warning('Evidence ranking unavailable; using generation fallback', exc_info=True)
        return None
    entries = []
    supported = 0
    for group in groups:
        ranked = sorted(
            [
                (score, pos, text)
                for (stem, pos, text, _), score in zip(candidates, scores, strict=True)
                if stem == group.stem
            ],
            reverse=True,
        )
        if not ranked:
            entries.append(f'- **{group.stem}**: Chưa tìm thấy đủ bằng chứng để trả lời.')
            continue
        floor = max(cfg.evidence_min_score, ranked[0][0] * cfg.evidence_relative_floor)
        chosen: list[tuple[int, str]] = []
        for score, pos, text in ranked:
            if score < floor or any(text in previous for _, previous in chosen):
                continue
            chosen.append((pos, text))
            if len(chosen) >= cfg.evidence_per_document:
                break
        if not chosen:
            entries.append(f'- **{group.stem}**: Chưa tìm thấy đủ bằng chứng để trả lời.')
            continue
        supported += 1
        title = doc_titles.title_for(group.stem)
        number = re.search(r'\d+\.\d+', group.stem)
        series = 'QTHC' if re.match(r'QTHC_', group.stem) else 'QTKĐ'
        label = f"{series} {number.group()} ({title})" if number else title or group.stem
        quotes = '\n\n'.join(f'{text} [{pos + 1}]' for pos, text in chosen)
        entries.append(f'- **{label}**:\n\n{quotes}')
    return '\n\n'.join(entries) if supported else None


def reference_answer(results: list[dict]) -> str | None:
    """Exact structural matches need no model to rediscover the selected heading."""
    if not results or not all(r.get('reference_match') for r in results):
        return None
    entries = []
    for index, result in enumerate(results, 1):
        payload = result['payload']
        entries.append(f"- **{payload['file_stem']}**:\n\n{payload['text']} [{index}]")
    return '\n\n'.join(entries)
