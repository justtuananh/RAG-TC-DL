"""Route bảng tri thức: quyền theo vai trò, duyệt, không tự duyệt, nhập gói, báo sai."""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import db as db_pkg
from api.main import app
from auth.security import create_access_token
from core.settings_loader import REPO_ROOT
from db import get_db
from db.models import AppUser, AuditLog, Base, ChatRouteLog, UserRole
from query import kb_answer, kb_store

BUNDLE = json.loads((REPO_ROOT / "config/kb/QTKD_1.061.json").read_text(encoding="utf-8"))
MARKDOWN = "\n".join(part for f in BUNDLE["facts"] for part in f["quote"].split("..."))
PROCEDURE = "QTKĐ 1.061"


@pytest.fixture
def client(monkeypatch, settings_override):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    monkeypatch.setattr(db_pkg, "SessionLocal", factory)
    settings_override({"auth.enabled": True})
    monkeypatch.setattr(kb_answer, "markdown_for", lambda stem: MARKDOWN)
    session = factory()
    for user_id, (name, role) in enumerate(
        [("viewer", UserRole.VIEWER), ("admin", UserRole.ADMIN)], start=1
    ):
        session.add(AppUser(id=user_id, username=name, password_hash="x", role=role, is_active=1))
    kb_store.import_bundle(session, {**BUNDLE, "doc_hash": kb_answer.doc_hash(MARKDOWN)})
    session.commit()
    session.close()

    def override_get_db():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    kb_answer.load_kb.cache_clear()
    with TestClient(app) as test_client:
        test_client.factory = factory
        yield test_client
    app.dependency_overrides.clear()
    kb_answer.load_kb.cache_clear()
    engine.dispose()


_IDS = {"viewer": (1, "viewer"), "admin": (2, "admin"), "admin2": (9, "admin")}


def _auth(name: str) -> dict:
    user_id, role = _IDS[name]
    return {"Authorization": f"Bearer {create_access_token(user_id, name, role)}"}


def _add_admin(client, name="admin2"):
    with client.factory() as db:
        db.add(AppUser(id=9, username=name, password_hash="x", role=UserRole.ADMIN, is_active=1))
        db.commit()


def _fact(client, fact_id):
    url = f"/api/kb/facts?procedure={PROCEDURE}"
    facts = client.get(url, headers=_auth("viewer")).json()["facts"]
    return next(f for f in facts if f["fact_id"] == fact_id)


def test_viewer_reads_but_cannot_write(client):
    fact = _fact(client, "1061-02")
    assert fact["status"] == "draft" and fact["problems"] == []
    assert "12 tháng" in fact["excerpt"]
    for method, url, body in [
        ("patch", "/api/kb/facts/1061-02", {"answer_tpl": "x"}),
        ("post", "/api/kb/facts/1061-02/approve", {"version": 1}),
        ("post", "/api/kb/aliases/approve", {"ids": [1]}),
        ("get", "/api/kb/reports", None),
    ]:
        kwargs = {"json": body} if body else {}
        response = getattr(client, method)(url, headers=_auth("viewer"), **kwargs)
        assert response.status_code == 403, url


def test_approve_records_the_signed_in_account(client):
    response = client.post(
        "/api/kb/facts/1061-02/approve", json={"version": 1}, headers=_auth("admin")
    )
    assert response.status_code == 200
    assert response.json()["status"] == "approved"
    assert response.json()["reviewed_by"] == "admin"
    with client.factory() as db:
        assert db.query(AuditLog).filter_by(action="approve", entity_type="kb_fact").count() == 1


def test_a_row_failing_the_checks_cannot_be_approved(client):
    client.patch(
        "/api/kb/facts/1061-02",
        json={"answer_tpl": "Chu kỳ là 18 tháng."},
        headers=_auth("admin"),
    )
    response = client.post(
        "/api/kb/facts/1061-02/approve", json={"version": 2}, headers=_auth("admin")
    )
    assert response.status_code == 422 and "số 18" in response.json()["detail"]


def test_no_self_approval_when_there_is_a_second_admin(client):
    _add_admin(client)
    client.patch(
        "/api/kb/facts/1061-02",
        json={"answer_tpl": "Chu kỳ kiểm định là 12 tháng."},
        headers=_auth("admin"),
    )
    url = "/api/kb/facts/1061-02/approve"
    assert client.post(url, json={"version": 2}, headers=_auth("admin")).status_code == 403
    assert client.post(url, json={"version": 2}, headers=_auth("admin2")).status_code == 200


def test_stale_version_cannot_be_approved(client):
    client.patch(
        "/api/kb/facts/1061-02",
        json={"answer_tpl": "Chu kỳ kiểm định là 12 tháng."},
        headers=_auth("admin"),
    )
    response = client.post(
        "/api/kb/facts/1061-02/approve", json={"version": 1}, headers=_auth("admin")
    )
    assert response.status_code == 409


def test_new_alias_is_a_draft_until_approved(client):
    body = {"procedure": PROCEDURE, "phrase": "mấy tháng kiểm định", "target": "1061-02"}
    created = client.post("/api/kb/aliases", json=body, headers=_auth("admin"))
    assert created.status_code == 201 and created.json()["status"] == "draft"
    assert client.post("/api/kb/aliases", json=body, headers=_auth("admin")).status_code == 409
    approved = client.post(
        "/api/kb/aliases/approve", json={"ids": [created.json()["id"]]}, headers=_auth("admin")
    )
    assert approved.json()["aliases"][0]["status"] == "approved"


def test_import_keeps_approval_and_rejects_other_files(client):
    client.post("/api/kb/facts/1061-02/approve", json={"version": 1}, headers=_auth("admin"))
    bundle = {**BUNDLE, "doc_hash": kb_answer.doc_hash(MARKDOWN)}
    files = {"file": ("kb.json", json.dumps(bundle), "application/json")}
    report = client.post("/api/kb/import", files=files, headers=_auth("admin")).json()
    assert report["changed"] == 0 and _fact(client, "1061-02")["status"] == "approved"
    bad = {"file": ("kb.csv", "a", "text/csv")}
    assert client.post("/api/kb/import", files=bad, headers=_auth("admin")).status_code == 422


def test_anyone_can_report_and_the_report_keeps_the_question(client):
    request_id = "11111111-2222-3333-4444-555555555555"
    with client.factory() as db:
        db.add(ChatRouteLog(request_id=request_id, question="Chu kỳ?", route="kb"))
        db.commit()
    body = {"request_id": request_id, "note": "sai"}
    assert client.post("/api/kb/report", json=body, headers=_auth("viewer")).status_code == 201
    [report] = client.get("/api/kb/reports", headers=_auth("admin")).json()["reports"]
    assert (report["question"], report["reporter"], report["request_id"]) == (
        "Chu kỳ?",
        "viewer",
        request_id,
    )
