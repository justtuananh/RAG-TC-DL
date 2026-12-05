"""Quyet-Small đã fine-tune phân loại câu hỏi hai tầng (settings ``intent_model``).

Tầng 1 là nhóm dữ liệu câu hỏi cần tra, tầng 2 là dạng câu hỏi trong nhóm đó. Mô hình chỉ CHỌN nhãn trong danh
sách cố định và trả độ tin cậy; không sinh văn bản. Nó là lớp thêm: thiếu gói ``quyet``, thiếu thư mục mô hình hay
dự đoán lỗi đều trả ``None`` và chat chạy như khi chưa có mô hình.
``state`` và ``questions`` là đầu vào DUY NHẤT của mô hình: ``intent_training`` huấn luyện đúng trên chúng.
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

GROUP_QUESTION = "nhom"
_TYPE_PREFIX = "loai:"
_lock = threading.Lock()
_loaded: Any = None
_load_failed = False


@dataclass(frozen=True)
class Intent:
    group: str
    confidence: float
    type: str | None = None  # dạng câu hỏi trong nhóm; None khi nhóm không có tầng 2
    type_confidence: float = 0.0


def type_question(group: str) -> str:
    """Mã câu hỏi tầng 2 của một nhóm."""
    return _TYPE_PREFIX + group


def state(question: str, previous_question: str = "") -> dict[str, str]:
    """Trạng thái đưa vào mô hình; ``previous_question`` là câu hỏi liền trước khi đây là câu hỏi tiếp."""
    if previous_question:
        return {"previous_question": previous_question, "message": question}
    return {"message": question}


def questions() -> dict[str, dict]:
    """Các câu hỏi phân loại (định dạng Quyet): nhóm, rồi dạng câu hỏi của từng nhóm có tầng 2."""
    cfg = get_settings().intent_model

    def choice(q) -> dict:
        return {"type": "choice", "instructions": q.instructions, "criteria": dict(q.labels)}

    return {GROUP_QUESTION: choice(cfg.group)} | {
        type_question(g): choice(q) for g, q in cfg.types.items()
    }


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
            _loaded = _import_quyet().load(str(get_settings().paths.intent_model_dir))
        except Exception as e:  # noqa: BLE001 - lớp thêm: thiếu gói/trọng số thì chat chạy như cũ
            _load_failed = True
            logger.warning("Không nạp được mô hình phân loại câu hỏi Quyet, bỏ qua: %s", e)
        return _loaded


def preload() -> threading.Thread | None:
    """Nạp mô hình ở luồng nền lúc API khởi động: câu hỏi đầu tiên không phải chờ ~20 giây nạp trọng số."""
    if not get_settings().intent_model.enabled:
        return None
    thread = threading.Thread(target=_load, name="quyet-preload", daemon=True)
    thread.start()
    return thread


def reset() -> None:
    """Quên mô hình và kết quả đã lưu (test)."""
    global _loaded, _load_failed
    with _lock:
        _loaded, _load_failed = None, False
    _classify_cached.cache_clear()


def intent_from_answers(answers: dict) -> Intent | None:
    """Kết quả ``predict`` của Quyet → ``Intent`` (nhóm lạ thì ``None``)."""
    group = answers[GROUP_QUESTION]
    cfg = get_settings().intent_model
    if group["choice"] not in cfg.group.labels:
        return None
    sub = answers.get(type_question(group["choice"]))
    if sub is None:
        return Intent(group["choice"], float(group["confidence"]))
    return Intent(
        group["choice"], float(group["confidence"]), sub["choice"], float(sub["confidence"])
    )


@lru_cache(maxsize=512)
def _classify_cached(question: str, previous_question: str) -> Intent | None:
    model = _load()
    if model is None:
        return None
    try:
        with _lock:
            answers = model.predict(state(question, previous_question), questions())["answers"]
        return intent_from_answers(answers)
    except Exception as e:  # noqa: BLE001 - dự đoán lỗi thì coi như không có ý kiến
        logger.warning("Quyet dự đoán lỗi, bỏ qua: %s", e)
        return None


def classify(question: str, previous_question: str = "") -> Intent | None:
    """Nhóm + dạng câu hỏi kèm độ tin cậy, hoặc ``None`` khi tắt / không có mô hình."""
    if not get_settings().intent_model.enabled:
        return None
    return _classify_cached(question, previous_question)


def bypasses_registry(intent: Intent | None) -> bool:
    """Câu hỏi nội dung văn bản / tính toán mà mô hình đủ chắc: không phải câu tra danh mục."""
    if intent is None:
        return False
    cfg = get_settings().intent_model
    return intent.group in cfg.bypass_registry and intent.confidence >= cfg.min_confidence
