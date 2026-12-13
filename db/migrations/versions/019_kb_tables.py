"""Bảng tri thức đã duyệt: ``kb_source``, ``kb_fact``, ``kb_lookup``, ``kb_alias``, ``kb_test``.

Câu hỏi thường gặp được trả lời bằng câu mẫu đã duyệt trước RAG (query/kb_answer.py). Trạng thái lưu dạng
chuỗi (draft/review/approved/returned). Xoá nguồn của một quy trình thì xoá mọi dòng của nó.

Revision ID: 019_kb_tables
Revises: 018_two_roles
"""

import sqlalchemy as sa
from alembic import op

revision = "019_kb_tables"
down_revision = "018_two_roles"
branch_labels = None
depends_on = None


def _procedure_fk() -> sa.Column:
    return sa.Column(
        "procedure",
        sa.String(64),
        sa.ForeignKey("kb_source.procedure", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )


def upgrade() -> None:
    op.create_table(
        "kb_source",
        sa.Column("procedure", sa.String(64), primary_key=True),
        sa.Column("file_stem", sa.String(255), nullable=False),
        sa.Column("doc_hash", sa.String(64), nullable=False),
        sa.Column("source_file", sa.String(255), nullable=True),
        sa.Column("imported_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_table(
        "kb_fact",
        sa.Column("fact_id", sa.String(32), primary_key=True),
        _procedure_fk(),
        sa.Column("ord", sa.Integer, nullable=False, server_default="0"),
        sa.Column("procedure_label", sa.String(255), nullable=False, server_default=""),
        sa.Column("param", sa.Text, nullable=False),
        sa.Column("condition_text", sa.Text, nullable=False, server_default=""),
        sa.Column("value_text", sa.Text, nullable=False, server_default=""),
        sa.Column("answer_tpl", sa.Text, nullable=False),
        sa.Column("source_ref", sa.Text, nullable=False, server_default=""),
        sa.Column("quote", sa.Text, nullable=False, server_default=""),
        sa.Column("status", sa.String(16), nullable=False, server_default="draft"),
        sa.Column("review_note", sa.Text, nullable=False, server_default=""),
        sa.Column("structure", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("reviewed_by", sa.String(50), nullable=True),
        sa.Column("reviewed_at", sa.DateTime, nullable=True),
    )
    op.create_table(
        "kb_lookup",
        sa.Column("id", sa.Integer, primary_key=True),
        _procedure_fk(),
        sa.Column("ord", sa.Integer, nullable=False, server_default="0"),
        sa.Column("table_name", sa.String(64), nullable=False),
        sa.Column("fact_id", sa.String(32), nullable=False),
        sa.Column("dims", sa.JSON, nullable=False),
        sa.Column("value", sa.Float, nullable=False),
        sa.Column("unit", sa.String(32), nullable=False, server_default=""),
        sa.Column("source_cell", sa.Text, nullable=False, server_default=""),
    )
    op.create_table(
        "kb_alias",
        sa.Column("id", sa.Integer, primary_key=True),
        _procedure_fk(),
        sa.Column("ord", sa.Integer, nullable=False, server_default="0"),
        sa.Column("phrase", sa.Text, nullable=False),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("target", sa.String(64), nullable=False),
    )
    op.create_table(
        "kb_test",
        sa.Column("id", sa.Integer, primary_key=True),
        _procedure_fk(),
        sa.Column("tt", sa.Integer, nullable=False),
        sa.Column("question", sa.Text, nullable=False),
        sa.Column("behavior", sa.Text, nullable=False, server_default=""),
        sa.Column("answer", sa.Text, nullable=False, server_default=""),
        sa.Column("codes", sa.Text, nullable=False, server_default=""),
        sa.Column("note", sa.Text, nullable=False, server_default=""),
    )


def downgrade() -> None:
    for table in ("kb_test", "kb_alias", "kb_lookup", "kb_fact", "kb_source"):
        op.drop_table(table)
