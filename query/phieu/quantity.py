"""Đại lượng được hỏi có khớp đại lượng mà phép tính trả ra không (hàm thuần).

Model có thể chọn một phép "trông giống" (hiệu, trung bình...) cho một đại lượng có tên riêng và công thức riêng
("độ hồi trễ", "độ đồng đều nhiệt độ", "sai số hồi sai"). Các số đều có thật trong câu nên bảy luật kiểm số không bắt
được. Ở đây đọc tên đại lượng người hỏi muốn tính từ chính câu hỏi và đối chiếu với tên mà phép đó khai (``Op.answers``).
"""

from __future__ import annotations

import re
import unicodedata

from query.phieu.catalog import Op

# Mệnh đề hỏi: "tính X", "xác định X", hoặc "X là bao nhiêu".
_VERB = re.compile(
    r"\b(?:tính|xác định|tìm|cho biết|đánh giá)\s+(?:lại\s+)?(?:giá trị\s+)?(?P<q>[^,.;:?!\n]+)",
    re.I,
)
_VALUE_QUESTION = re.compile(
    r"(?P<q>\b(?:độ|sai số|số hiệu chính|hệ số)\s[^,.;:?!\n]*?)\s+(?:là|bằng)\s+bao nhiêu", re.I
)
_TAIL = re.compile(
    r"\s+(?:của|cho|theo|khi|biết|nếu|với|tại|ở|trong|từ|sau|trên|dưới|bằng|là|nếu|giữa|biết rằng)\b.*$",
    re.I,
)
# Tên đại lượng có công thức riêng trong các QTKĐ mà danh mục phép cơ bản không tính được.
_NAMED = re.compile(
    r"hồi sai|hồi trễ|đồng đều|lệch chuẩn|lặp lại|tái lập|ổn định|biến động|phân giải|tuyến tính"
    r"|không đảm bảo|ngẫu nhiên|hệ thống|hiệu chính|độ đúng",
    re.I,
)
# "độ ẩm", "độ nhớt"...: "độ" chỉ là một phần tên đại lượng vật lý, không phải đại lượng suy ra từ phép tính.
_PHYSICAL = re.compile(
    r"độ\s+(?:ẩm|nhớt|cao|sâu|dày|dài|rộng|võng|cứng|nhám|bền|tinh khiết|dẫn|nghiêng|đục)", re.I
)


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text).lower().strip()


def _words(text: str) -> set[str]:
    return set(re.findall(r"[^\W\d_]+", _norm(text)))


def _formula_words(op: Op) -> set[str]:
    record = op.formula["proposal"]
    return _words(record["title"]) | _words(
        " ".join(v.get("label", "") for v in record["variables"])
    )


def asked(question: str) -> list[str]:
    """Các cụm đại lượng người hỏi muốn tính (chữ thường, đã cắt phần "của/khi/với...")."""
    text = _norm(question)
    found = []
    for pattern in (_VERB, _VALUE_QUESTION):
        for m in pattern.finditer(text):
            phrase = _TAIL.sub("", m.group("q")).strip()
            if phrase:
                found.append(phrase)
    return found


def mismatch(question: str, op: Op) -> str | None:
    """Cụm đại lượng được hỏi mà ``op`` không tính ra, hoặc ``None`` nếu mọi cụm đều khớp / không đọc được."""
    for phrase in asked(question):
        if op.formula is not None and _words(phrase) <= _formula_words(op):
            continue  # đại lượng được hỏi nằm trong tên / nhãn biến của chính công thức
        if any(re.match(pattern, phrase) for pattern in op.answers) and not _NAMED.search(phrase):
            continue
        if _NAMED.search(phrase):
            return phrase
        if phrase.startswith("độ ") and not _PHYSICAL.match(phrase):
            return phrase
    return None
