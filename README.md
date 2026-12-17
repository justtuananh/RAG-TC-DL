# RAG-TC-DL

Trợ lý tra cứu quy trình kiểm định (QTKĐ) bằng tiếng Việt, chạy hoàn toàn offline.

- **Hỏi đáp:** trả lời kèm trích dẫn nguồn, công thức hiển thị đúng như tài liệu gốc.
- **Tính toán:** phiếu tính để model lập phiếu còn mã tất định kiểm số và tính; công thức tài liệu chỉ dùng bản đã được quản trị phê duyệt. LLM không tự tạo phép tính.
- **Tài liệu:** tải lên `.docx`, `.doc`, `.pdf`; công thức MathType / Equation Editor được bóc thành LaTeX.
- **Phân loại câu hỏi (tuỳ chọn):** mô hình Quyet-Small đã fine-tune xếp câu hỏi vào nhóm dữ liệu cần tra (văn bản, danh mục, tài liệu thiết bị, tính toán) trước khi tìm kiếm; **bật mặc định** (`QUYET_ENABLED=true`), thiếu mô hình thì tự tắt.

Lần cài đầu cần mạng để tải thư viện và model; sau đó vận hành offline.
Windows không dùng Docker: xem [`windows/HUONG-DAN-CAI-DAT.md`](windows/HUONG-DAN-CAI-DAT.md).

## Thành phần

| Dịch vụ | Cổng | Vai trò |
|---|---|---|
| Frontend (React, nginx) | 3000 | Chat, tài liệu, rà soát và duyệt công thức |
| API (FastAPI) | 8080 | Chat SSE, tài liệu, đăng nhập, sổ công thức |
| Ollama (`qwen3.5:9b-iq4xs-text`, GPU) | 11434 | Sinh câu trả lời; `num_ctx` 8192, KV cache q8_0 |
| Embedding (`bge-m3`, GPU) / Reranker (`bge-reranker-v2-m3`, GPU) | 8010 / 8011 | Truy hồi |
| Qdrant | 6333 (chỉ local) | Vector store |
| PostgreSQL | 5432 | Tài khoản, tài liệu, số QTKĐ |
| Quyet-Small (trong API, CPU, tuỳ chọn) | - | Phân loại câu hỏi; **bật mặc định**, trọng số ở `models/quyet-qtkd/` |

Mọi tham số nằm trong `config/settings.yaml`; biến trong `.env` ghi đè theo mẫu `${TÊN:-mặc_định}`.

## Cài đặt (Docker)

Yêu cầu: Docker Compose v2 kèm buildx/BuildKit (Dockerfile dùng `RUN --mount`; Arch: `pacman -S docker-buildx`), GPU NVIDIA **8 GB VRAM** + Container Toolkit (đích: RTX 5060 8 GB), RAM ≥ 16 GB, ~40 GB ổ đĩa.

```bash
cp .env.example .env              # đặt QDRANT_API_KEY (bắt buộc); production: JWT_SECRET_KEY, POSTGRES_PASSWORD
mkdir -p .formula-registry build/spike_a

docker compose up -d ollama
make pull-model                                              # tải GGUF IQ4_XS (~6 GB) và tạo bản `-text`; cần .venv-dev
docker compose up -d --build                                 # lần đầu 10–20 phút

make db-upgrade                                              # tạo bảng (compose không tự chạy migration)
docker compose exec api python scripts/create_admin.py      # tài khoản quản trị đầu tiên
```

`make pull-model` đọc tên model từ `models.llm_chat` rồi chạy `docker/ollama/text_model.sh` trong container Ollama:
tải `hf.co/unsloth/Qwen3.5-9B-GGUF:IQ4_XS`, chỉ giữ trọng số (bỏ projector đọc ảnh, bớt ~1,1 GB VRAM) và tạo `qwen3.5:9b-iq4xs-text`.
Bỏ bước này cũng được: healthcheck của service `ollama` tự chạy script đó ở lần khởi động đầu (cần mạng; tối đa vài phút tới 10 phút).

Bộ phân loại câu hỏi **bật mặc định** (`QUYET_ENABLED=true`) nhưng không kèm mô hình.
Để nó chạy: có thư mục `models/quyet-qtkd/` (~1,3 GB, không có trong git, mount vào API), chép từ máy đã huấn luyện hoặc tự huấn luyện (mục "Phân loại câu hỏi" bên dưới), rồi `docker compose restart api`.
Không có nó, nhánh danh mục 877 trả lời thay cả câu hỏi nội dung ("chu kỳ bao lâu", "độ ẩm bao nhiêu"): bộ 116 câu kiểm định viên 2026-12-17 đúng 66/116 khi tắt, 95/116 khi bật.
Thiếu thư mục hoặc gói `quyet` thì bước phân loại tự tắt, chat vẫn chạy như cũ.

Mở http://localhost:3000 và đăng nhập.

| Biến `.env` | Ghi chú |
|---|---|
| `QDRANT_API_KEY` | Bắt buộc. Sinh: `python3 -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `JWT_SECRET_KEY` | Bắt buộc khi `APP_ENV=production` (≥ 32 byte); để trống khi dev |
| `POSTGRES_PASSWORD` | Production phải đổi khỏi mặc định |
| `APP_UID`, `APP_GID` | Linux: theo `id -u` / `id -g` nếu khác 1000 |
| `OLLAMA_MODEL` | Tuỳ chọn; để trống thì dùng `models.llm_chat` (`qwen3.5:9b-iq4xs-text`). Phương án dự phòng: `qwen3.5:9b-q3km-text`, `qwen3.5:4b-text` |
| `EMBED_DEVICE` | Mặc định `cuda`; đặt `cpu` khi GPU kiêm màn hình |

## Cờ tính năng

Cờ tính năng đọc từ biến môi trường trong `.env` (hoặc môi trường tiến trình), ghi đè mặc định `${TÊN:-mặc_định}` trong `config/settings.yaml`; sửa xong chạy `docker compose up -d api` (hoặc `docker compose restart api`). **Giá trị đã đặt trong `.env` cũ luôn thắng mặc định**: xóa dòng cũ hoặc đặt lại `true`/`false` nếu muốn theo mặc định mới.

| Biến | Mặc định | Tác dụng | Khi nào bật / tắt | Lưu ý, rủi ro |
|---|---|---|---|---|
| `CALC_EXTENDED_UNITS` | `true` (**bật**) | Quy đổi đơn vị thuần túy dùng bảng mở rộng `query/units.py`: psi, mbar, mmHg, `kg/cm²` (hiểu là kgf/cm²), °C/°F, `mPa.s`, `r/min` ↔ Hz, `mm/min`, `m3/h`, `L/min`… Trả lời tất định, không qua LLM. | Để `true` (mặc định) cho câu quy đổi thông thường. Đặt `false` để quay lại bảng cơ bản cũ. | Chỉ áp dụng câu quy đổi thuần túy (một số liệu, một đơn vị nguồn, một đơn vị đích); câu có đại lượng thứ hai hoặc nêu phép kiểm định không bị bắt. |
| `CALC_PHIEU_ENABLED` | `true` (**bật**) | Phiếu tính trong chat (`query/phieu/`): model chỉ lập phiếu JSON (phép, số, đơn vị, trích), mã tất định kiểm lại từng số/đơn vị rồi tính bằng Decimal, hỏi lại khi thiếu số hoặc từ chối khi không chắc; thay nhánh công thức cũ khi bật. Gồm phép cơ bản, kết luận Đạt/Không đạt khi có nguồn giới hạn, và công thức tài liệu đã duyệt. | Để `true` (mặc định). Đặt `false` để quay lại đường cũ `basic_calc` / `approved_formula` / `calculation_guide` như trước. | Câu có số/động từ tính gọi thêm model nên chậm hơn câu tra cứu có số (đo ~4,1 → 5,5 s); model lỗi hoặc không lập được phiếu thì rơi về đường cũ. Công thức tài liệu chỉ dùng bản đã duyệt (xem `CALC_UNREVIEWED_FORMULAS`). Số đo mới nhất: `calc_ui` dev 29/57, kín 24/53; `calc` dev 32/66 (chỉ tiêu ≥ 40/66 **chưa đạt**), kín 13/28. |
| `CALC_UNREVIEWED_FORMULAS` | `false` (**tắt**) | Khi bật, thêm công thức chưa được người duyệt nhưng đã qua kiểm máy M1–M6 vào danh mục của phiếu tính; câu trả lời luôn mở đầu bằng dòng ⚠ «CHƯA được người duyệt» và `done.unreviewed`. | Giữ `false`; **chỉ bật sau khi duyệt tay công thức** (và chấp nhận nhãn cảnh báo). | Rủi ro chọn nhầm công thức cùng họ (`E`/`EFD`, `Δ`/`δ`…) hoặc công thức có hằng số/đơn vị chưa chắc; bản thân kiểm máy không thay thế phê duyệt chuyên môn. |
| `KB_ENABLED` | `false` (**tắt**) | Bảng tri thức đã duyệt (`kb_*`) trả lời trước RAG bằng câu mẫu, không qua LLM. | Chỉ bật khi dữ liệu bảng đã được duyệt trên trang «Bảng tri thức» và `make kb-eval` đạt 0 khớp nhầm; chưa đủ dữ liệu/duyệt thì để tắt. | Cần migration 019; dòng nháp không được dùng (trừ `KB_ALLOW_DRAFT`). Cổng nghiệm thu đạt trên 30 dòng mẫu nhưng chưa bật cho người dùng. |
| `KB_ALLOW_DRAFT` | `false` (**tắt**) | Cho bảng tri thức dùng cả dòng nháp/chờ duyệt; `make kb-eval` cũng đặt biến này khi chấm. | Chỉ bật trong môi trường thử/eval; production để `false`. | Rủi ro: trả câu chưa được duyệt cho người dùng. |
| `QUYET_ENABLED` | `true` (**bật**) | Bộ phân loại câu hỏi Quyet-Small chạy CPU (~1,3 GB RAM); cần `models/quyet-qtkd/` (không có trong git) và gói `quyet`. | Giữ `true`: đã bỏ bước phân loại khỏi luồng chat chính nhưng vẫn là cổng chặn nhánh danh mục 877 cho nhóm `van_ban`/`tinh_toan`; tắt nó thì danh mục 877 trả lời thay câu hỏi nội dung. | Thiếu mô hình/gói `quyet` thì tự tắt và ghi cảnh báo, chat chạy như cũ; bật cần tải thêm mô hình và thời gian khởi động. |
| `AUTH_ENABLED` | `true` (**bật**) | Bắt buộc đăng nhập mọi route API trừ `/api/health` và `/api/auth/login`; phân vai trò `viewer`/`admin`. | Để `true` khi mở mạng/production; chỉ tắt cho thử nghiệm cục bộ. | Tắt = mọi người dùng là quản trị viên cục bộ, không cần đăng nhập — rủi ro toàn quyền. |
| `ROUTING_LOG_ENABLED` | `true` (**bật**) | Ghi mỗi câu hỏi qua API một dòng vào `chat_route_log` (nhánh, handler đã xét, tài liệu, cờ kiểm tra, thời gian) và dọn dòng cũ hơn 180 ngày. | Tắt nếu không muốn lưu nhật ký định tuyến. | Cần migration 020; lỗi ghi log không làm hỏng câu trả lời. |
| `ROUTING_LOG_STORE_QUESTION` | `true` (**bật**) | Lưu nguyên văn câu hỏi trong `chat_route_log`. | Đặt `false` nếu câu hỏi có thể chứa nội dung nhạy cảm; khi đó chỉ lưu metadata. | Chỉ có tác dụng khi `ROUTING_LOG_ENABLED=true`. |
| `NUMBER_CHECK_PAIR_MODE` | `warn` | Kiểm cặp số–đơn vị trong câu trả lời LLM: `warn` chỉ ghi log cặp chưa thấy, `enforce` coi là số lạ. | Để `warn` khi vận hành mới; dùng `enforce` khi muốn siết kiểm số. | `enforce` có thể thay câu trả lời bằng hướng dẫn nếu đơn vị/bảng chưa khai trong `llm.number_check.units`. |
| `KB_SOURCE` | `db` | Nguồn bảng tri thức: `db` (bảng `kb_*`) hoặc `files` (đọc các JSON trong `config/kb/`). | `db` khi dùng PostgreSQL; `files` cho eval/không có DB. | Chỉ có tác dụng khi `KB_ENABLED=true`. |

Một số công tắc RAG/LLM nằm thẳng trong `config/settings.yaml` (không có biến môi trường riêng; sửa rồi khởi động lại API):

| Khóa | Mặc định | Tác dụng |
|---|---|---|
| `calc.enabled` | `true` | Bật nhánh tính toán trong chat |
| `calc.convert_enabled` | `true` | Quy đổi đơn vị thuần túy tất định, không qua LLM |
| `llm.rewrite.enabled` | `true` | Viết lại câu tiếp theo thiếu chủ ngữ thành câu độc lập trước truy hồi |
| `llm.multi_document.enabled` | `true` | Trả lời chung trước rồi chỉ hỏi riêng tài liệu chưa được trích dẫn |
| `llm.multi_document.extractive_enabled` | `true` | Dùng đoạn trích thay cho câu sinh khi đủ phủ từ khóa |
| `llm.number_check.enabled` | `true` | Đối chiếu số liệu trong câu trả lời với ngữ cảnh nguồn |
| `llm.citation.enabled` | `true` | Gắn khối «Nguồn:» tất định khi câu trả lời thiếu trích dẫn |
| `faq.enabled` | `false` | Bộ câu hỏi–đáp nạp sẵn trả lời trước mọi nhánh |
| `doc_summary.enabled` | `true` | Sinh và dùng tóm tắt tài liệu đã được duyệt (`generate_on_ingest`, `use_in_chat`) |

Các biến môi trường còn lại (kết nối, model, cổng, đường dẫn…) xem `.env.example` và `config/settings.yaml`.

Máy không có GPU NVIDIA: chạy Ollama native, đặt `OLLAMA_URL=http://host.docker.internal:11434/v1/chat/completions` (API tự chuyển sang `/api/chat`), bỏ khối `deploy.resources` trong `docker-compose.yml`. Embedding và reranker tự về CPU khi thiếu VRAM, nhưng chấm lại 60 ứng viên trên CPU chậm (~54 s mỗi câu).

## GPU 8 GB: VRAM

Cả ba model nằm trên GPU, nạp theo thứ tự Ollama → reranker (lô 4) → embedding; reranker và embedding chỉ lên GPU khi còn ≥ `GPU_MIN_FREE_MB` (1536 MiB) VRAM trống, không thì chạy CPU (log `embedding chạy CPU`).

| Phép đo | VRAM |
|---|---|
| LLM + reranker + embedding (Modal L4 giới hạn 8000 MiB, mô phỏng 5060) | 7739 / 8000 MiB (~7,5 GiB), còn trống 260 MiB |
| Đỉnh trên RTX 3060 Ti 8 GB thật: index 2494 chunk song song 6 câu hỏi | 7682 MiB |

Rất sát giới hạn. **Chưa đo trên RTX 5060 thật.** Số liệu, phương án dự phòng (Q3_K_M, 4B) và cách chuyển: [`docs/GPU_8GB.md`](docs/GPU_8GB.md).

## Nạp tài liệu

- **Giao diện:** Tài liệu → Tải lên → Xử lý.
- **CLI** (cùng đường với giao diện, nhận cả thư mục):

  ```bash
  python scripts/ingest_cli.py TC_DL/ --user admin                # API local, hỏi mật khẩu
  python scripts/ingest_cli.py ~/qtkd/ --ssh user@host --ssh-pass-file ~/.pw --user admin
  ```

Mỗi số QTKĐ chỉ giữ một phiên bản: bản ban hành mới hơn thắng, bản cũ thành `superseded`.

## Công thức: rà soát, duyệt, tính

Mặc định `CALC_PHIEU_ENABLED=true`: chat dùng phiếu tính cho phép tính cơ bản và công thức tài liệu **đã duyệt** (công thức chưa duyệt chỉ vào danh mục khi bật `CALC_UNREVIEWED_FORMULAS`, mặc định tắt).

Tài liệu → chọn DOCX → **Công thức và phê duyệt**.

1. Hệ thống tự tạo bản nháp cho mỗi công thức: cách tính, đại lượng, ý nghĩa và đơn vị lấy từ phần "trong đó" của tài liệu.
2. Quản trị mở **Chỉnh sửa** và làm đủ 5 bước có đánh dấu ✓: công thức (sửa trực quan nếu đọc sai), cách tính, đại lượng, điều kiện áp dụng, một ca kiểm tra.
3. Công thức chỉ là ký hiệu nhắc lại thì **Bỏ qua** (✕); khôi phục được.
4. Quản trị đối chiếu tài liệu gốc rồi **Duyệt**; máy chủ chạy lại ca kiểm tra trước khi chấp nhận.
5. Công thức đã duyệt dùng được trong **Tính thử** và trong chat ("Tính … với …").

Sửa định nghĩa thu hồi phê duyệt; đổi hoặc xoá tài liệu nguồn làm công thức hết hiệu lực.
Nhật ký duyệt không thay thế phê duyệt chuyên môn.

## Phân loại câu hỏi (Quyet-Small, bật mặc định)

Mặc định `QUYET_ENABLED=true` nhưng không kèm mô hình; chỉ chạy khi đã có `models/quyet-qtkd/`.
Khi bật, trước khi tìm kiếm, API cho mô hình Quyet-Small (328M tham số, chạy CPU, khoảng 1 giây/câu) phân loại câu hỏi theo hai tầng.
Mô hình chỉ chọn nhãn trong danh sách cố định, không sinh văn bản và không đưa ra kết luận đạt/không đạt.

| Nhóm (tầng 1) | Dữ liệu cần tra | Dạng câu hỏi (tầng 2) |
|---|---|---|
| `van_ban` | TCVN, QTKĐ, QTHC, ĐLVN | `noi_dung` (khái niệm, quy định), `yeu_cau_chuan` (chuẩn mẫu phải có thông số thế nào) |
| `danh_muc` | Bảng kê theo 877 | `quy_trinh`, `chuan_cho_thiet_bi`, `liet_ke_quy_trinh`, `liet_ke_chuan`, `nang_luc` |
| `thiet_bi` | Tài liệu hướng dẫn thiết bị (`A_*`) | `thong_so`, `van_hanh`, `sua_chua` |
| `tinh_toan` | Bộ tính / công thức đã duyệt | - |
| `khac` | Ngoài lĩnh vực | - |

Hiện kết quả phân loại dùng để chặn một lỗi: câu hỏi `van_ban` hoặc `tinh_toan` có độ tin cậy từ `intent_model.min_confidence` (0,6) không bị danh mục 877 trả lời thay.
Nhãn, mô tả và ngưỡng nằm trong `intent_model:` của `config/settings.yaml`; tắt bằng `QUYET_ENABLED=false` (mặc định bật).
Đổi nhãn hoặc mô tả thì phải huấn luyện lại.

Kết quả hiện tại trên bộ chấm giữ riêng 173 câu (68 câu kiểm định viên + câu tự soạn, không dùng để huấn luyện):
đúng nhóm 97,7%, đúng nhãn đầy đủ 94,8%; mô hình gốc chưa fine-tune đạt 62,4% và 48,5%.

Huấn luyện cần GPU NVIDIA và một venv riêng có torch CUDA (`.venv-dev` giữ torch CPU cho runtime).
Tắt các container trước khi huấn luyện để giải phóng VRAM (`docker compose stop`), mỗi epoch khoảng 2 phút trên RTX 5060.

```bash
python3.11 -m venv .venv-train
.venv-train/bin/pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
.venv-train/bin/pip install -r requirements-quyet.txt pydantic PyYAML python-dotenv   # chỉ đủ cho huấn luyện

.venv-train/bin/python -m intent_training.train          # ghi models/quyet-qtkd/ (kèm training_meta.json)
.venv-dev/bin/python -m intent_training.evaluate         # chấm trên intent_training/data/test.jsonl
.venv-dev/bin/python -m intent_training.evaluate --model chinhnc/Quyet-1.0-Small   # mô hình gốc để so
.venv-dev/bin/python -m intent_training.entities         # làm mới thực thể từ sổ đăng ký 877 (cần Postgres)
```

Dữ liệu huấn luyện: câu hỏi thật trong `intent_training/data/train_real.jsonl` và câu sinh theo mẫu từ thực thể thật của sổ đăng ký (`intent_training/synth.py`).
Không thêm câu của `test.jsonl` vào dữ liệu huấn luyện; `make check` có test chặn việc này.
Mô hình gốc `chinhnc/Quyet-1.0-Small` theo giấy phép Apache-2.0: giữ `LICENSE` và `NOTICE` trong thư mục mô hình khi chép sang máy khác.

## Vận hành

| Lệnh | Tác dụng |
|---|---|
| `make start` / `make down` | Chạy / dừng (giữ dữ liệu) |
| `make logs` / `make status` | Log API / trạng thái container |
| `make rebuild` | Build lại sạch |
| `make index` / `make reindex` | Index Markdown trong `build/spike_a/` vào Qdrant |

Cần sao lưu: `TC_DL/` (tài liệu gốc), `.formula-registry/` (sổ công thức), `qdrant_storage/`, `build/spike_a/`, volume `postgres_storage`, và `models/quyet-qtkd/` nếu dùng bộ phân loại (tuỳ chọn).

| Lỗi | Xử lý |
|---|---|
| `qtkd-ollama` unhealthy, `dependency failed to start` | Model chưa tải xong (cần mạng tới huggingface.co): `make pull-model` rồi `docker compose up -d` |
| `relation "app_user" does not exist` | Chưa chạy `make db-upgrade` |
| Build chết với `EOF` / `ReadTimeoutError` | `COMPOSE_PARALLEL_LIMIT=1 docker compose up -d --build`, chạy lại |
| `api` không lên | `docker compose logs api`; production thiếu `JWT_SECRET_KEY` hoặc còn mật khẩu mặc định |
| Chat chậm | Ollama chạy một phần trên CPU: `docker compose exec ollama ollama ps` phải báo `100% GPU`; không thì `docker compose restart ollama`, kiểm tra VRAM bằng `nvidia-smi` |
| Log `embedding chạy CPU` / `reranker chạy CPU` | Không đủ VRAM trống lúc nạp (ngưỡng 1536 MiB): đóng tiến trình khác dùng GPU rồi khởi động lại service, hoặc chọn phương án nhỏ hơn trong `docs/GPU_8GB.md` |
| `.env` cũ còn `OLLAMA_MODEL=qwen2.5:7b-instruct` | Giá trị trong `.env` thắng mặc định: xoá dòng đó rồi `make pull-model` |
| Câu trả lời cụt hoặc mất nguồn khi hội thoại dài | Prompt vượt `num_ctx` 8192 thì Ollama cắt; mở hội thoại mới |
| Log `Không nạp được mô hình phân loại câu hỏi Quyet` (khi `QUYET_ENABLED=true`, mặc định) | Thiếu `models/quyet-qtkd/` hoặc gói `quyet`; chat vẫn chạy, chép mô hình vào rồi khởi động lại API (hoặc để `QUYET_ENABLED=false`) |
| Huấn luyện chạy rất chậm, GPU 0% | Đang dùng torch CPU: chạy bằng `.venv-train`, kiểm tra `torch.cuda.is_available()` |

## Phát triển

```bash
python3.12 -m venv .venv-dev
.venv-dev/bin/python -m pip install -r requirements-app.txt -r requirements-dev.txt
.venv-dev/bin/python -m pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
.venv-dev/bin/python -m pip install -r requirements-quyet.txt   # bộ phân loại câu hỏi (mặc định bật)
(cd frontend && npm ci)
./run.sh --no-docker            # api :8080 + Vite :5173 (các dịch vụ model vẫn chạy bằng Docker)
```

Bóc công thức chạy tay cần Ruby + gem `mathtype_to_mathml` và LibreOffice có `libreoffice-math` (đã có trong image):
`python -m ingestion.spike_a` → `build/spike_a/*.md` + `extraction_report.json`.

## Kiểm thử

```bash
make check            # lint + guard độ trung thực công thức + unit test (không cần Docker)
cd frontend && npm run typecheck && npm run lint && npm run test && npm run build
make eval             # truy hồi, 55 câu; đạt khi recall@5 ≥ 0.85 (cần các dịch vụ)
make answer-eval      # chất lượng câu trả lời (cần Ollama)
```

Gần nhất: recall@5 = 1.000, MRR 0.876 (2026-06-11). Lịch sử: [`result_eval.md`](result_eval.md).

## Tài liệu

- [`CLAUDE.md`](CLAUDE.md): kiến trúc và quy ước mã nguồn
- [`docs/PLAN.md`](docs/PLAN.md): thiết kế
- [`docs/FORMULA_DRAFT_APPROVAL.md`](docs/FORMULA_DRAFT_APPROVAL.md): quy trình duyệt công thức
- [`frontend/README.md`](frontend/README.md), [`windows/README.md`](windows/README.md)
