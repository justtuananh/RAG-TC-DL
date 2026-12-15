"""Model pydantic cho request body của các route HTTP."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, PrivateAttr


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str
    # Phiếu tính đang chờ số liệu (``done.phieu_cho`` của lượt trước); máy chủ kiểm lại, không tin.
    phieu: dict | None = None


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []
    # "calc": người dùng bật nút Tính toán, câu hỏi chỉ đi qua bộ tính (không trả lời bằng tài liệu).
    mode: Literal["auto", "calc"] = "auto"
    # Chỉ máy chủ đặt (client không gửi được): câu này được ghi nhật ký định tuyến, của tài khoản nào.
    _recorded: bool = PrivateAttr(default=False)
    _record_user: int | None = PrivateAttr(default=None)

    def record_route(self, user_id: int | None) -> None:
        self._recorded, self._record_user = True, user_id

    @property
    def recorded(self) -> bool:
        return self._recorded

    @property
    def record_user(self) -> int | None:
        return self._record_user


class RenameRequest(BaseModel):
    name: str


class LoginRequest(BaseModel):
    username: str
    password: str
