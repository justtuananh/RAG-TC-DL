"""Ý bắt buộc: câu trả lời thiếu một cụm mà nguồn nó trích có nêu thì bổ sung nguyên văn câu của nguồn.

Luật nằm trong ``llm.required_points`` của settings: ``question_pattern`` (câu hỏi thuộc loại nào),
``section_pattern`` (mục nguồn nào), ``phrase_patterns`` (cụm phải có). Không sinh chữ mới: chỉ trích.
"""

from __future__ import annotations

import re

_CITED = re.compile(r"\[(\d+)\]")


def missing(
    question: str, answer: str, sources: list[tuple[str, str]], rules: list
) -> list[tuple[str, int]]:
    """(câu nguyên văn, số nguồn) cần nối vào ``answer``. ``sources``: (tên mục, nội dung) theo thứ tự [1..n].

    Chỉ lấy từ nguồn câu trả lời đã trích (không trích [n] nào thì nguồn đầu): nguồn khác có thể là tài
    liệu khác."""
    cited = sorted({int(n) for n in _CITED.findall(answer)} or {1})
    found: list[tuple[str, int]] = []
    for rule in rules:
        if not re.search(rule.question_pattern, question, re.IGNORECASE):
            continue
        for phrase in rule.phrase_patterns:
            if re.search(phrase, answer, re.IGNORECASE):
                continue
            hit = _first(phrase, rule.section_pattern, sources, cited)
            if hit and hit not in found:
                found.append(hit)
    return found


def _first(
    phrase: str, section_pattern: str, sources: list[tuple[str, str]], cited: list[int]
) -> tuple[str, int] | None:
    """Dòng đầu tiên chứa ``phrase`` trong các nguồn đã trích thuộc mục khớp ``section_pattern``."""
    for n in cited:
        if not 1 <= n <= len(sources):
            continue
        section, text = sources[n - 1]
        if not re.search(section_pattern, section, re.IGNORECASE):
            continue
        for line in text.splitlines():
            if re.search(phrase, line, re.IGNORECASE):
                return line.strip().lstrip("-* ").strip(), n
    return None
