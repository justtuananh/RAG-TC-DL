"""Quyet-Small phân loại ý định câu hỏi (settings ``intent_model``).

Mô hình chỉ CHỌN một nhãn trong danh sách cố định và trả độ tin cậy; không sinh văn bản. Nó là lớp thêm:
thiếu gói ``quyet``, tải lỗi hay dự đoán lỗi đều trả ``None`` và chat chạy như khi chưa có mô hình.
Dùng hiện tại: câu hỏi về nội dung văn bản / tính toán không bị sổ đăng ký danh mục chặn lại.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from core.settings_loader import get_settings

logger = logging.getLogger(__name__)

_QUESTION = "intent"
_lock = threading.Lock()
_loaded: Any = None
_load_failed = False


@dataclass(frozen=True)
class Intent:
    label: str
    confidence: float


def _import_quyet():
    import quyet  # noqa: PLC0415 - gói tùy chọn, nặng (torch): chỉ nạp khi bật tính năng

    return quyet


def _load():
    """Mô hình đã nạp (một lần cho tiến trình); ``None`` nếu không nạp được."""
    global _loaded, _load_failed
    with _lock:
        if _loaded is not None or _load_failed:
            return _loaded
        try:
            _loaded = _import_quyet().load(get_settings().intent_model.model)
        except Exception as e:  # noqa: BLE001 - lớp thêm: thiếu gói/trọng số thì chat chạy như cũ
            _load_failed = True
            logger.warning("Không nạp được mô hình ý định Quyet, bỏ qua: %s", e)
        return _loaded


def reset() -> None:
    """Quên mô hình và kết quả đã lưu (test)."""
    global _loaded, _load_failed
    with _lock:
        _loaded, _load_failed = None, False
    _classify_cached.cache_clear()


def _questions() -> dict:
    cfg = get_settings().intent_model
    return {_QUESTION: {"type": "choice", "instructions": cfg.instructions, "criteria": cfg.labels}}


@lru_cache(maxsize=512)
def _classify_cached(question: str, previous_question: str) -> Intent | None:
    model = _load()
    if model is None:
        return None
    state = {"message": question}
    if previous_question:
        state = {"previous_question": previous_question, "message": question}
    try:
        with _lock:
            answer = model.predict(state, _questions())["answers"][_QUESTION]
        label, confidence = answer["choice"], float(answer["confidence"])
    except Exception as e:  # noqa: BLE001 - dự đoán lỗi thì coi như không có ý kiến
        logger.warning("Quyet dự đoán lỗi, bỏ qua: %s", e)
        return None
    if label not in get_settings().intent_model.labels:
        return None
    return Intent(label, confidence)


def classify(question: str, previous_question: str = "") -> Intent | None:
    """Loại câu hỏi và độ tin cậy; ``previous_question`` là câu hỏi liền trước khi đây là câu hỏi tiếp."""
    if not get_settings().intent_model.enabled:
        return None
    return _classify_cached(question, previous_question)


def bypasses_registry(intent: Intent | None) -> bool:
    """Câu hỏi nội dung văn bản / tính toán mà mô hình đủ chắc: không phải câu tra danh mục."""
    if intent is None:
        return False
    cfg = get_settings().intent_model
    return intent.label in cfg.bypass_registry and intent.confidence >= cfg.min_confidence
