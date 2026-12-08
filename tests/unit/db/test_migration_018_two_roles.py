"""Migration 018: tài khoản kỹ thuật viên / người duyệt thành người xem; quản trị giữ nguyên."""

from __future__ import annotations

from alembic import command
from sqlalchemy import create_engine, text

from core import settings_loader
from scripts.migrate import _config


def _run(url: str, action, target: str) -> None:
    config = _config()
    config.set_main_option("sqlalchemy.url", url)
    action(config, target)


def test_removed_roles_become_viewer(monkeypatch, tmp_path):
    url = f"sqlite:///{tmp_path / 'qtkd_018.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    settings_loader.reset_settings()
    _run(url, command.upgrade, "017_registry")

    engine = create_engine(url)
    try:
        with engine.begin() as conn:
            for name, role in [
                ("a", "admin"),
                ("t", "technician"),
                ("p", "approver"),
                ("v", "viewer"),
            ]:
                conn.execute(
                    text(
                        "INSERT INTO app_user (username, password_hash, role, is_active, created_at) "
                        "VALUES (:u, 'x', :r, 1, CURRENT_TIMESTAMP)"
                    ),
                    {"u": name, "r": role},
                )

        _run(url, command.upgrade, "018_two_roles")

        with engine.connect() as conn:
            roles = dict(conn.execute(text("SELECT username, role FROM app_user")).all())
        assert roles == {"a": "admin", "t": "viewer", "p": "viewer", "v": "viewer"}

        _run(url, command.downgrade, "017_registry")
    finally:
        engine.dispose()
