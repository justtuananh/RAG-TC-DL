"""Nhật ký định tuyến câu hỏi chat: ``chat_route_log``.

Mỗi câu một dòng: đi nhánh nào, các handler đã xét, tài liệu và điểm nguồn, cờ kiểm tra. Câu hỏi nguyên
văn lưu theo ``routing.log.store_question``; dòng quá ``routing.log.keep_days`` bị xóa.

Revision ID: 020_chat_route_log
Revises: 019_kb_tables
"""

import sqlalchemy as sa
from alembic import op

revision = "020_chat_route_log"
down_revision = "019_kb_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "chat_route_log",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("request_id", sa.String(36), nullable=False, index=True),
        sa.Column("created_at", sa.DateTime, nullable=False, index=True, server_default=sa.func.now()),
        sa.Column("user_id", sa.Integer, nullable=True),
        sa.Column("mode", sa.String(8), nullable=False, server_default="auto"),
        sa.Column("question", sa.Text, nullable=False, server_default=""),
        sa.Column("route", sa.String(40), nullable=False, server_default=""),
        sa.Column("family", sa.String(24), nullable=False, server_default=""),
        sa.Column("trace", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("doc_stems", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("facts", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("scores", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("flags", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("answer_sha256", sa.String(64), nullable=False, server_default=""),
        sa.Column("latency_ms", sa.Integer, nullable=False, server_default="0"),
        sa.Column("model", sa.String(80), nullable=False, server_default=""),
    )


def downgrade() -> None:
    op.drop_table("chat_route_log")
