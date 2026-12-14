"""Migration 021: phiên bản, lịch sử, báo sai của bảng tri thức lên/xuống trên SQLite sạch, khớp model."""

from __future__ import annotations

from alembic import command
from sqlalchemy import create_engine, inspect

from core import settings_loader
from db.models import KbAliasRow, KbFact, KbFactHistory, KbReport
from scripts.migrate import _config


def _run(url: str, action, target: str) -> None:
    config = _config()
    config.set_main_option("sqlalchemy.url", url)
    action(config, target)


def _tables(url: str) -> dict[str, set[str]]:
    engine = create_engine(url)
    try:
        i = inspect(engine)
        return {t: {c["name"] for c in i.get_columns(t)} for t in i.get_table_names()}
    finally:
        engine.dispose()


def test_kb_review_up_and_down(monkeypatch, tmp_path):
    url = f"sqlite:///{tmp_path / 'qtkd_021.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    settings_loader.reset_settings()

    _run(url, command.upgrade, "head")
    tables = _tables(url)
    for model in (KbFact, KbAliasRow, KbFactHistory, KbReport):
        assert tables[model.__tablename__] == set(model.__table__.columns.keys())

    _run(url, command.downgrade, "020_chat_route_log")
    tables = _tables(url)
    assert "kb_fact_history" not in tables and "kb_report" not in tables
    assert "version" not in tables["kb_fact"] and "status" not in tables["kb_alias"]
    settings_loader.reset_settings()
