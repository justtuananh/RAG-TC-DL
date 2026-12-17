# Bàn giao: cài đặt và vận hành RAG-TC-DL

Tài liệu cho bên nhận tự cài và dùng hệ thống tra cứu quy trình kiểm định (QTKĐ). Mã nguồn công khai trên GitHub (nhánh `main`).
**Dữ liệu vận hành (tài liệu đã duyệt, sổ công thức, chỉ mục) không nằm trong git**: bên giao chuyển riêng một gói `.tar` (mục 5).
Mọi lệnh chạy ở thư mục gốc của bản clone, trên Linux.

## 1. Yêu cầu máy

| | Tối thiểu | Ghi chú |
|---|---|---|
| GPU | NVIDIA **8 GB VRAM** (đích: RTX 5060 8 GB; đã chạy trên RTX 3060 Ti 8 GB) | Ba model chạy chung trên GPU, còn dư rất ít (≈ 260 MiB). Chưa đo trên RTX 5060 thật. GPU kiêm màn hình: xem `docs/GPU_8GB.md` |
| Driver | NVIDIA ≥ 570 (CUDA 12.8; RTX 50xx cần bản này) | `nvidia-smi` phải chạy |
| Docker | Docker Engine + **Compose v2** + **buildx** + **NVIDIA Container Toolkit** | Kiểm: `docker compose version`, `docker run --rm --gpus all ubuntu nvidia-smi` |
| RAM | ≥ 16 GB | |
| Ổ đĩa | ≥ 60 GB trống | Image dựng ~35 GB (api 14 GB, embedding 19 GB, reranker 15 GB, dùng chung layer), Ollama ~6 GB, dữ liệu ~0,3 GB |
| Mạng | Lần cài đầu: Docker Hub, PyPI, pytorch.org, huggingface.co, rubygems | Sau khi cài xong vận hành **offline** |
| Công cụ host | `git`, `make`, `python3`, `curl` | Không cần cài thư viện Python trên host |

Không có GPU NVIDIA: không có đường cài trọn gói (xem cuối README, mục "Máy không có GPU").

## 2. Cài từ đầu

```bash
git clone https://github.com/justtuananh/RAG-TC-DL.git && cd RAG-TC-DL
git checkout main                      # nhánh bàn giao

scripts/handover/init_env.sh           # tạo .env: sinh QDRANT_API_KEY, JWT_SECRET_KEY, POSTGRES_PASSWORD, APP_UID/GID, APP_ENV=production

docker compose up -d --build           # lần đầu 20-40 phút (build 3 image, tải bge-m3, bge-reranker-v2-m3)
```

Lệnh trên có thể báo `qtkd-ollama` chưa khỏe vì model chat chưa có. Tải model (≈ 6 GB, cần mạng tới huggingface.co):

```bash
docker compose exec -T ollama sh -s -- qwen3.5:9b-iq4xs-text < docker/ollama/text_model.sh
docker compose up -d                   # reranker, embedding, api, frontend lên tiếp
docker compose exec ollama ollama ps   # phải ghi 100% GPU
```

Tạo bảng CSDL (compose không tự chạy migration) rồi nạp dữ liệu (mục 4-5) và tài khoản quản trị (mục 3):

```bash
make db-upgrade
```

Mở http://localhost:3000 (cổng frontend; smoke test đọc `FRONTEND_PORT`). Nếu cổng bị chiếm hoặc muốn chạy cạnh bản khác, bỏ comment `QTKD_PREFIX`, `FRONTEND_PORT`, `API_PORT`... trong `.env` và dùng `docker compose -p <tên project>`.

## 3. Tài khoản quản trị

Bản cài sạch **không có tài khoản nào** (gói dữ liệu cũng không chứa tài khoản). Tạo quản trị đầu tiên:

```bash
docker compose exec api python scripts/create_admin.py     # hỏi tên đăng nhập và mật khẩu
```

Sau đó quản trị tạo tiếp tài khoản `viewer`/`admin` trong tab "Quản trị". Mật khẩu chỉ nằm trong CSDL (băm); không có tài khoản mặc định.

## 4. Những thứ không nằm trong git

| Thứ | Ở đâu | Dựng lại từ repo được không | Cách |
|---|---|---|---|
| `.env` (khóa, mật khẩu) | thư mục gốc | **Có**, sinh mới (mỗi nơi một bộ khóa) | `scripts/handover/init_env.sh`. Không gửi `.env` cho ai |
| Tài liệu gốc `TC_DL/` và Markdown `build/spike_a/` | | Có trong git (76 tệp) | Gói có bản đang chạy của bên giao, nạp đè cho khớp CSDL |
| Chỉ mục Qdrant `qdrant_storage/` | bind mount | **Có** | `make reindex` (≈ 3 phút trên GPU, cần embedding chạy), hoặc nạp snapshot trong gói |
| CSDL PostgreSQL (volume `postgres_storage`): sổ tài liệu, số QTKĐ, bảng tri thức đã duyệt (30 dòng duyệt, 3 nháp), tóm tắt đã duyệt, danh mục | volume Docker | **Một phần**: `make db-upgrade` tạo bảng rỗng; `make migrate-documents`, `make seed-knowledge`, `python scripts/kb_import.py config/kb/*.json` nạp lại bản **nháp**; **trạng thái đã duyệt phải lấy từ gói** | Gói `postgres.dump` (đã bỏ tài khoản và nhật ký) |
| Sổ công thức `.formula-registry/registry.sqlite3` (195 bản ghi; công thức đã duyệt) | bind mount | **Không** (duyệt là việc của người) | Gói. Phải nạp cùng lúc với CSDL (cùng id tài liệu) |
| Mô hình phân loại `models/quyet-qtkd/` (~1,3 GB) | bind mount, `.gitignore` | Huấn luyện lại được | **Gói không có**; bước phân loại **bật mặc định** (`QUYET_ENABLED=true`) và tự tắt khi thiếu mô hình. Nên chép mô hình vào: thiếu nó, danh mục 877 trả lời thay câu hỏi nội dung (xem README, mục "Phân loại câu hỏi") |
| Model chat Ollama `qwen3.5:9b-iq4xs-text` (~6 GB) | volume `ollama_data` | Có | lệnh ở mục 2 (cần mạng) |
| Trọng số bge-m3, bge-reranker | nằm trong image | Có | `docker compose build` (cần mạng lần đầu) |
| `approval_copies/` (bản cứng phê duyệt), `registry_sources/` (file danh mục 877) | bind mount | Không | Gói, nếu bên giao có dùng (hiện rỗng) |
| Tài khoản, nhật ký hỏi đáp, nhật ký kiểm toán | CSDL | Không và **cố ý không chuyển** | Tạo tài khoản mới (mục 3) |

## 5. Gói dữ liệu: xuất (bên giao) và nạp (bên nhận)

Gói là một tệp `qtkd-handover-<ngày>.tar` + `.sha256`, chuyển bằng kênh riêng (không đưa lên git, không đưa lên GitHub). Nội dung: `postgres.dump`, `formula_registry.sqlite3`, `documents.tar.gz`, `qdrant-qtkd_rag.snapshot`, `MANIFEST.json`, `SHA256SUMS`. Không chứa `.env`, khóa, mật khẩu, bảng `app_user`, `audit_log`, `chat_route_log`. Sổ công thức ghi tên người duyệt (chuỗi tên đăng nhập) làm dấu vết phê duyệt; công thức đã duyệt vẫn dùng được khi không có tài khoản đó.

**Bên giao** (trên máy đang chạy hệ thống):

```bash
scripts/handover/export.sh --project-dir /đường/dẫn/RAG-TC-DL --out /đường/dẫn/ngoài/repo
```

**Bên nhận** (sau mục 2, trước khi tạo tài khoản):

```bash
docker compose up -d postgres qdrant
scripts/handover/import.sh /đường/dẫn/qtkd-handover-XXXX.tar     # kiểm SHA-256, dừng api, nạp CSDL + migration, sổ công thức, tài liệu, snapshot Qdrant
docker compose up -d
docker compose exec api python scripts/create_admin.py
```

`import.sh` từ chối ghi đè dữ liệu đã có trừ khi có `--force` (bản cũ của sổ công thức được giữ thành `.bak-<giờ>`); `--no-qdrant` bỏ snapshot, khi đó chạy `make reindex`.
Nếu mã nguồn đổi bộ cắt đoạn (`ingestion/chunker.py`) so với lúc bên giao tạo snapshot, dùng `make reindex` thay snapshot.

## 6. Kiểm tra chạy được (smoke test)

```bash
scripts/handover/smoke.sh --user <quản trị> [--chat]    # mật khẩu: biến SMOKE_PASSWORD hoặc được hỏi
```

Nó kiểm: (1) 6 dịch vụ sống, (2) Qdrant có điểm, CSDL có tài liệu, sổ công thức có bản ghi, (3) truy hồi hybrid + rerank trả kết quả, (4) đăng nhập và `/api/documents`, (5) một câu hỏi trích nguyên văn một mục của QTKĐ 1.061 (đi hết truy hồi, không cần LLM), (6) với `--chat`: một câu hỏi qua LLM trả về nguồn trích dẫn. Không có `--user` thì chỉ chạy mức 1-3. Cần thêm: `docker compose exec ollama ollama ps` báo `100% GPU`.
Bộ kiểm hồi quy không cần dịch vụ: `make check` (cần `.venv-dev`, xem README mục Phát triển).

## 7. Cờ tính năng (đều đặt trong `.env`, rồi `docker compose up -d api`)

| Cờ | Mặc định | Trạng thái bàn giao |
|---|---|---|
| `AUTH_ENABLED` | `true` | Bắt buộc đăng nhập. Đừng tắt khi mở ra mạng |
| `KB_ENABLED` | `false` | Bảng tri thức trả lời trước RAG. Cổng nghiệm thu đạt trên 30 dòng đã duyệt (0 khớp nhầm, `docs/experiments/2026-12-14-kb-gate.md`) nhưng chưa bật cho người dùng |
| `KB_ALLOW_DRAFT` | `false` | Cho bảng tri thức dùng cả dòng nháp; chỉ môi trường thử/eval |
| `CALC_PHIEU_ENABLED` | `true` | **Phiếu tính BẬT mặc định** (quyết định owner 2026-12-16). Tắt `false` để quay lại đường cũ; số đo và rủi ro xem README mục "Cờ tính năng" |
| `CALC_EXTENDED_UNITS` | `true` | **Quy đổi đơn vị mở rộng BẬT mặc định** (psi, mbar, kg/cm², °F, r/min...); tắt `false` để dùng bảng cơ bản cũ |
| `CALC_UNREVIEWED_FORMULAS` | `false` | **Công thức chưa duyệt tay trong phiếu tính TẮT.** Chỉ bật sau khi duyệt tay; có rủi ro chọn nhầm công thức cùng họ |
| `QUYET_ENABLED` | `true` | **Bước phân loại câu hỏi BẬT mặc định**, chặn danh mục 877 với câu hỏi nội dung. Không kèm `models/quyet-qtkd/`; thiếu mô hình thì tự tắt |
| `ROUTING_LOG_ENABLED` | `true` | Ghi nhật ký định tuyến vào `chat_route_log`; `ROUTING_LOG_STORE_QUESTION=false` để không lưu câu hỏi |
| `NUMBER_CHECK_PAIR_MODE` | `warn` | Kiểm số-đơn vị trong câu trả lời: chỉ ghi log |
| `APP_ENV` | `production` (do `init_env.sh` đặt) | Production bắt buộc `JWT_SECRET_KEY` ≥ 32 byte và mật khẩu CSDL khác mặc định |

Nhánh "model quyết định" của bên giao chưa merge và **không có** trong bản bàn giao.

## 8. Sao lưu và khôi phục

Sao lưu = chạy lại `scripts/handover/export.sh` (cùng gói, dùng được làm bản sao lưu định kỳ; **không** chứa tài khoản nên khôi phục xong phải tạo lại tài khoản).
Cần sao lưu đầy đủ kể cả tài khoản: dùng `scripts/backup_system.sh` (xem `docs/BACKUP_OPERATION.md`; script tự lấy thư mục repo theo vị trí của chính nó, sửa tên container `qtkd-postgres` trước khi dùng nếu khác).
Thứ cần giữ: CSDL, `.formula-registry/`, `TC_DL/`, `build/spike_a/`, `approval_copies/`, `registry_sources/`, `.env` (cất riêng, có mật khẩu), và `models/quyet-qtkd/` nếu dùng bộ phân loại (tuỳ chọn).

Khôi phục lên máy mới: làm lại mục 2, rồi `import.sh` với gói mới nhất (mục 5). Trước khi mở lại cho người dùng, chạy `smoke.sh`.
Nâng cấp mã: `git pull --rebase --autostash` (sau khi nạp gói, `git status` báo vài tệp dữ liệu trong `TC_DL/` và `build/spike_a/` khác bản trong git: đó là dữ liệu của bên giao, đừng `git checkout` chúng), rồi `docker compose up -d --build` và `make db-upgrade`; dữ liệu nằm trong volume/bind mount nên được giữ.

## 9. Giới hạn đã biết và số đo chất lượng

Số đo lấy từ `docs/experiments/` và `docs/GPU_8GB.md` (máy chủ RTX 3060 Ti 8 GB, `qwen3.5:9b-iq4xs-text`); chưa đo trên RTX 5060.

| Việc | Kết quả | Nguồn |
|---|---|---|
| QA tra cứu 284 câu | 267 đúng, 2 sai, 6 từ chối nhầm (cờ phiếu tính tắt) | `2026-12-15-phieu-may-that.md` |
| Gold33 / bộ 150 câu / bộ 100 câu diễn đạt lại | 30/33 / 144/150 / 98/100 | `2026-12-14-kb-gate.md` |
| Truy hồi (recall@5, 55 câu, 2026-06-11) | 1,000 (MRR 0,876) | `result_eval.md` |
| Phân loại câu hỏi (173 câu giữ riêng) | đúng nhóm 97,7 %, đủ nhãn 94,8 % | README |
| Bảng tri thức (cờ tắt) | 0 khớp nhầm trên 959 câu; 16/16 câu kiểm thử | `2026-12-14-kb-gate.md` |
| Tính toán cơ bản và công thức trên chat, phiếu **tắt** | `calc_ui` 27/110 (25 %) lúc chưa có phiếu | `2026-12-14-calc-ui.md` |
| Phiếu tính **bật mặc định** (owner chốt 2026-12-16) | `calc_ui` dev 29/57, kín 24/53; `calc` dev 32/66 (chỉ tiêu ≥ 40/66 **chưa đạt**), kín 13/28; nửa kín còn rủi ro chọn nhầm công thức cùng họ | `2026-12-16-phieu-buoc9-van-xuoi.md`, `2026-12-15-phieu-chan-sai.md` |
| Độ trễ | nhánh bảng tri thức 30-50 ms; RAG 2,4-6,8 s, chậm nhất 12,9 s; phiếu tính làm câu tra cứu có số chậm hơn (4,1 → 5,5 s) | `2026-12-14-kb-trial.md`, `2026-12-15-phieu-may-that.md` |

Giới hạn:
- VRAM sát giới hạn: embedding chỉ lên GPU khi còn ≥ 1536 MiB trống, không thì chạy CPU (không lỗi, chậm hơn). Chấm lại 60 ứng viên bằng reranker trên CPU mất ~54 s/câu.
- Prompt vượt `num_ctx` 8192 thì Ollama cắt: hội thoại dài làm câu trả lời cụt; mở hội thoại mới.
- Tính toán theo công thức tài liệu chỉ chạy với công thức **đã duyệt**; bản cài mới từ gói có 195 bản ghi (đa số chờ duyệt). `CALC_PHIEU_ENABLED` và `CALC_EXTENDED_UNITS` bật mặc định; `CALC_UNREVIEWED_FORMULAS` vẫn tắt cho tới khi duyệt tay.
- Hỏi về van điều áp, van xả của áp kế pít tông, chu kỳ nhiều thiết bị cùng tên có thể trả sai thiết bị (ghi trong `2026-12-14-kb-trial.md`).
- Bước phân loại câu hỏi tắt mặc định và không kèm mô hình trong gói (mục 4, 7).
- Chưa thử khôi phục đồng bộ toàn hệ thống trên máy tách biệt cho `backup_system.sh`; `export.sh`/`import.sh` đã thử trên bản clone sạch (2026-12-16): nạp gói, 2494 điểm Qdrant, 17 tài liệu, 195 công thức, truy hồi và một câu hỏi đáp không LLM đều đạt. Phần LLM (Ollama) và GPU **chưa thử trong lượt này** (máy thử hết VRAM, embedding/reranker chạy CPU); phần đó dựa trên số đo ở `docs/GPU_8GB.md`.
- Windows native có bộ cài riêng (`windows/`), không thuộc phạm vi tài liệu này.

## 10. Khắc phục sự cố nhanh

| Dấu hiệu | Xử lý |
|---|---|
| `QDRANT_API_KEY` báo thiếu | chưa có `.env`: `scripts/handover/init_env.sh` |
| `relation "app_user" does not exist` | `make db-upgrade` |
| `qtkd-ollama` unhealthy | chưa tải model: lệnh ở mục 2 |
| `api` không lên, production | `docker compose logs api`: thiếu/yếu `JWT_SECRET_KEY` hoặc mật khẩu CSDL mặc định |
| Đổi `POSTGRES_PASSWORD` sau khi đã tạo volume không có tác dụng | mật khẩu gắn với volume lần đầu: giữ nguyên hoặc xóa volume (mất dữ liệu) |
| Chat chậm | `docker compose exec ollama ollama ps` phải `100% GPU`; log `embedding chạy CPU` nghĩa là thiếu VRAM |
| Cổng bị chiếm | đặt `FRONTEND_PORT`, `API_PORT`... trong `.env` (smoke test sẽ báo OK giả nếu cổng đó đang do chương trình khác phục vụ: kiểm `docker compose ps`) |
| Không xóa được `qdrant_storage/` | Qdrant ghi bằng root: dùng `docker compose down` rồi xóa bằng `sudo`, hoặc `docker run --rm -v $PWD/qdrant_storage:/d --entrypoint sh qdrant/qdrant:v1.10.1 -c 'rm -rf /d/*'` |
| Thêm vấn đề khác | README mục "Vận hành", `docs/GPU_8GB.md` |
