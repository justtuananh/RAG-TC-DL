"""Migration 020: bảng ``chat_route_log`` lên/xuống trên SQLite sạch, khớp model - không cần Docker."""

from __future__ import annotations

from alembic import command
from sqlalchemy import create_engine, inspect

from core import settings_loader
from db.models import ChatRouteLog
from scripts.migrate import _config


def _run(url: str, action, target: str) -> None:
    config = _config()
    config.set_main_option("sqlalchemy.url", url)
    action(config, target)


def _inspect(url: str, query):
    engine = create_engine(url)
    try:
        return query(inspect(engine))
    finally:
        engine.dispose()


def test_route_log_table_up_and_down(monkeypatch, tmp_path):
    url = f"sqlite:///{tmp_path / 'qtkd_020.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    settings_loader.reset_settings()

    _run(url, command.upgrade, "head")
    columns = _inspect(url, lambda i: {c["name"] for c in i.get_columns("chat_route_log")})
    assert columns == set(ChatRouteLog.__table__.columns.keys())

    _run(url, command.downgrade, "019_kb_tables")
    assert "chat_route_log" not in _inspect(url, lambda i: i.get_table_names())
    settings_loader.reset_settings()
