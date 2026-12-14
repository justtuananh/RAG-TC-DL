# Cấu hình LLM cho GPU 8 GB

Số đo ngày 2026-12-13 trên Modal L4, VRAM giới hạn còn đúng 8000 MiB (mô phỏng RTX 5060), Ollama 0.40.22.
**Chưa đo trên RTX 5060 thật**; số đo trên RTX 3060 Ti thật ở cuối tài liệu.

## Cấu hình mặc định: LLM, reranker và embedding đều trên GPU

| Thành phần | Giá trị | Đặt ở |
|---|---|---|
| LLM | `qwen3.5:9b-iq4xs-text` (IQ4_XS, không projector ảnh), `think: false`, `num_ctx` 8192 | `config/settings.yaml`, `docker-compose.yml` |
| `presence_penalty` | 1.5 | `llm.chat.presence_penalty` |
| Ollama | `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0` | `docker-compose.yml`, `windows/launcher.py` |
| Reranker | `bge-reranker-v2-m3` trên GPU, `reranking.batch_size` **4** | `config/settings.yaml` |
| Embedding | `bge-m3` trên **GPU** (`EMBED_DEVICE`, mặc định `cuda`) | `docker-compose.yml` |

Thứ tự nạp: Ollama, reranker, embedding. Reranker và embedding chỉ lên GPU khi còn
`GPU_MIN_FREE_MB` (1536) VRAM trống, không thì chạy CPU và ghi cảnh báo trong log.

## VRAM từng phương án (MiB trên 8000, reranker lô 4)

| `OLLAMA_MODEL` | LLM + reranker | + embedding GPU | Còn trống | Gold33 / đạt 150 câu | Ghi chú |
|---|---|---|---|---|---|
| `qwen3.5:9b-iq4xs-text` | 6390 | **7739** | 260 | 0,93 / 0,88 | mặc định; **rất sát** |
| `qwen3.5:9b-q3km-text` | 6046 | 7395 | 603 | 0,83 / 0,89 | dự phòng 1 |
| `qwen3.5:4b-text` | 4588 | 5937 | 2061 | 0,83 / 0,85 | dự phòng 2, token/s cao hơn |
| `qwen3.5:9b-text` (Q4_K_M) | 6830 | không đủ | 1168 | 0,93 / 0,87 | đặt `EMBED_DEVICE=cpu`; lô 8: 7002 (7,0 / 8,0 GB) |

Sai số: 150 câu khoảng ±5 điểm, nên các bản lượng tử hoá không phân biệt được với nhau.
Số đo chất lượng của IQ4_XS và Q3_K_M dùng `presence_penalty` 0, chưa đo lại ở 1.5.

**GPU kiêm luôn màn hình:** dùng IQ4_XS với `EMBED_DEVICE=cpu` (LLM + reranker 6390 MiB, còn ~1,6 GB
cho màn hình), hoặc chuyển sang `qwen3.5:4b-text` nếu muốn giữ embedding trên GPU.

## Bản chỉ văn bản

Compose tự tạo: healthcheck của service `ollama` chạy `docker/ollama/text_model.sh` rồi mới nạp model.
`make pull-model` và `./run.sh` dùng cùng script; bản Windows làm việc đó trong `windows/ollama_text.py`.

- `qwen3.5:9b-iq4xs-text`, `qwen3.5:9b-q3km-text`: tải `hf.co/unsloth/Qwen3.5-9B-GGUF`, chỉ giữ trọng số,
  thêm `RENDERER qwen3.5` / `PARSER qwen3.5` (cần để tắt chế độ suy nghĩ).
- `<tên>-text` khác: tải `<tên>`, bỏ dòng `FROM` thứ hai (projector) của modelfile.
- Tên không kết thúc bằng `-text`: tải thẳng.

Lần đầu cần mạng tới registry.ollama.ai hoặc huggingface.co. Máy đã có `.env` đặt `OLLAMA_MODEL`
thì giá trị đó vẫn thắng: xoá dòng đó để dùng mặc định mới.
Nếu lần đầu tải model quá 300 giây, reranker/embedding có thể chọn thiết bị trước khi Ollama nạp xong:
kiểm tra `docker compose exec ollama ollama ps` (phải 100% GPU), không thì `docker compose restart ollama`.

## Đo trên máy chủ thật (RTX 3060 Ti 8192 MiB, 2026-12-14, Ollama 0.40.13)

| Thành phần | VRAM (MiB) |
|---|---|
| LLM `qwen3.5:9b-iq4xs-text` (100% GPU, ctx 8192) | 4844 |
| Reranker | 1234–1320 |
| Embedding | 1234–1460 |
| Đỉnh: index 2494 chunk song song 6 câu hỏi | 7682 |

Lỗi gặp và đã sửa trong `docker/inference/server.py`: trần allocator của embedding (VRAM trống trừ
512 MiB) bằng đúng trọng số, mọi đoạn dài trả 500 CUDA OOM. Nay biên là 256 MiB, embedding trên GPU
chạy từng đoạn một, mỗi service chỉ suy luận một lượt mỗi lúc và trả bộ đệm sau mỗi lượt.
Embed lại 2494 chunk (song song với chat) mất 139 s.

Lúc nạp, embedding thấy 1,54–1,59 GiB trống, ngưỡng là `GPU_MIN_FREE_MB` 1536: **chỉ dư vài chục
MiB**. Có tiến trình khác dùng GPU thì embedding về CPU (log `embedding chạy CPU`), không lỗi.

## `llm.context.chars_per_token`

Giữ 2.5. Đếm bằng tokenizer `Qwen/Qwen3.5-9B` trên 182 ngữ cảnh thật (`num_ctx` 8192) của đợt đo:

| Ký tự/token | thấp nhất | p5 | trung vị |
|---|---|---|---|
| mọi ngữ cảnh | 2,24 | 2,31 | 2,84 |
| ngữ cảnh > 8000 ký tự (132) | 2,24 | 2,30 | 2,51 |

Cùng dữ liệu, tokenizer qwen2.5:7b cho 2,13 / 2,18 / 2,40: qwen3.5 tốn ít token hơn khoảng 5 %.
Prompt dài nhất đo được 7068 token, cộng `max_new_tokens` 1024 là 8092 ≤ 8192.
Phần dư chỉ 100 token: lịch sử hội thoại dài cùng ngữ cảnh dày LaTeX vẫn có thể vượt
(prompt của đợt đo là một lượt, không có lịch sử).

## Cần xác nhận trên RTX 5060

- VRAM thực của LLM + reranker (driver và hệ điều hành lệch vài trăm MiB) và `ollama ps` báo 100% GPU.
- Token/s và thời gian trả lời.
- Embedding thực sự lên GPU (log `embedding chạy trên cuda`): với IQ4_XS chỉ còn 260 MiB, driver của máy
  thật có thể làm thiếu chỗ.
- Index (`make index`, lô 8) không bị CUDA OOM khi embedding dùng chung GPU với LLM và reranker.
- Script tạo model chạy đúng trên Ollama thật (mới kiểm bằng `ollama` giả và `/api/show`).
