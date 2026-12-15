"""Đường tắt có được thắng phiếu không (spec mục 9): chỉ khi phép tính cơ bản đã dùng MỌI số trong câu.

``basic_calc`` không báo số nào đã dùng, nên đo bằng cách đổi từng số: số mà đổi đi câu trả lời vẫn y nguyên
là số bị bỏ qua.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from query.chat_calc import _DOC_CODE, _NUMBER_TOKEN

_LABEL = re.compile(
    r"(?:\bmục|\bđiều|phụ lục|\bbảng|\bhình|\bcấp(?:\s+chính\s+xác)?|\bsau|\btrong|\blúc|\bvào)\s*$",
    re.I,
)
_COUNT_AFTER = re.compile(r"\s*(?:lần|phút|giây|giờ|ngày|tháng|năm)\b", re.I)


def _skipped(text: str, start: int, end: int) -> bool:
    """Số chỉ nhãn (mục, bảng, "n lần", "sau n phút") không phải số liệu đo."""
    return bool(_LABEL.search(text[:start]) or _COUNT_AFTER.match(text, end))


def unused_numbers(
    question: str, answer_of: Callable[[str], str | None], expected: str
) -> list[str]:
    """Các số trong câu mà ``answer_of`` không dùng. ``expected``: câu trả lời thật của đường tắt.
    Rỗng khi không đo được: ``answer_of`` (không truy hồi) không ra đúng ``expected``, tức câu trả lời cần nguồn."""
    text = _DOC_CODE.sub(lambda m: " " * len(m.group()), question)
    base = answer_of(question)
    if base is None or base != expected:
        return []
    unused = []
    for m in _NUMBER_TOKEN.finditer(text):
        if _skipped(text, m.start(), m.end()):
            continue
        changed = question[: m.start()] + "9" + question[m.start() :]
        other = answer_of(changed)
        if other is not None and other == base:
            unused.append(m.group())
    return unused
