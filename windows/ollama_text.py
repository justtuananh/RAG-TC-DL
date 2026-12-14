"""Bản chỉ văn bản của model Ollama cho bản Windows (cùng quy tắc docker/ollama/text_model.sh)."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

_SUFFIX = "-text"
_GGUF = "hf.co/unsloth/Qwen3.5-9B-GGUF"
_GGUF_SOURCES = {
    "qwen3.5:9b-iq4xs-text": f"{_GGUF}:IQ4_XS",
    "qwen3.5:9b-q3km-text": f"{_GGUF}:Q3_K_M",
}


def source_of(model: str) -> str | None:
    """Model cần tải để tạo bản "-text"; ``None`` nếu ``model`` tải thẳng được."""
    if not model.endswith(_SUFFIX):
        return None
    return _GGUF_SOURCES.get(model, model[: -len(_SUFFIX)])


def text_modelfile(source: str, modelfile: str) -> str:
    """Modelfile chỉ văn bản từ ``ollama show --modelfile source``.

    Thư viện Ollama: bỏ dòng FROM thứ hai (projector), LICENSE giữ nguyên. GGUF của HF: chỉ lấy
    trọng số, thêm RENDERER/PARSER để tắt được chế độ suy nghĩ.
    """
    lines = modelfile.splitlines(keepends=True)
    if source.startswith("hf.co/"):
        weights = next(line for line in lines if line.startswith("FROM "))
        return f"{weights.rstrip()}\nRENDERER qwen3.5\nPARSER qwen3.5\n"
    kept, froms, licence = [], 0, False
    for line in lines:
        licence = licence or line.startswith("LICENSE ")
        if not licence and line.startswith("FROM "):
            froms += 1
            if froms > 1:
                continue
        kept.append(line)
    return "".join(kept)


def create_text_model(exe: Path, model: str, env: dict) -> None:
    """Tạo ``model`` từ model nguồn đã có trong Ollama."""
    source = source_of(model)
    shown = subprocess.run(
        [str(exe), "show", "--modelfile", source],
        env=env,
        check=True,
        capture_output=True,
        encoding="utf-8",
    ).stdout
    with tempfile.TemporaryDirectory() as tmp:
        modelfile = Path(tmp) / "Modelfile"
        modelfile.write_text(text_modelfile(source, shown), encoding="utf-8")
        subprocess.run([str(exe), "create", model, "-f", str(modelfile)], env=env, check=True)
