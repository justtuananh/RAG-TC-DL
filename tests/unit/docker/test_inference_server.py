"""Inference server FastAPI — docker/inference/server.py.

Inject một `sentence_transformers` GIẢ vào sys.modules TRƯỚC khi import server, nên
test chạy KHÔNG cần torch/GPU/tải model. Dùng TestClient (ASGI in-process, no socket).
docker/inference/ không phải package → chèn vào sys.path rồi import server.
"""

import sys
import types
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402


class _FakeArray(list):
    def tolist(self):
        return list(self)


@pytest.fixture
def server_mod(monkeypatch):
    fake = types.ModuleType("sentence_transformers")

    class FakeSentenceTransformer:
        def __init__(self, *a, **k):
            pass

        def encode(self, texts, **k):
            return [_FakeArray([0.1, 0.2, 0.3, 0.4]) for _ in texts]

        def get_sentence_embedding_dimension(self):
            return 4

    class FakeCrossEncoder:
        def __init__(self, *a, **k):
            pass

        def predict(self, pairs, **k):
            return _FakeArray([0.1 * (i + 1) for i in range(len(pairs))])

    fake.SentenceTransformer = FakeSentenceTransformer
    fake.CrossEncoder = FakeCrossEncoder
    monkeypatch.setitem(sys.modules, "sentence_transformers", fake)

    server_dir = Path(__file__).resolve().parents[3] / "docker" / "inference"
    monkeypatch.syspath_prepend(str(server_dir))
    sys.modules.pop("server", None)
    import server  # noqa: E402

    yield server
    sys.modules.pop("server", None)


def test_health_reports_mode(server_mod):
    client = TestClient(server_mod.app)
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["mode"] == server_mod.MODE


def test_embeddings_openai_shape(server_mod):
    server_mod._embedder = server_mod.SentenceTransformer()
    client = TestClient(server_mod.app)
    r = client.post("/v1/embeddings", json={"input": ["a", "b"]})
    assert r.status_code == 200
    data = r.json()["data"]
    assert [d["index"] for d in data] == [0, 1]
    assert len(data[0]["embedding"]) == 4


def test_embeddings_accepts_bare_string(server_mod):
    server_mod._embedder = server_mod.SentenceTransformer()
    client = TestClient(server_mod.app)
    r = client.post("/v1/embeddings", json={"input": "solo"})
    assert len(r.json()["data"]) == 1


def test_embeddings_503_when_not_loaded(server_mod):
    server_mod._embedder = None
    client = TestClient(server_mod.app)
    r = client.post("/v1/embeddings", json={"input": ["a"]})
    assert r.status_code == 503


def test_rerank_sorts_and_applies_top_n(server_mod):
    server_mod._reranker = server_mod.CrossEncoder()
    client = TestClient(server_mod.app)
    r = client.post("/v1/rerank", json={"query": "q", "documents": ["d0", "d1", "d2"], "top_n": 2})
    results = r.json()["results"]
    assert len(results) == 2
    scores = [x["relevance_score"] for x in results]
    assert scores == sorted(scores, reverse=True)
    assert results[0]["index"] == 2  # điểm cao nhất là doc cuối


def test_rerank_empty_documents(server_mod):
    server_mod._reranker = server_mod.CrossEncoder()
    client = TestClient(server_mod.app)
    r = client.post("/v1/rerank", json={"query": "q", "documents": []})
    assert r.json()["results"] == []


_GB = 1024**3


def test_reranker_uses_leftover_vram(server_mod):
    # Ollama nạp trước, reranker lấy phần VRAM còn dư, embedding lấy phần còn lại sau cùng.
    assert server_mod.choose_device(free_vram_bytes=int(1.8 * _GB)) == "cuda"


def test_reranker_falls_back_to_cpu_when_vram_is_short(server_mod):
    assert server_mod.choose_device(free_vram_bytes=int(0.8 * _GB)) == "cpu"


def test_embedding_uses_gpu_when_ollama_leaves_enough_vram(server_mod):
    assert server_mod.choose_device(free_vram_bytes=3 * _GB) == "cuda"


def test_embedding_falls_back_to_cpu_when_vram_is_short(server_mod):
    # Không giành VRAM của Ollama: thiếu chỗ thì chạy CPU thay vì đẩy LLM ra CPU.
    assert server_mod.choose_device(free_vram_bytes=1 * _GB) == "cpu"


def test_embedding_runs_on_cpu_without_cuda(server_mod):
    assert server_mod.choose_device(free_vram_bytes=None) == "cpu"


def test_embedding_vram_cap_keeps_safety_margin(server_mod):
    fraction = server_mod.vram_fraction(free_vram_bytes=3 * _GB, total_vram_bytes=8 * _GB)
    assert 0 < fraction * 8 * _GB < 3 * _GB


class _FakeResponse:
    def __init__(self, models):
        import io
        import json

        self._buf = io.BytesIO(json.dumps({"models": models}).encode())

    def read(self, *a):
        return self._buf.read(*a)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_wait_for_ollama_returns_at_once_without_url(server_mod, monkeypatch):
    monkeypatch.setattr(server_mod, "WAIT_OLLAMA_URL", "")
    monkeypatch.setattr(server_mod.urllib.request, "urlopen", lambda *a, **k: 1 / 0)
    server_mod.wait_for_ollama_model()  # không gọi mạng


def test_wait_for_ollama_polls_until_model_listed(server_mod, monkeypatch):
    """Chọn thiết bị chỉ sau khi Ollama giữ model: lần 1 chưa lên, lần 2 rỗng, lần 3 có."""
    monkeypatch.setattr(server_mod, "WAIT_OLLAMA_URL", "http://ollama:11434")
    monkeypatch.setattr(server_mod, "WAIT_OLLAMA_MODEL", "qwen2.5:7b-instruct")
    monkeypatch.setattr(server_mod.time, "sleep", lambda s: None)
    answers = iter([OSError("refused"), [], [{"name": "qwen2.5:7b-instruct"}]])
    calls = []

    def fake_urlopen(url, timeout):
        calls.append(url)
        answer = next(answers)
        if isinstance(answer, Exception):
            raise answer
        return _FakeResponse(answer)

    monkeypatch.setattr(server_mod.urllib.request, "urlopen", fake_urlopen)
    server_mod.wait_for_ollama_model()
    assert calls == ["http://ollama:11434/api/ps"] * 3


def test_wait_for_ollama_gives_up_after_timeout(server_mod, monkeypatch):
    monkeypatch.setattr(server_mod, "WAIT_OLLAMA_URL", "http://ollama:11434")
    monkeypatch.setattr(server_mod, "WAIT_OLLAMA_MODEL", "m")
    monkeypatch.setattr(server_mod, "WAIT_OLLAMA_TIMEOUT", 0.0)
    monkeypatch.setattr(server_mod.urllib.request, "urlopen", lambda *a, **k: 1 / 0)
    server_mod.wait_for_ollama_model()  # hết giờ thì thoát, không treo


def test_embedding_vram_cap_leaves_room_for_activations(server_mod):
    # RTX 3060 Ti đo được: còn 1,59 GiB lúc nạp, trọng số fp16 1,08 GiB. Trần cũ (trừ 512 MiB)
    # cho đúng 1,09 GiB nên mọi đoạn dài đều CUDA out of memory.
    cap = server_mod.vram_fraction(int(1.59 * _GB), int(7.66 * _GB)) * 7.66 * _GB
    assert cap - 1.08 * _GB >= 200 * 1024**2


def test_embedding_on_gpu_encodes_one_text_at_a_time_and_frees_cache(server_mod, monkeypatch):
    # Lô 8 đoạn dài không vừa phần VRAM còn lại; bộ đệm giữ lại thì service kia hết chỗ.
    seen, freed = [], []

    class Embedder(server_mod.SentenceTransformer):
        def encode(self, texts, **k):
            seen.append(k.get("batch_size"))
            return super().encode(texts, **k)

    server_mod._embedder = Embedder()
    monkeypatch.setattr(server_mod, "_free_cached_vram", lambda: freed.append(1))
    client = TestClient(server_mod.app)
    monkeypatch.setattr(server_mod, "_device", "cuda")
    client.post("/v1/embeddings", json={"input": ["a", "b"]})
    monkeypatch.setattr(server_mod, "_device", "cpu")
    client.post("/v1/embeddings", json={"input": ["a", "b"]})
    assert seen == [1, 32]
    assert len(freed) == 1


def test_model_calls_never_run_concurrently(server_mod):
    # Hai lượt suy luận cùng lúc nhân đôi VRAM activation: xếp hàng.
    import threading
    import time

    running, overlap = [], []

    def work():
        running.append(1)
        overlap.append(len(running))
        time.sleep(0.02)
        running.pop()

    threads = [threading.Thread(target=server_mod._run_model, args=(work,)) for _ in range(4)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert max(overlap) == 1
