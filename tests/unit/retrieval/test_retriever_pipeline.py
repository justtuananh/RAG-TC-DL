"""Pipeline hybrid đầy đủ - retrieval.retriever.retrieve (mock toàn bộ I/O).

Mock: embed_query, dense_search, bm25_search, router.route_files, fetch_parent;
stub HTTP rerank :8011. Không chạm mạng thật.
"""

import json

import pytest
import responses

import retrieval.retriever as R
from core.settings_loader import get_settings
from reranking.reranker import rerank_hits


@pytest.fixture(autouse=True)
def _no_known_files(monkeypatch):
    """Chế độ phủ tài liệu cần danh sách file đã nạp; mặc định test giả lập kho rỗng (phễu toàn kho)."""
    monkeypatch.setattr("retrieval.router.known_files", lambda: frozenset())


def _child(cid, pid, section="6 Tiến hành > 6.1 X"):
    return {
        "id": cid,
        "score": 1.0,
        "payload": {
            "chunk_id": cid,
            "parent_id": pid,
            "section_path": section,
            "text": f"child-{cid}",
            "file_stem": "QTKD_1.061_2021_ND_V2",
            "kind": "paragraph",
        },
    }


def _rerank_callback(req):
    n = len(json.loads(req.body)["documents"])
    results = [{"index": i, "relevance_score": 1.0 - i * 0.1} for i in range(n)]
    return (200, {}, json.dumps({"results": results}))


@responses.activate
def test_pipeline_dedups_by_parent_and_sorts(monkeypatch):
    dense = [_child("c1", "p1"), _child("c2", "p2")]
    bm25 = [_child("c1", "p1"), _child("c3", "p2")]  # c3 cùng parent p2 với c2
    monkeypatch.setattr("embedding.embedder.embed_query", lambda q: [0.0] * 1024)
    monkeypatch.setattr(
        "vectorstore.qdrant.dense_search", lambda vec, top_k=50, file_stem=None: dense
    )
    monkeypatch.setattr(
        "vectorstore.hybrid_index.bm25_search", lambda q, top_k=50, file_stem=None: bm25
    )
    monkeypatch.setattr("retrieval.router.route_files", lambda q: frozenset())
    monkeypatch.setattr(
        "vectorstore.qdrant.fetch_parent",
        lambda pid: {
            "text": f"parent-{pid}",
            "section_path": "6 Tiến hành",
            "file_stem": "QTKD_1.061_2021_ND_V2",
        },
    )
    responses.add_callback(
        responses.POST,
        get_settings().services.rerank_url,
        callback=_rerank_callback,
        content_type="application/json",
    )

    out = R.retrieve("câu hỏi", top_k=50, top_n=5)

    # 3 chunk_id (c1,c2,c3) → dedup theo parent_id (p1,p2) → 2 kết quả.
    assert len(out) == 2
    assert all("parent_payload" in h and "rerank_score" in h for h in out)
    scores = [h["rerank_score"] for h in out]
    assert scores == sorted(scores, reverse=True)


@responses.activate
def test_routing_fallback_when_too_few_hits(monkeypatch):
    calls = {"dense": [], "bm25": []}

    def dense_search(vec, top_k=50, file_stem=None):
        calls["dense"].append(file_stem)
        if file_stem:
            return [_child("c1", "p1")]  # quá ít → kích fallback
        return [_child(f"c{i}", f"p{i}") for i in range(4)]

    def bm25_search(q, top_k=50, file_stem=None):
        calls["bm25"].append(file_stem)
        return [] if file_stem else [_child("c9", "p9")]

    monkeypatch.setattr("embedding.embedder.embed_query", lambda q: [0.0] * 1024)
    monkeypatch.setattr("vectorstore.qdrant.dense_search", dense_search)
    monkeypatch.setattr("vectorstore.hybrid_index.bm25_search", bm25_search)
    monkeypatch.setattr(
        "retrieval.router.route_files", lambda q: frozenset({"QTKD_1.061_2021_ND_V2"})
    )
    # Câu hỏi nêu số 1.061: không vào nhánh "ghim theo tên thiết bị" (nhánh đó nạp map số từ DB/Qdrant).
    monkeypatch.setattr("retrieval.router.names_number", lambda q: True)
    monkeypatch.setattr(
        "vectorstore.qdrant.fetch_parent",
        lambda pid: {"text": "p", "section_path": "s", "file_stem": "f"},
    )
    responses.add_callback(
        responses.POST,
        get_settings().services.rerank_url,
        callback=_rerank_callback,
        content_type="application/json",
    )

    R.retrieve("van an toàn 1.061", top_k=50, top_n=5)

    assert calls["dense"][0] == "QTKD_1.061_2021_ND_V2"  # lần đầu có lọc file
    assert None in calls["dense"]  # fallback: tìm lại toàn corpus
    assert None in calls["bm25"]


def test_rerank_hits_empty_returns_empty():
    # Không gọi mạng (return sớm) - an toàn dưới network-guard.
    assert rerank_hits("q", []) == []


def test_disabling_extraction_disables_structural_shortcut(monkeypatch):
    settings = get_settings()
    multi = settings.llm.multi_document.model_copy(update={'extractive_enabled': False})
    llm = settings.llm.model_copy(update={'multi_document': multi})
    monkeypatch.setattr(R, 'get_settings', lambda: settings.model_copy(update={'llm': llm}))
    monkeypatch.setattr(
        R.reference_lookup, 'lookup', lambda *a: (_ for _ in ()).throw(AssertionError('disabled'))
    )
    monkeypatch.setattr(R.router, 'route_files', lambda *a: frozenset())
    monkeypatch.setattr(R.embedder, 'embed_query', lambda *a: [])
    monkeypatch.setattr(R.hybrid, 'search_both', lambda *a, **k: ([], []))
    assert R.retrieve('Phụ lục D của QTKĐ 8.765 có nội dung gì?') == []


@responses.activate
def test_multi_file_query_runs_per_file_funnels(monkeypatch):
    """Câu so sánh 2 thiết bị → phễu RIÊNG từng file, mỗi file có đại diện top-5."""
    calls = {"dense": [], "bm25": []}

    def _c(cid, pid, stem):
        h = _child(cid, pid)
        h["payload"]["file_stem"] = stem
        return h

    def dense_search(vec, top_k=50, file_stem=None):
        calls["dense"].append(file_stem)
        return [_c(f"{file_stem}-d{i}", f"{file_stem}-p{i}", file_stem) for i in range(3)]

    def bm25_search(q, top_k=50, file_stem=None):
        calls["bm25"].append(file_stem)
        return []

    monkeypatch.setattr("embedding.embedder.embed_query", lambda q: [0.0] * 1024)
    monkeypatch.setattr("vectorstore.qdrant.dense_search", dense_search)
    monkeypatch.setattr("vectorstore.hybrid_index.bm25_search", bm25_search)
    monkeypatch.setattr("retrieval.router.route_files", lambda q: frozenset({"FILE_A", "FILE_B"}))
    monkeypatch.setattr(
        "vectorstore.qdrant.fetch_parent",
        lambda pid: {"text": "p", "section_path": "s", "file_stem": "f"},
    )
    responses.add_callback(
        responses.POST,
        get_settings().services.rerank_url,
        callback=_rerank_callback,
        content_type="application/json",
    )

    out = R.retrieve("so sánh A và B", top_k=50, top_n=4)

    assert sorted(c for c in calls["dense"] if c) == ["FILE_A", "FILE_B"]
    files = [h["payload"]["file_stem"] for h in out]
    assert set(files) == {"FILE_A", "FILE_B"}  # quota: cả 2 file đều có mặt


@responses.activate
def test_multi_file_query_gives_each_file_its_own_source_budget(monkeypatch):
    """Câu so sánh 2 QTKĐ: mỗi file được ``top_n_per_file`` nguồn, không chia ``top_n``.

    Đo Q115: top_n=5 chia 2 file chỉ còn 2-3 suất/file, mục 5.1 (nhiệt độ môi trường)
    của 1.159 đứng thứ 4 trong file nên bị cắt và model gán giá trị của 1.061 cho 1.159.
    """

    def _c(cid, pid, stem):
        h = _child(cid, pid)
        h["payload"]["file_stem"] = stem
        return h

    def dense_search(vec, top_k=50, file_stem=None):
        return [_c(f"{file_stem}-d{i}", f"{file_stem}-p{i}", file_stem) for i in range(6)]

    monkeypatch.setattr("embedding.embedder.embed_query", lambda q: [0.0] * 1024)
    monkeypatch.setattr("vectorstore.qdrant.dense_search", dense_search)
    monkeypatch.setattr(
        "vectorstore.hybrid_index.bm25_search", lambda q, top_k=50, file_stem=None: []
    )
    monkeypatch.setattr("retrieval.router.route_files", lambda q: frozenset({"FILE_A", "FILE_B"}))
    monkeypatch.setattr(
        "vectorstore.qdrant.fetch_parent",
        lambda pid: {"text": "p", "section_path": "s", "file_stem": "f"},
    )
    responses.add_callback(
        responses.POST,
        get_settings().services.rerank_url,
        callback=_rerank_callback,
        content_type="application/json",
    )

    out = R.retrieve("so sánh A và B", top_k=50, top_n=5)

    per_file = get_settings().retrieval.top_n_per_file
    files = [h["payload"]["file_stem"] for h in out]
    assert files.count("FILE_A") == per_file
    assert files.count("FILE_B") == per_file


@responses.activate
def test_rerank_hits_keeps_every_matched_child_of_a_section_as_anchor(monkeypatch):
    """Mọi đoạn con khớp của một mục trong pool thành đoạn neo, theo thứ hạng RRF.

    QTKĐ 1.159 mục 6.3.2: đoạn khớp thứ ba dẫn vào công thức kết luận $A_{0t}$; giữ 2 đoạn
    neo thì công thức đó bị cắt khỏi ngữ cảnh (đo 2026-10-07).
    """
    hits = [_child("c1", "p1"), _child("c2", "p1"), _child("c4", "p2"), _child("c3", "p1")]
    monkeypatch.setattr(
        "vectorstore.qdrant.fetch_parent",
        lambda pid: {"text": f"parent-{pid}", "section_path": "s", "file_stem": "f"},
    )
    responses.add_callback(
        responses.POST,
        get_settings().services.rerank_url,
        callback=_rerank_callback,
        content_type="application/json",
    )
    out = rerank_hits("q", hits, top_n=5)
    assert out[0]["anchor_texts"] == ["child-c1", "child-c2", "child-c3"]
    assert out[1]["anchor_texts"] == ["child-c4"]


@responses.activate
def test_unanchored_query_covers_every_document(monkeypatch, settings_override):
    settings_override({"retrieval.coverage_per_file": 1})
    files = ["DOC_A", "DOC_B", "DOC_C"]
    monkeypatch.setattr("retrieval.router.known_files", lambda: frozenset(files))
    monkeypatch.setattr("embedding.embedder.embed_query", lambda q: [0.0] * 1024)

    def child(stem, n):
        c = _child(f"{stem}-{n}", f"{stem}-p{n}")
        c["payload"]["file_stem"] = stem
        return c

    monkeypatch.setattr(
        "vectorstore.qdrant.dense_search",
        lambda vec, top_k=50, file_stem=None: [child(file_stem, 1), child(file_stem, 2)],
    )
    monkeypatch.setattr(
        "vectorstore.hybrid_index.bm25_search", lambda q, top_k=50, file_stem=None: []
    )
    monkeypatch.setattr("retrieval.router.route_files", lambda q: frozenset())
    monkeypatch.setattr(
        "vectorstore.qdrant.fetch_parent",
        lambda pid: {"text": f"parent-{pid}", "section_path": "6", "file_stem": pid.split("-")[0]},
    )
    responses.add_callback(
        responses.POST,
        get_settings().services.rerank_url,
        callback=_rerank_callback,
        content_type="application/json",
    )

    out = R.retrieve("điều kiện môi trường", top_k=50, top_n=2)

    assert sorted(h["payload"]["file_stem"] for h in out) == files  # mỗi tài liệu đúng 1 mục


def test_coverage_pool_counts_sections_and_keeps_late_anchors(monkeypatch, settings_override):
    settings_override({'retrieval.coverage_pool_per_file': 2})
    monkeypatch.setattr(R.router, 'known_files', lambda: frozenset({'A', 'B'}))
    children = [_child(f'c{i}', 'repeated') for i in range(8)] + [
        _child('answer', 'target'),
        _child('last', 'repeated'),
        _child('outside', 'third'),
    ]
    monkeypatch.setattr(R.hybrid, 'search_both', lambda *a, **k: (children, []))
    captured = []

    def rerank(query, hits, top_n):
        captured.extend(hits)
        return []

    monkeypatch.setattr(R.reranker, 'rerank_hits', rerank)
    R._retrieve_coverage('query', [], 'query', top_k=50, files={'A', 'B'})
    assert any(h['payload']['parent_id'] == 'target' for h in captured)
    assert any(h['payload']['chunk_id'] == 'last' for h in captured)
    assert not any(h['payload']['parent_id'] == 'third' for h in captured)
