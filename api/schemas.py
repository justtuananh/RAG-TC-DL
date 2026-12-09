"""Model pydantic cho request body của các route HTTP."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []
    # "calc": người dùng bật nút Tính toán, câu hỏi chỉ đi qua bộ tính (không trả lời bằng tài liệu).
    mode: Literal["auto", "calc"] = "auto"


class RenameRequest(BaseModel):
    name: str


class LoginRequest(BaseModel):
    username: str
    password: str
