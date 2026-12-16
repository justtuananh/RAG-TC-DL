"""Môi trường offline cho các câu định tuyến mẫu (``route_cases.jsonl``).

Nhánh đọc văn bản chạy thật trên kho Markdown đã commit (``build/spike_a``); truy xuất và LLM bị thay.
Nhánh cần dịch vụ ngoài (bộ hỏi - đáp, sổ đăng ký, kho công thức) lấy kết quả giả khai trong ``stub``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from api.services import chat_stream
from core import settings_loader
from query.chat_calc import CalcOutcome
from query.faq import FaqAnswer
from query.registry_answer import RegistryPlan
from retrieval import retriever, router

ROOT = Path(__file__).resolve().parents[3]
CORPUS = ROOT / "build" / "spike_a"
CASES = Path(__file__).with_name("route_cases.jsonl")

_HIT = {
    "payload": {"file_stem": "QTKD_1.061", "section_path": "1", "kind": "paragraph", "text": "x"},
    "rerank_score": 0.9,
}


def load_cases() -> list[dict]:
    return [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line]


def patch_corpus(monkeypatch) -> None:
    numbers: dict[str, str] = {}
    extra = []
    for path in sorted(CORPUS.glob("*.md")):
        found = re.search(r"(QTK[DĐ]|QTHC)_(\d+\.\d+)", path.stem)
        if found:
            key = found.group(2) if found.group(1) != "QTHC" else f"QTHC {found.group(2)}"
            numbers[key] = path.stem
        else:
            extra.append(path.stem)
    monkeypatch.setattr(router, "_number_to_stem", numbers)
    monkeypatch.setattr(router, "_extra_stems", frozenset(extra))
    monkeypatch.setattr(router, "_load_db_device_aliases", lambda: None)
    monkeypatch.setattr(retriever, "retrieve", lambda *a, **k: [])
    monkeypatch.setattr(retriever, "retrieve_pinned", lambda *a, **k: [])


def configure(monkeypatch, case: dict, registry_db: Path) -> None:
    """Đặt cấu hình và kết quả giả của một câu."""
    stub = case.get("stub", {})
    env = {
        "PATHS_MARKDOWN_DIR": None,
        "QTKD_MARKDOWN_DIR": str(CORPUS),
        "FORMULA_REGISTRY_DB": str(registry_db),
        "KB_ENABLED": "true" if stub.get("kb") else "false",
        "KB_SOURCE": "files",
        "KB_ALLOW_DRAFT": "true",
        # Bộ route_cases ghi theo cờ tính tắt; nhánh phiếu tính có bộ ca riêng (test_phieu_route).
        "CALC_PHIEU_ENABLED": "false",
        "CALC_EXTENDED_UNITS": "false",
    }
    for name, value in env.items():
        if value is not None:
            monkeypatch.setenv(name, value)
    settings_loader.reset_settings()
    monkeypatch.setattr(
        chat_stream.faq,
        "try_faq_answer",
        lambda q: FaqAnswer("Đáp án.", [_HIT]) if stub.get("faq") else None,
    )
    monkeypatch.setattr(chat_stream.time, "sleep", lambda s: None)
    plan = stub.get("registry")
    monkeypatch.setattr(
        chat_stream.registry_answer,
        "plan",
        lambda *a, **k: RegistryPlan(mode=plan, text="Theo danh mục.") if plan else None,
    )
    calc = stub.get("calc")
    outcome = CalcOutcome(kind=calc, text="Hỏi lại số liệu.") if calc else None
    monkeypatch.setattr(chat_stream.chat_calc, "try_calc", lambda *a, **k: outcome)
