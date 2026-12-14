"""Duyệt bảng tri thức: phiên bản từng dòng, người sửa, lịch sử, duyệt cách hỏi và báo sai.

``kb_fact_history`` giữ bản cũ mỗi lần dòng đổi (không khóa ngoại: còn lại cả khi dòng bị gỡ);
``kb_report`` là lời «Báo sai» của người dùng, gắn với ``chat_route_log.request_id``.

Revision ID: 021_kb_review
Revises: 020_chat_route_log
"""

import sqlalchemy as sa
from alembic import op

revision = "021_kb_review"
down_revision = "020_chat_route_log"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("kb_fact", sa.Column("version", sa.Integer, nullable=False, server_default="1"))
    op.add_column("kb_fact", sa.Column("edited_by", sa.String(50), nullable=True))
    op.add_column(
        "kb_alias", sa.Column("status", sa.String(16), nullable=False, server_default="draft")
    )
    op.add_column("kb_alias", sa.Column("reviewed_by", sa.String(50), nullable=True))
    op.create_table(
        "kb_fact_history",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("fact_id", sa.String(32), nullable=False, index=True),
        sa.Column("procedure", sa.String(64), nullable=False),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("action", sa.String(24), nullable=False),
        sa.Column("actor", sa.String(50), nullable=False),
        sa.Column("snapshot", sa.JSON, nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_table(
        "kb_report",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("request_id", sa.String(36), nullable=False, index=True),
        sa.Column("note", sa.Text, nullable=False, server_default=""),
        sa.Column("reporter", sa.String(50), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("kb_report")
    op.drop_table("kb_fact_history")
    with op.batch_alter_table("kb_alias") as batch:
        batch.drop_column("reviewed_by")
        batch.drop_column("status")
    with op.batch_alter_table("kb_fact") as batch:
        batch.drop_column("edited_by")
        batch.drop_column("version")
