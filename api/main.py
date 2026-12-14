"""Ứng dụng FastAPI cho frontend React: ghép router, CORS, vòng đời khởi động.

Chạy: python -m api.main  (hoặc uvicorn api.main:app)

Mọi endpoint trừ /api/health và /api/auth/login cần đăng nhập (auth.enabled).

Endpoints:
  GET    /api/health
  GET    /api/examples
  POST   /api/chat/stream            - SSE streaming (text/event-stream)
    Event: status | sources | delta | done{answer,sources} | error
  GET    /api/documents              - list real files in TC_DL/ + ingestion status
  POST   /api/documents/upload       - save a .docx/.xlsx/.pdf (multipart "file"), status "pending"
  POST   /api/documents/{id}/process - extract -> chunk -> embed (background thread)
  GET    /api/documents/{id}/markdown
  GET    /api/documents/{id}/file    - tệp gốc (.docx/.xlsx/.pdf) thô, để hiển thị "tài liệu gốc"
  GET    /api/documents/{id}/preview - bản xem trên trình duyệt (.doc/.xls -> .docx/.xlsx)
  GET    /api/documents/{id}/download - tải xuống tệp gốc đúng định dạng đã tải lên
  DELETE /api/documents/{id}
  PATCH  /api/documents/{id}         - {"name": str} display-name override
  GET|POST /api/documents/{id}/approval-copies         - bản cứng (PDF/ảnh) chỉ để xem
  GET    /api/documents/{id}/approval-copies/{cid}/file
  DELETE /api/documents/{id}/approval-copies/{cid}
  GET|POST /api/registry/sources                      - sổ đăng ký danh mục 877: nạp bản nháp, liệt kê
  GET    /api/registry/sources/{id}                   - báo cáo lỗi, đối chiếu chéo, thay đổi so với bản đang dùng
  POST   /api/registry/sources/{id}/approve|reject
  DELETE /api/registry/sources/{id}
  GET    /api/registry/gaps                           - quy trình có trong danh mục, kho chưa có văn bản
  GET    /api/kb/procedures|facts|aliases             - trang duyệt bảng tri thức
  PATCH  /api/kb/facts/{id}                           - sửa một dòng (về chờ duyệt)
  POST   /api/kb/facts/{id}/approve|return, /api/kb/aliases[/approve|return], /api/kb/import
  POST   /api/kb/report, GET /api/kb/reports          - «Báo sai»
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import (
    approval_copies,
    auth,
    chat,
    documents,
    kb,
    registry,
    summaries,
    system,
    users,
)
from api.spa import mount_spa
from core.settings_loader import get_settings
from core.startup import startup
from formula_registry import api as formula_review
from query import intent_model
from vectorstore import qdrant

_ROUTERS = (
    system,
    auth,
    users,
    chat,
    documents,
    summaries,
    approval_copies,
    registry,
    kb,
    formula_review,
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    startup(vector_size_probe=qdrant.collection_vector_size)
    intent_model.preload()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="QTKĐ RAG API", version="1.0.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.api.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    for module in _ROUTERS:
        app.include_router(module.router)
    # Sau cùng: mọi đường dẫn còn lại là của SPA (một cổng duy nhất, không nginx).
    mount_spa(app, settings.paths.frontend_dist)
    return app


app = create_app()


def main() -> None:
    import uvicorn

    settings = get_settings()
    uvicorn.run("api.main:app", host=settings.api.host, port=settings.api.port)


if __name__ == "__main__":
    main()
