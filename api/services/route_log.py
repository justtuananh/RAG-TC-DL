"""Nhật ký định tuyến (bảng ``chat_route_log``): thêm ``route``/``family``/``request_id`` vào sự kiện
``done`` và ghi một dòng cho mỗi câu. Ghi lỗi chỉ để lại cảnh báo: chat vẫn trả lời.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
import uuid
from collections.abc import Iterator
from dataclasses import asdict
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from core.settings_loader import get_settings
from db.models import ChatRouteLog

logger = logging.getLogger(__name__)

_PURGE_EVERY = timedelta(days=1)
_last_purge: datetime | None = None


def _session() -> Session:
    from db.session import SessionLocal

    return SessionLocal()


def _purge(session: Session) -> None:
    """Xóa dòng quá ``keep_days``, tối đa một lần mỗi ngày cho mỗi tiến trình."""
    global _last_purge
    now = datetime.utcnow()
    if _last_purge is not None and now - _last_purge < _PURGE_EVERY:
        return
    cutoff = now - timedelta(days=get_settings().routing.log.keep_days)
    session.query(ChatRouteLog).filter(ChatRouteLog.created_at < cutoff).delete()
    _last_purge = now


def write(session: Session, entry: dict) -> None:
    """Ghi một dòng; mọi lỗi được nuốt và ghi log."""
    try:
        _purge(session)
        session.add(ChatRouteLog(**entry))
        session.commit()
    except Exception as exc:  # noqa: BLE001 - nhật ký không được làm hỏng chat
        logger.warning("Không ghi được nhật ký định tuyến: %s", exc)
        session.rollback()


def _store(entry: dict) -> None:
    try:
        session = _session()
    except Exception as exc:  # noqa: BLE001 - không mở được DB: bỏ qua dòng này
        logger.warning("Không mở được DB để ghi nhật ký định tuyến: %s", exc)
        return
    with session:
        write(session, entry)


def recorded(events: Iterator[str], ctx, info: dict) -> Iterator[str]:
    """Bọc luồng SSE của một câu. ``info`` do chat_stream điền (route, family, meta, flags, model)."""
    cfg = get_settings().routing.log
    request_id = str(uuid.uuid4())
    started = time.monotonic()
    for event in events:
        data = json.loads(event[len("data: ") :])
        if data["type"] not in ("done", "error"):
            yield event
            continue
        failed = data["type"] == "error"
        if not failed:
            data.update(route=info["route"], family=info["family"], request_id=request_id)
            if "approved" in info["meta"]:  # bảng tri thức: giao diện phân biệt bản đã duyệt / nháp
                data["approved"] = info["meta"]["approved"]
            event = f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
        latency_ms = int((time.monotonic() - started) * 1000)
        try:
            yield event
        finally:  # ghi sau khi đã gửi: người dùng không phải chờ DB, ngắt kết nối vẫn ghi
            if cfg.enabled:
                _store(_entry(ctx, info, data, request_id, latency_ms, failed))


def _entry(ctx, info: dict, data: dict, request_id: str, latency_ms: int, failed: bool) -> dict:
    sources = data.get("sources") or info.get("sources") or []
    answer = data.get("answer", "")
    return {
        "request_id": request_id,
        "user_id": ctx.req.record_user,
        "mode": ctx.req.mode,
        "question": ctx.message if get_settings().routing.log.store_question else "",
        "route": "rag.error" if failed else info["route"],
        "family": "tu_choi" if failed else info["family"],
        "trace": [asdict(step) for step in ctx.trace],
        "doc_stems": sorted({s["file_stem"] for s in sources}),
        "facts": [
            {"id": i, "version": v}
            for i, v in zip(
                info["meta"].get("fact_ids", []), info["meta"].get("versions", []), strict=True
            )
        ],
        "scores": {"rerank": [s["rerank_score"] for s in sources]},
        "flags": {**info["flags"], **({"error": True} if failed else {})},
        "answer_sha256": "" if failed else hashlib.sha256(answer.encode()).hexdigest(),
        "latency_ms": latency_ms,
        "model": info.get("model", ""),
    }
