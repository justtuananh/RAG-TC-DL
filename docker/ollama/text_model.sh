#!/bin/sh
# Bảo đảm Ollama có model $1.
#
# Tên kết thúc bằng "-text" là bản chỉ văn bản (bỏ projector đọc ảnh, bớt ~1,1 GB VRAM, đo
# 2026-12-13), tạo từ model gốc; trọng số dùng chung blob, không tốn thêm đĩa:
#   qwen3.5:9b-iq4xs-text, qwen3.5:9b-q3km-text  <- GGUF của unsloth trên Hugging Face
#   <tên>-text                                   <- <tên> trong thư viện Ollama
# Tên khác thì chỉ tải về. windows/ollama_text.py làm cùng việc cho bản Windows.
set -eu
model=$1

ollama show "$model" >/dev/null 2>&1 && exit 0

gguf=hf.co/unsloth/Qwen3.5-9B-GGUF
case $model in
  qwen3.5:9b-iq4xs-text) source=$gguf:IQ4_XS ;;
  qwen3.5:9b-q3km-text) source=$gguf:Q3_K_M ;;
  *-text) source=${model%-text} ;;
  *) exec ollama pull "$model" ;;
esac

ollama show "$source" >/dev/null 2>&1 || ollama pull "$source"
modelfile=$(mktemp)
trap 'rm -f "$modelfile"' EXIT
case $source in
  hf.co/*)
    # GGUF của HF: chỉ lấy trọng số; RENDERER/PARSER để tắt được chế độ suy nghĩ.
    ollama show --modelfile "$source" | awk '/^FROM /{print; exit}' > "$modelfile"
    printf 'RENDERER qwen3.5\nPARSER qwen3.5\n' >> "$modelfile" ;;
  *)
    ollama show --modelfile "$source" |
      awk '/^LICENSE /{licence=1} !licence && /^FROM /{if (++n > 1) next} {print}' > "$modelfile" ;;
esac
ollama create "$model" -f "$modelfile"
