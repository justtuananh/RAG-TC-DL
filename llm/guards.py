"""Guard hành vi lookup-only: chặn yêu cầu tính toán và cắt sau câu từ chối.

Hệ là tra cứu thuần, không tính toán; các guard ở đây chạy tất định trước khi gọi
LLM nên hành vi không phụ thuộc model.
"""

from __future__ import annotations

import re

# Câu từ chối chuẩn (khớp SYSTEM_TMPL quy tắc 5 + scoring.answer_scoring.REFUSAL_CORE).
REFUSAL_SENTENCE = "Không tìm thấy thông tin này trong các tài liệu QTKĐ được cung cấp."

# Chat không tự tính: yêu cầu tính chuyển sang form tính bằng công thức đã được người
# duyệt phê duyệt (formula_registry), nơi đơn vị và điều kiện áp dụng được kiểm tra.
CALCULATION_GUIDE = (
    "Để tính từ số liệu, mở **Tài liệu → chọn tài liệu → Công thức và phê duyệt**, "
    "chọn bộ tính đã được phê duyệt rồi nhập số liệu và xác nhận điều kiện áp dụng. "
    "Công thức chưa được duyệt cần hoàn tất bước rà soát trước khi tính."
)

# Chế độ Tính toán mà không công thức đã duyệt nào khớp: nói rõ, không trả lời bằng nội dung tài liệu.
CALC_MODE_NO_FORMULA = (
    "Chưa có công thức **đã duyệt** khớp câu hỏi này nên chưa tính được. "
    "Hãy nêu đại lượng cần tính và số liệu kèm ký hiệu, ví dụ: *δmax = 0,2 %; δmin = 0,1 %. Tính γ*. "
    "Công thức chưa được duyệt cần quản trị viên hoàn tất bước rà soát trong "
    "**Tài liệu → chọn tài liệu → Công thức và phê duyệt** trước khi tính."
)

# Yêu cầu TÍNH TOÁN tường minh với số liệu cho sẵn - hệ là lookup-only nên từ
# chối TẤT ĐỊNH trước khi gọi LLM (đo Q126: 7b lúc từ chối lúc thay số tính
# Δ=2 bar tuỳ phương sai prompt; quy tắc 5 không đủ chắc). Mẫu giữ HẸP:
#   - mệnh lệnh "tính giúp/hộ/dùm/thử/xem ..."  HOẶC
#   - có chữ "tính" đi cùng dữ kiện gán giá trị "X = <số>".
# "Công thức tính sai số?" / "Cách tính ĐKĐBĐ?" là TRA CỨU hợp lệ - không khớp.
_CALC_IMPERATIVE_RE = re.compile(r"\btính\s+(giúp|hộ|dùm|thử|xem)\b", re.IGNORECASE)
# "đặc tính" (đặc tính đo lường của chuẩn) là danh từ, không phải động từ "tính".
_CALC_WITH_VALUES_RE = re.compile(r"(?<!đặc )\btính\b", re.IGNORECASE)
_ASSIGNED_VALUE_RE = re.compile(r"=\s*\d")

# "Tính ..." đi cùng NHIỀU số liệu cho sẵn nhưng không có dấu "=" ("... 60 s, 12 cSt, 10 cSt. Tính ...").
# Số hiệu QTKĐ (1.159, 1.062:2016), năm và số lần đo đơn lẻ là tham chiếu tra cứu nên không đếm:
# chỉ khi còn từ hai số trở lên mới coi là bài toán có dữ kiện.
_BARE_CALC_VERB_RE = re.compile(
    r"(?<!công thức )(?<!cách )(?<!các bước )(?<!đặc )\btính\b", re.IGNORECASE
)
_DOCUMENT_CODE_RE = re.compile(r"\b\d\.\d{3}(?:\s*:\s*\d{4})?|:\s*\d{4}\b")
_VALUE_RE = re.compile(r"(?<![\d.,])\d+(?:[.,]\d+)?(?![\d])")
_MIN_GIVEN_VALUES = 2


def _has_given_values(query: str) -> bool:
    without_codes = _DOCUMENT_CODE_RE.sub(" ", query)
    return len(_VALUE_RE.findall(without_codes)) >= _MIN_GIVEN_VALUES


def is_calculation_request(query: str) -> bool:
    """True nếu câu hỏi là yêu cầu tính toán với số liệu cho sẵn (ngoài phạm vi
    lookup-only). ui.gradio_app và api chặn trước khi retrieve; answer_eval mirror cùng hàm."""
    if _CALC_IMPERATIVE_RE.search(query):
        return True
    if _CALC_WITH_VALUES_RE.search(query) and _ASSIGNED_VALUE_RE.search(query):
        return True
    return bool(_BARE_CALC_VERB_RE.search(query) and _has_given_values(query))


def enforce_refusal_stop(text: str) -> str:
    """Nếu câu trả lời chứa câu từ chối chuẩn → cắt MỌI THỨ sau câu đó.

    Đo trên 7b (Q126): model chịu ghi câu từ chối cho yêu cầu tính toán rồi…
    vẫn thay số tính tiếp (Δ=2 bar) - vi phạm lookup-only. Nhồi thêm prompt
    ("DỪNG LẠI") làm hành vi từ chối dao động ở câu khác (Q121/Q126 đổi chiều);
    cắt tất định sau câu chuẩn thì không có phương sai. Văn bản không chứa câu
    từ chối → trả nguyên vẹn.
    """
    idx = text.find(REFUSAL_SENTENCE)
    if idx < 0:
        return text
    return text[: idx + len(REFUSAL_SENTENCE)]
