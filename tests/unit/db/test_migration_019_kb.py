"""Migration 019: các bảng ``kb_*`` của bảng tri thức lên/xuống trên SQLite sạch - không cần Docker."""

from __future__ import annotations

from alembic import command
from sqlalchemy import create_engine, inspect

from core import settings_loader
from scripts.migrate import _config

KB_TABLES = {"kb_source", "kb_fact", "kb_lookup", "kb_alias", "kb_test"}


def _run(url: str, action, target: str) -> None:
    config = _config()
    config.set_main_option("sqlalchemy.url", url)
    action(config, target)


def _tables(url: str) -> set[str]:
    engine = create_engine(url)
    try:
        return set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def test_kb_tables_up_and_down(monkeypatch, tmp_path):
    url = f"sqlite:///{tmp_path / 'qtkd_019.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    settings_loader.reset_settings()

    _run(url, command.upgrade, "head")
    assert KB_TABLES <= _tables(url)

    _run(url, command.downgrade, "018_two_roles")
    assert not KB_TABLES & _tables(url)
    settings_loader.reset_settings()
