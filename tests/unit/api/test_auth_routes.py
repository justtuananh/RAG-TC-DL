"""Route-protection + audit-log tests for the Sprint 1 auth layer.

Runs fully in-process: FastAPI TestClient (ASGI, no sockets) + in-memory SQLite
with the ORM models. `get_db` is dependency-overridden so no PostgreSQL is
needed. Write routes are exercised with `ingestion_jobs` stubbed so the tests
assert authorization/audit behaviour, not ingestion behaviour.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.main import app
from auth.security import create_access_token, hash_password
from db import get_db
from db.models import AppUser, AuditLog, Base, UserRole
from ingestion import jobs as ingestion_jobs

PASSWORD = "correct-horse-battery"


@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    yield factory
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def users(session_factory):
    """Hai tài khoản, mỗi vai trò một, id đã biết."""
    db = session_factory()
    try:
        admin = AppUser(
            username="admin",
            full_name="Quản trị",
            password_hash=hash_password(PASSWORD),
            role=UserRole.ADMIN,
            is_active=1,
        )
        viewer = AppUser(
            username="viewer",
            full_name="Người xem",
            password_hash=hash_password(PASSWORD),
            role=UserRole.VIEWER,
            is_active=1,
        )
        db.add_all([admin, viewer])
        db.commit()
        return {
            "admin": (admin.id, admin.username),
            "viewer": (viewer.id, viewer.username),
        }
    finally:
        db.close()


@pytest.fixture
def client(session_factory, settings_override):
    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    # Auth must be ON for the 401/403 matrix; never inherit a dev override.
    settings_override({"auth.enabled": True})
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _token(users, role: str) -> str:
    user_id, username = users[role]
    return create_access_token(user_id, username, role)


def _audit_rows(session_factory) -> list[AuditLog]:
    db = session_factory()
    try:
        return db.query(AuditLog).order_by(AuditLog.id).all()
    finally:
        db.close()


WRITE_ROUTES = [
    (
        "post",
        "/api/documents/upload",
        {"files": {"file": ("a.docx", b"x", "application/octet-stream")}},
    ),
    ("post", "/api/documents/stem/process", {}),
    ("delete", "/api/documents/stem", {}),
    ("patch", "/api/documents/stem", {"json": {"name": "Tên mới"}}),
]


@pytest.mark.parametrize("method, path, kwargs", WRITE_ROUTES)
def test_write_routes_reject_missing_token(client, method, path, kwargs):
    resp = getattr(client, method)(path, **kwargs)
    assert resp.status_code == 401


@pytest.mark.parametrize("method, path, kwargs", WRITE_ROUTES)
def test_write_routes_forbid_viewer(client, users, method, path, kwargs):
    headers = {"Authorization": f"Bearer {_token(users, 'viewer')}"}
    resp = getattr(client, method)(path, headers=headers, **kwargs)
    assert resp.status_code == 403


def test_write_routes_reject_invalid_token(client):
    headers = {"Authorization": "Bearer not.a.real.token"}
    resp = client.post("/api/documents/stem/process", headers=headers)
    assert resp.status_code == 401


def test_admin_upload_records_audit(client, users, session_factory, monkeypatch):
    captured: dict = {}

    def fake_save_upload(filename, data, uploaded_by=None):
        captured["filename"] = filename
        captured["uploaded_by"] = uploaded_by
        return "a"

    doc = {
        "id": "a",
        "name": "a.docx",
        "ext": "DOCX",
        "size": "1 KB",
        "doc_type": "qtkd",
        "status": "pending",
        "sha256": "ab" * 32,
    }
    monkeypatch.setattr(ingestion_jobs, "save_upload", fake_save_upload)
    monkeypatch.setattr(ingestion_jobs, "list_documents", lambda: [doc])

    headers = {"Authorization": f"Bearer {_token(users, 'admin')}"}
    resp = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("a.docx", b"hello", "application/octet-stream")},
    )

    assert resp.status_code == 200
    assert resp.json()["id"] == "a"
    assert captured["uploaded_by"] == users["admin"][0]

    rows = _audit_rows(session_factory)
    assert len(rows) == 1
    assert rows[0].action == "upload"
    assert rows[0].entity_type == "document"
    assert rows[0].entity_id == "a"
    assert rows[0].actor_id == users["admin"][0]
    assert rows[0].after["name"] == "a.docx"


def test_process_records_audit(client, users, session_factory, monkeypatch):
    monkeypatch.setattr(ingestion_jobs, "start_processing", lambda stem: None)
    headers = {"Authorization": f"Bearer {_token(users, 'admin')}"}
    resp = client.post("/api/documents/stem/process", headers=headers)
    assert resp.status_code == 200

    rows = _audit_rows(session_factory)
    assert [(r.action, r.entity_id) for r in rows] == [("process", "stem")]


def test_delete_records_before_snapshot(client, users, session_factory, monkeypatch):
    doc = {
        "id": "stem",
        "name": "stem.docx",
        "ext": "DOCX",
        "size": "1 KB",
        "doc_type": "qtkd",
        "status": "ready",
        "sha256": "cd" * 32,
    }
    deleted: list[str] = []
    monkeypatch.setattr(ingestion_jobs, "list_documents", lambda: [doc])
    monkeypatch.setattr(ingestion_jobs, "delete_document", lambda stem: deleted.append(stem))

    headers = {"Authorization": f"Bearer {_token(users, 'admin')}"}
    resp = client.delete("/api/documents/stem", headers=headers)
    assert resp.status_code == 204
    assert deleted == ["stem"]

    rows = _audit_rows(session_factory)
    assert len(rows) == 1
    assert rows[0].action == "delete"
    assert rows[0].before["name"] == "stem.docx"


def test_delete_reports_unwritable_formula_registry(client, users, session_factory, monkeypatch):
    import sqlite3

    def _readonly(stem):
        raise sqlite3.OperationalError("attempt to write a readonly database")

    monkeypatch.setattr(ingestion_jobs, "list_documents", lambda: [])
    monkeypatch.setattr(ingestion_jobs, "delete_document", _readonly)

    headers = {"Authorization": f"Bearer {_token(users, 'admin')}"}
    resp = client.delete("/api/documents/stem", headers=headers)

    assert resp.status_code == 503
    assert "sổ công thức" in resp.json()["detail"]
    assert _audit_rows(session_factory) == []


def test_rename_records_before_and_after(client, users, session_factory, monkeypatch):
    before = {
        "id": "stem",
        "name": "stem.docx",
        "ext": "DOCX",
        "size": "1 KB",
        "doc_type": "qtkd",
        "status": "ready",
        "sha256": "ef" * 32,
    }
    after = {**before, "name": "Tên mới"}
    monkeypatch.setattr(ingestion_jobs, "list_documents", lambda: [before])
    monkeypatch.setattr(ingestion_jobs, "rename_document", lambda stem, name: after)

    headers = {"Authorization": f"Bearer {_token(users, 'admin')}"}
    resp = client.patch("/api/documents/stem", headers=headers, json={"name": "Tên mới"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Tên mới"

    rows = _audit_rows(session_factory)
    assert len(rows) == 1
    assert rows[0].action == "rename"
    assert rows[0].before == {"name": "stem.docx"}
    assert rows[0].after == {"name": "Tên mới"}


# ── Auth endpoints ────────────────────────────────────────────────────────────


def test_login_returns_token_and_me_returns_role(client, users):
    resp = client.post("/api/auth/login", json={"username": "viewer", "password": PASSWORD})
    assert resp.status_code == 200
    token = resp.json()["access_token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["username"] == "viewer"
    assert me.json()["role"] == "viewer"


def test_login_rejects_wrong_password(client, users):
    resp = client.post("/api/auth/login", json={"username": "viewer", "password": "nope"})
    assert resp.status_code == 401


def test_login_unknown_user(client, users):
    resp = client.post("/api/auth/login", json={"username": "ghost", "password": PASSWORD})
    assert resp.status_code == 401


def test_logout_and_refresh(client, users):
    headers = {"Authorization": f"Bearer {_token(users, 'admin')}"}
    assert client.post("/api/auth/logout", headers=headers).status_code == 204

    refreshed = client.post("/api/auth/refresh", headers=headers)
    assert refreshed.status_code == 200
    new_token = refreshed.json()["access_token"]
    assert (
        client.get("/api/auth/me", headers={"Authorization": f"Bearer {new_token}"}).status_code
        == 200
    )


def test_logout_requires_token(client, users):
    assert client.post("/api/auth/logout").status_code == 401


def test_dev_mode_without_auth_uses_local_admin(
    client, monkeypatch, settings_override, session_factory
):
    """auth.enabled=false must not 401 writes (local frontend workflow); with no
    admin yet, a persisted local admin is created so the audit actor FK holds."""
    settings_override({"auth.enabled": False})
    monkeypatch.setattr(ingestion_jobs, "start_processing", lambda stem: None)
    resp = client.post("/api/documents/stem/process")
    assert resp.status_code == 200

    rows = _audit_rows(session_factory)
    db = session_factory()
    try:
        admins = db.query(AppUser).filter(AppUser.role == UserRole.ADMIN).all()
    finally:
        db.close()
    assert len(admins) == 1
    assert rows and all(row.actor_id == admins[0].id for row in rows)


def test_me_without_token_when_auth_disabled_returns_local_admin(client, settings_override):
    settings_override({"auth.enabled": False})
    first = client.get("/api/auth/me")
    second = client.get("/api/auth/me")
    assert first.status_code == 200
    assert first.json()["role"] == "admin"
    assert first.json()["auth_enabled"] is False
    assert second.json()["id"] == first.json()["id"]


def test_me_reports_auth_enabled(client, users):
    resp = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {_token(users, 'viewer')}"}
    )
    assert resp.status_code == 200
    assert resp.json()["auth_enabled"] is True


def test_local_admin_cannot_log_in(client, settings_override):
    settings_override({"auth.enabled": False})
    username = client.get("/api/auth/me").json()["username"]
    settings_override({"auth.enabled": True})
    resp = client.post("/api/auth/login", json={"username": username, "password": ""})
    assert resp.status_code in (401, 422)


# ── Đăng nhập bắt buộc cho mọi route dữ liệu ─────────────────────────────────

READ_ROUTES = [
    ("get", "/api/documents", {}),
    ("get", "/api/documents/stem/markdown", {}),
    ("get", "/api/documents/stem/file", {}),
    ("get", "/api/documents/stem/preview", {}),
    ("get", "/api/documents/stem/download", {}),
    ("get", "/api/documents/stem/formula-drafts", {}),
    ("get", "/api/examples", {}),
    ("post", "/api/chat/stream", {"json": {"message": "Sai số cho phép?", "history": []}}),
]


@pytest.mark.parametrize("method, path, kwargs", READ_ROUTES)
def test_read_routes_require_login(client, method, path, kwargs):
    resp = getattr(client, method)(path, **kwargs)
    assert resp.status_code == 401


def test_health_stays_public(client):
    assert client.get("/api/health").status_code == 200


def test_viewer_downloads_original_with_display_name(client, users, tmp_path, monkeypatch):
    source = tmp_path / "QTKD_1.159_2021.docx"
    source.write_bytes(b"docx-bytes")
    doc = {"id": "QTKD_1.159_2021", "name": "QTKĐ 1.159 áp kế", "ext": "DOCX"}
    monkeypatch.setattr(ingestion_jobs, "get_source_path", lambda stem: source)
    monkeypatch.setattr(ingestion_jobs, "list_documents", lambda: [doc])

    headers = {"Authorization": f"Bearer {_token(users, 'viewer')}"}
    resp = client.get("/api/documents/QTKD_1.159_2021/download", headers=headers)

    assert resp.status_code == 200
    assert resp.content == b"docx-bytes"
    disposition = resp.headers["content-disposition"]
    assert disposition.startswith("attachment;")
    # Tên hiển thị tiếng Việt + đúng đuôi định dạng gốc (mã hoá RFC 5987).
    assert "filename*=utf-8''QTK%C4%90%201.159%20%C3%A1p%20k%E1%BA%BF.docx" in disposition


def test_download_missing_file_is_404(client, users, monkeypatch):
    monkeypatch.setattr(ingestion_jobs, "get_source_path", lambda stem: None)
    headers = {"Authorization": f"Bearer {_token(users, 'viewer')}"}
    assert client.get("/api/documents/ghost/download", headers=headers).status_code == 404


@pytest.mark.parametrize(
    "display, suffix, expected",
    [
        ("QTKĐ 1.061", ".docx", "QTKĐ 1.061.docx"),
        ("Bieu 4.doc", ".doc", "Bieu 4.doc"),
        ("a/b\\c", ".pdf", "a_b_c.pdf"),
        ("   ", ".xlsx", "tai-lieu.xlsx"),
    ],
)
def test_download_filename(display, suffix, expected):
    from api.routes.documents import download_filename

    assert download_filename(display, suffix) == expected


@pytest.mark.parametrize("role, is_admin", [("admin", True), ("viewer", False)])
def test_chat_stream_tells_the_stream_whether_the_user_is_admin(
    client, users, monkeypatch, role, is_admin
):
    """Link mở công thức chờ duyệt chỉ dành cho quản trị: vai trò lấy từ token, không từ client."""
    from api.routes import chat as chat_route

    seen = []

    def fake_events(req, db, *, is_admin):
        seen.append(is_admin)
        yield 'data: {"type": "done", "answer": "", "sources": []}\n\n'

    monkeypatch.setattr(chat_route, "chat_stream_events", fake_events)
    headers = {"Authorization": f"Bearer {_token(users, role)}"}
    resp = client.post("/api/chat/stream", json={"message": "Tính", "history": []}, headers=headers)

    assert resp.status_code == 200
    assert seen == [is_admin]
