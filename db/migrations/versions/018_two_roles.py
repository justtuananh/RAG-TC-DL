"""Chỉ còn hai vai trò: người xem (viewer) và quản trị (admin).

Tài khoản kỹ thuật viên / người duyệt chuyển thành người xem; quản trị cấp lại quyền ở tab Quản trị.
Trên PostgreSQL enum ``user_role`` được dựng lại chỉ với hai giá trị, nên không ghi được vai trò cũ nữa.
Hạ cấp thêm lại hai giá trị vào enum nhưng không khôi phục vai trò cũ của từng tài khoản.

Revision ID: 018_two_roles
Revises: 017_registry
"""

from alembic import op

revision = "018_two_roles"
down_revision = "017_registry"
branch_labels = None
depends_on = None

_REMOVED = ("technician", "approver")


def _is_postgresql() -> bool:
    return op.get_bind().dialect.name == "postgresql"


def upgrade() -> None:
    op.execute("UPDATE app_user SET role = 'viewer' WHERE role IN ('technician', 'approver')")
    if not _is_postgresql():
        return
    op.execute("ALTER TYPE user_role RENAME TO user_role_old")
    op.execute("CREATE TYPE user_role AS ENUM ('viewer', 'admin')")
    op.execute("ALTER TABLE app_user ALTER COLUMN role TYPE user_role USING role::text::user_role")
    op.execute("DROP TYPE user_role_old")


def downgrade() -> None:
    if not _is_postgresql():
        return
    for value in _REMOVED:
        op.execute(f"ALTER TYPE user_role ADD VALUE IF NOT EXISTS '{value}'")
