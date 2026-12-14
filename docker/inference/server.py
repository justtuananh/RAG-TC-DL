"""
Inference server — OpenAI-compatible embedding + reranking.

Endpoints:
  GET  /health
  POST /v1/embeddings   — input: str | list[str], model: str
  POST /v1/rerank       — query: str, documents: list[str], top_n: int, model: str

Env:
  EMBEDDING_MODEL      default: BAAI/bge-large-en-v1.5
  RERANKER_MODEL       default: BAAI/bge-reranker-v2-m3
  GPU_MIN_FREE_MB      default: 1536 — VRAM trống tối thiểu để model lên GPU, thiếu thì
                       chạy CPU (GPU ưu tiên Ollama, rồi reranker, rồi embedding)
  DEVICE               default: auto — "cpu" ép chạy CPU ngay (không chờ, không đụng VRAM);
                       "auto" chọn theo VRAM trống lúc nạp
  WAIT_OLLAMA_URL      (tuỳ chọn) chờ Ollama nạp xong model chat rồi mới chọn thiết bị,
                       để service này nạp thư viện SONG SONG với Ollama mà vẫn không
                       giành VRAM của nó
  WAIT_OLLAMA_MODEL    tên model chờ trong /api/ps (cùng giá trị OLLAMA_MODEL)
  WAIT_OLLAMA_TIMEOUT  default: 300 — hết giờ vẫn nạp (tự chọn CPU nếu VRAM không đủ)
  RERANKER_MAX_LENGTH  default: 1024 — token cap của cross-encoder; 512 cắt mất
                       nội dung section dài (đo được Q39/Q48 bị giáng hạng vì vậy)
  PORT                 default: 8000
"""

import os
import json
import logging
import threading
import time
import urllib.request
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer, CrossEncoder

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger(__name__)

EMBEDDING_MODEL     = os.getenv("EMBEDDING_MODEL", "BAAI/bge-large-en-v1.5")
RERANKER_MODEL      = os.getenv("RERANKER_MODEL",  "BAAI/bge-reranker-v2-m3")
RERANKER_MAX_LENGTH = int(os.getenv("RERANKER_MAX_LENGTH", "1024"))
MODE                = os.getenv("MODE", "embedding")
DEVICE              = os.getenv("DEVICE", "auto").lower()
WAIT_OLLAMA_URL     = os.getenv("WAIT_OLLAMA_URL", "").rstrip("/")
WAIT_OLLAMA_MODEL   = os.getenv("WAIT_OLLAMA_MODEL", "")
WAIT_OLLAMA_TIMEOUT = float(os.getenv("WAIT_OLLAMA_TIMEOUT", "300"))

_embedder: SentenceTransformer | None = None
_reranker: CrossEncoder | None = None
_device = "cpu"  # thiết bị đã chọn lúc nạp
_model_lock = threading.Lock()


# Chia GPU 8 GB theo thứ tự nạp: Ollama trước (chiếm trọn phần nó cần), rồi reranker,
# rồi embedding (docker-compose cho mỗi service chờ service trước healthy). Mỗi service
# lên GPU chỉ khi phần VRAM còn dư đủ cho model fp16 (~1,1 GB) + CUDA context +
# activation, không thì chạy CPU: không bao giờ giành VRAM của Ollama.
GPU_MIN_FREE_MB = int(os.getenv("GPU_MIN_FREE_MB", "1536"))
# Chừa lại cho CUDA context của tiến trình này (nằm ngoài allocator của PyTorch). 512 MiB để trần
# của embedding trên RTX 3060 Ti vừa đúng bằng trọng số, mọi đoạn dài đều CUDA OOM (đo 2026-12-14).
_VRAM_SAFETY_MARGIN_BYTES = 256 * 1024**2


def choose_device(free_vram_bytes: int | None) -> str:
    """Lên GPU khi VRAM còn dư đủ (None = không có CUDA), không thì CPU."""
    if free_vram_bytes is None:
        return "cpu"
    return "cuda" if free_vram_bytes >= GPU_MIN_FREE_MB * 1024**2 else "cpu"


def vram_fraction(free_vram_bytes: int, total_vram_bytes: int) -> float:
    """Trần VRAM cho allocator PyTorch: phần còn trống trừ biên an toàn, không lấn Ollama."""
    return max(free_vram_bytes - _VRAM_SAFETY_MARGIN_BYTES, 0) / total_vram_bytes


def _free_cached_vram() -> None:
    import torch
    torch.cuda.empty_cache()


def _run_model(call):
    """Một lượt suy luận mỗi lần (chạy song song thì VRAM activation nhân lên), xong thì trả bộ đệm."""
    with _model_lock:
        try:
            return call()
        finally:
            if _device == "cuda":
                _free_cached_vram()


def wait_for_ollama_model() -> None:
    """Chờ Ollama giữ model chat trên GPU (có trong /api/ps) trước khi đo VRAM trống.

    Chọn thiết bị trước lúc đó sẽ thấy VRAM chưa bị Ollama chiếm và giành mất phần
    của nó (đo 2026-11-10: LLM tụt còn 76% GPU). Hết giờ thì thôi chờ: ``choose_device``
    vẫn tự về CPU khi VRAM không đủ."""
    if not WAIT_OLLAMA_URL or not WAIT_OLLAMA_MODEL:
        return
    deadline = time.monotonic() + WAIT_OLLAMA_TIMEOUT
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"{WAIT_OLLAMA_URL}/api/ps", timeout=3) as resp:
                names = [m.get("name") for m in json.load(resp).get("models", [])]
            if WAIT_OLLAMA_MODEL in names:
                log.info("Ollama đã nạp %s - chọn thiết bị", WAIT_OLLAMA_MODEL)
                return
        except Exception:  # noqa: BLE001 - Ollama chưa lên: thử lại
            pass
        time.sleep(0.5)
    log.warning("Hết %.0f s chờ Ollama nạp %s - chọn thiết bị theo VRAM hiện có",
                WAIT_OLLAMA_TIMEOUT, WAIT_OLLAMA_MODEL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _embedder, _reranker, _device
    import torch
    if DEVICE != "cpu":
        wait_for_ollama_model()
    cuda = torch.cuda.is_available() and DEVICE != "cpu"
    free, total = torch.cuda.mem_get_info() if cuda else (None, None)
    device = _device = choose_device(free)
    if cuda:
        log.info("GPU: %s, VRAM trống %.2f / %.2f GB -> %s chạy trên %s",
                 torch.cuda.get_device_name(0), free / 1024**3, total / 1024**3, MODE, device)
    if device == "cuda":
        torch.cuda.set_per_process_memory_fraction(vram_fraction(free, total))
    else:
        log.warning("%s chạy CPU: VRAM trống không đủ %d MB (Ollama được ưu tiên GPU)",
                    MODE, GPU_MIN_FREE_MB)
    # fp16 trên GPU: giảm ~một nửa VRAM so với fp32 mặc định của sentence-transformers.
    model_kwargs = {"torch_dtype": torch.float16} if device == "cuda" else None
    if MODE == "reranker":
        log.info("Loading reranker: %s on %s (max_length=%d, fp16=%s)", RERANKER_MODEL, device, RERANKER_MAX_LENGTH, device == "cuda")
        _reranker = CrossEncoder(RERANKER_MODEL, max_length=RERANKER_MAX_LENGTH, device=device, model_kwargs=model_kwargs)
        log.info("Reranker ready")
    else:
        log.info("Loading embedding model: %s on %s (fp16=%s)", EMBEDDING_MODEL, device, device == "cuda")
        _embedder = SentenceTransformer(EMBEDDING_MODEL, device=device, model_kwargs=model_kwargs)
        log.info("Embedding model ready (dim=%d)", _embedder.get_sentence_embedding_dimension())
    yield


app = FastAPI(title="secai-inference", lifespan=lifespan)


# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    model = RERANKER_MODEL if MODE == "reranker" else EMBEDDING_MODEL
    return {"status": "ok", "mode": MODE, "model": model}


# ── Embeddings ────────────────────────────────────────────────────────────────

class EmbeddingRequest(BaseModel):
    input: str | list[str]
    model: str = EMBEDDING_MODEL
    encoding_format: str = "float"


class EmbeddingObject(BaseModel):
    object: str = "embedding"
    index: int
    embedding: list[float]


class EmbeddingResponse(BaseModel):
    object: str = "list"
    model: str
    data: list[EmbeddingObject]
    usage: dict[str, Any] = {}


@app.post("/v1/embeddings", response_model=EmbeddingResponse)
def embed(req: EmbeddingRequest):
    if _embedder is None:
        raise HTTPException(503, "Embedding model not loaded (wrong MODE?)")
    texts = [req.input] if isinstance(req.input, str) else req.input
    # GPU chỉ còn vài trăm MiB: mỗi lần một đoạn, đoạn dài nhất (~8k token) vẫn vừa.
    batch_size = 1 if _device == "cuda" else 32
    vecs = _run_model(lambda: _embedder.encode(
        texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=False))
    data = [EmbeddingObject(index=i, embedding=v.tolist()) for i, v in enumerate(vecs)]
    return EmbeddingResponse(model=req.model, data=data, usage={"prompt_tokens": sum(len(t.split()) for t in texts)})


# ── Rerank ────────────────────────────────────────────────────────────────────

class RerankRequest(BaseModel):
    query: str
    documents: list[str]
    top_n: int | None = None
    model: str = RERANKER_MODEL
    return_documents: bool = False


class RerankResult(BaseModel):
    index: int
    relevance_score: float
    document: dict[str, str] | None = None


class RerankResponse(BaseModel):
    model: str
    results: list[RerankResult]
    usage: dict[str, Any] = {}


@app.post("/v1/rerank", response_model=RerankResponse)
def rerank(req: RerankRequest):
    if _reranker is None:
        raise HTTPException(503, "Reranker model not loaded (wrong MODE?)")
    if not req.documents:
        return RerankResponse(model=req.model, results=[])

    pairs = [(req.query, doc) for doc in req.documents]
    scores = _run_model(lambda: _reranker.predict(pairs, show_progress_bar=False)).tolist()

    top_n = req.top_n if req.top_n and req.top_n > 0 else len(req.documents)
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_n]

    results = [
        RerankResult(
            index=idx,
            relevance_score=float(score),
            document={"text": req.documents[idx]} if req.return_documents else None,
        )
        for idx, score in ranked
    ]
    return RerankResponse(model=req.model, results=results)


if __name__ == "__main__":
    import uvicorn
    # Bản Docker cần 0.0.0.0; bản native đặt HOST=127.0.0.1 để không mở ra LAN.
    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8000")))
