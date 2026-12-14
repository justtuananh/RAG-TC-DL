"""Route chat: stream câu trả lời qua SSE."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from api.schemas import ChatRequest
from api.services.chat_stream import chat_stream_events
from auth import get_current_user
from db import get_db
from db.models import AppUser, UserRole

# Bắt buộc đăng nhập (auth.enabled=false thì get_current_user trả quản trị viên cục bộ).
router = APIRouter(dependencies=[Depends(get_current_user)])


@router.post("/api/chat/stream")
def chat_stream(
    req: ChatRequest,
    db: Session = Depends(get_db),
    user: AppUser = Depends(get_current_user),
):
    req.record_route(user.id)  # nhật ký định tuyến (routing.log)
    return StreamingResponse(
        chat_stream_events(req, db, is_admin=user.role == UserRole.ADMIN),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )
