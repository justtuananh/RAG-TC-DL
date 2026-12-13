# Sửa nhánh trả lời nhanh bắt nhầm câu hỏi — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 7 câu trong bộ 116 câu (`Docs/ket_qua_100_cau_2026-12-10.xlsx`) đang bị nhánh tất định (không qua LLM) trả nhầm mục; cho chúng đi pipeline RAG mà không làm hỏng các câu nhánh tất định đang trả lời đúng.

**Architecture:** Chỉ siết điều kiện kích hoạt hai bộ phân loại: `query/doc_overview.classify_intent` (mẫu `doc_profile:`) và `query/doc_sections.classify` (mẫu `doc_sections:`). Câu bị loại khỏi nhánh tất định tự rơi về RAG (đường hiện có, `api/services/chat_stream.py:522-523`). Không đổi cách dựng câu trả lời.

**Tech Stack:** Python 3.11, pydantic settings (`core/schema.py`), `config/settings.yaml`, pytest.

**Spec:** Không có spec riêng. Bằng chứng: `Docs/so_sanh_3_luong_2026-12-10.xlsx` và phân tích ngày 2026-12-10 — mỗi câu sai khớp đúng một mẫu:

| Dòng | Câu hỏi | Mẫu khớp | Trả về sai |
|---|---|---|---|
| 17, 61, 88 | "Kiểm tra bên ngoài <thiết bị> gồm những nội dung gì?" | `doc_profile.overview_pattern` ("noi dung gi") | Phạm vi áp dụng |
| 63 | "Kiểm tra kỹ thuật bàn tạo áp gồm những nội dung nào?" | `doc_profile.toc_pattern` ("gom nhung noi dung nao") | Mục lục |
| 92 | "Kiểm tra kỹ thuật bình phân ly được áp dụng cho trường hợp kiểm định nào?" | `doc_profile.purpose_pattern` ("ap dung cho") | Phạm vi áp dụng |
| 87, 117 | "Trước khi kiểm định, … phương tiện kiểm định … phải để trong phòng ít nhất bao lâu?" | `doc_sections.equipment_pattern` ("phuong tien kiem dinh"); `doc_sections.exclude_pattern` không có "bao lau" | Bảng phương tiện kiểm định |

## Global Constraints

- Mọi mẫu/ngưỡng nằm trong `config/settings.yaml`, đọc qua `get_settings()` lúc gọi; không hardcode trong code (CLAUDE.md "Cấu hình").
- Mẫu so trên câu đã `fold()` (bỏ dấu, chữ thường): viết mẫu không dấu.
- Không thêm "bao lau" vào `doc_sections.exclude_pattern` chung: câu "Chu kỳ kiểm định … là bao lâu?" phải vẫn trả từ mục chu kỳ.
- Không loại "truong hop" khỏi nhánh mục đích: "QTKĐ 1.061:2021 áp dụng cho những trường hợp kiểm định nào?" được trả đúng bằng Phạm vi áp dụng.
- Chuỗi hiển thị/comment miền nghiệp vụ bằng tiếng Việt.
- Test backend chạy trong Docker (Python host 3.10 quá cũ):
  `docker run --rm -v /home/hiennt/projects/RAG-TC-DL:/src:ro -w /src --entrypoint sh qtkd-app:local -c "pip install -q -r requirements-dev.txt; python -m pytest <đường dẫn> -p no:cacheprovider"`
- Làm trên nhánh `fix/nhanh-nhanh-bat-nham` tách từ `main`.

## Review Focus

1. Câu hỏi chu kỳ có "bao lâu" ("Chu kỳ kiểm định của van an toàn theo QTKĐ 1.061 là bao lâu?") vẫn phân loại `["cycle"]` — test ở Task 2.
2. Câu tổng quan về cả tài liệu ("QTKĐ 1.062:2021 gồm những nội dung gì?") vẫn là `OVERVIEW` — test ở Task 1.
3. Câu mục đích có "trường hợp" ("QTKĐ 1.061:2021 áp dụng cho những trường hợp kiểm định nào?") vẫn là `PURPOSE` — test ở Task 1.
4. Câu phương tiện thật ("Phương tiện kiểm định áp kế pít tông theo QTKĐ 1.159 gồm những gì?") vẫn `["equipment"]` — đã có trong `test_classify`, giữ nguyên.
5. Câu đúng trước đây không bị đẩy sang RAG rồi trả kém hơn — kiểm ở Task 3 bằng chạy lại cả 116 câu.

---

### Task 1: Loại câu về bước "Kiểm tra bên ngoài / kỹ thuật / đo lường" khỏi nhánh hồ sơ tài liệu

**Files:**
- Modify: `config/settings.yaml:169` (`doc_profile.exclude_pattern`)
- Test: `tests/unit/query/test_doc_overview.py` (bảng `test_classify_intent`)

**Interfaces:**
- Consumes: `query.doc_overview.classify_intent(question: str) -> str | None` (không đổi chữ ký).
- Produces: không có gì mới cho task sau.

- [ ] **Step 1: Thêm dòng vào bảng parametrize của `test_classify_intent`**

```python
("Kiểm tra bên ngoài van an toàn gồm những nội dung gì?", None),
("Kiểm tra bên ngoài bàn tạo áp gồm những nội dung gì?", None),
("Kiểm tra kỹ thuật bàn tạo áp gồm những nội dung nào?", None),
("Kiểm tra kỹ thuật bình phân ly được áp dụng cho trường hợp kiểm định nào?", None),
("Kiểm tra đo lường áp kế gồm những nội dung gì?", None),
("QTKĐ 1.062:2021 gồm những nội dung gì?", doc_overview.OVERVIEW),
("QTKĐ 1.061:2021 áp dụng cho những trường hợp kiểm định nào?", doc_overview.PURPOSE),
```

- [ ] **Step 2: Chạy test, xác nhận 5 dòng "Kiểm tra …" FAIL (trả OVERVIEW/TOC/PURPOSE thay vì None), hai dòng guard PASS**

Run: lệnh Docker ở Global Constraints với `tests/unit/query/test_doc_overview.py::test_classify_intent`
Expected: 5 failed (5 dòng "Kiểm tra …"), 2 dòng guard passed.

- [ ] **Step 3: Thêm `kiem tra (?:ben ngoai|ky thuat|do luong)` vào nhóm luân phiên của `doc_profile.exclude_pattern` trong `config/settings.yaml:169`**

Giữ nguyên các nhánh hiện có; thêm comment tiếng Việt ở dòng trên: các bước trong mục "Tiến hành kiểm định" hỏi nội dung của bước, không hỏi về cả tài liệu.

- [ ] **Step 4: Chạy lại cả file test, tất cả PASS**

Run: lệnh Docker với `tests/unit/query/test_doc_overview.py`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add config/settings.yaml tests/unit/query/test_doc_overview.py
git commit -m "doc_profile: câu hỏi về bước Kiểm tra bên ngoài/kỹ thuật/đo lường đi RAG, không trả phạm vi/mục lục"
```

### Task 2: Câu hỏi thời gian không kích hoạt mục "Phương tiện kiểm định"

**Files:**
- Modify: `core/schema.py:363-376` (`DocSectionsSettings`)
- Modify: `query/doc_sections.py:52-64` (`classify`)
- Modify: `config/settings.yaml:186-196` (khối `doc_sections:`)
- Test: `tests/unit/query/test_doc_sections.py` (bảng `test_classify`)

**Interfaces:**
- Consumes: `query.doc_sections.classify(question: str) -> list[str]` (không đổi chữ ký).
- Produces: setting mới `doc_sections.equipment_exclude_pattern: str`.

- [ ] **Step 1: Thêm dòng vào bảng parametrize của `test_classify`**

```python
("Trước khi kiểm định, bình phân ly và phương tiện kiểm định phải để trong phòng ít nhất bao lâu?", []),
("Trước khi kiểm định, phương tiện kiểm định và áp kế pít tông phải để trong vị trí kiểm định ít nhất bao lâu?", []),
("Chu kỳ kiểm định của van an toàn theo QTKĐ 1.061 là bao lâu?", ["cycle"]),
("Thời gian ổn định nhiệt của phương tiện kiểm định là bao nhiêu?", []),
```

- [ ] **Step 2: Chạy test, xác nhận 3 dòng `[]` FAIL (trả `["equipment"]`), dòng chu kỳ PASS**

Run: lệnh Docker với `tests/unit/query/test_doc_sections.py::test_classify`
Expected: 3 failed.

- [ ] **Step 3: Thêm field `equipment_exclude_pattern: str = r"\b(?:bao lau|thoi gian)\b"` vào `DocSectionsSettings` (`core/schema.py`), ngay dưới `equipment_pattern`, kèm comment một dòng tiếng Việt**

- [ ] **Step 4: Thêm `equipment_exclude_pattern: '\b(?:bao lau|thoi gian|it nhat)\b'` vào khối `doc_sections:` của `config/settings.yaml` ngay dưới `equipment_pattern`, comment: câu hỏi thời gian (để phòng bao lâu, ổn định nhiệt) hỏi điều kiện, không hỏi danh mục phương tiện**

- [ ] **Step 5: Trong `classify`, bỏ ý định `EQUIPMENT` khi câu đã fold khớp `cfg.equipment_exclude_pattern`; các ý định khác giữ nguyên thứ tự**

- [ ] **Step 6: Chạy cả hai file test + test settings, tất cả PASS**

Run: lệnh Docker với `tests/unit/query/test_doc_sections.py tests/unit/query/test_doc_overview.py tests/unit/core`
Expected: all passed.

- [ ] **Step 7: Chạy `make check`-tương đương (lint + toàn bộ unit) trong Docker**

Run: lệnh Docker với `tests/unit` (và `ruff check .` nếu Makefile `lint` dùng ruff — xem `Makefile:lint`)
Expected: all passed, lint sạch.

- [ ] **Step 8: Commit**

```bash
git add core/schema.py query/doc_sections.py config/settings.yaml tests/unit/query/test_doc_sections.py
git commit -m "doc_sections: câu hỏi thời gian ('bao lâu', 'ít nhất') không trả nguyên mục Phương tiện kiểm định"
```

### Task 3: Triển khai và chạy lại bộ 116 câu

**Files:** không sửa code. Kết quả ghi `Docs/ket_qua_100_cau_<ngày>-sau-sua.xlsx`.

**Interfaces:**
- Consumes: skill pi `~/.pi/agent/skills/qtkd/scripts/run_set.py`, `judge.py`; `cases.json` trích từ file 116 câu (cột A câu hỏi, cột C đáp án chuẩn); kết quả trước sửa `answers.jsonl` / `verdicts.jsonl` (bản sao ở `Docs/ket_qua_100_cau_2026-12-10.xlsx`).

- [ ] **Step 1: Chỉ làm khi đợt thử model 2026-12-10 đã xong và production đã khôi phục (qtkd-api chạy, qwen2.5 nạp 100% GPU). KHÔNG restart `qtkd-ollama`/`qtkd-reranker`/`qtkd-embedding`: driver NVIDIA lệch phiên bản, container GPU khởi động mới sẽ lỗi cho tới khi reboot máy.**

- [ ] **Step 2: Build và deploy chỉ `api` theo memory `trien-khai-stack-qtkd`: worktree sạch từ commit cuối của nhánh, `docker compose … build api`, rồi `docker compose up -d --no-deps --no-build api`. Gắn tag image cũ `qtkd-app:before-nhanh-nhanh` trước khi build để rollback.**

Expected: `curl -s localhost:8080/api/health` → `{"status":"ok",...}`.

- [ ] **Step 3: Chạy 7 câu trước, rồi cả 116 câu qua API thật**

Run: `python3 ~/.pi/agent/skills/qtkd/scripts/run_set.py cases.json answers_after.jsonl` rồi `judge.py answers_after.jsonl verdicts_after.jsonl --workers 6`
Expected (tiêu chí chấp nhận):
- 7 dòng 17, 61, 63, 87, 88, 92, 117 có `elapsed_s > 0.5` (đi qua LLM) và verdict `dung` hoặc `mot_phan`.
- Không dòng nào đang `dung` trước sửa chuyển thành `sai`. Dòng chuyển `dung`→`mot_phan` thì đọc lại câu trả lời: chỉ chấp nhận nếu khác biệt là dao động LLM (so với lần chạy lặp trên bản cũ), ghi rõ trong báo cáo.
- Tổng `dung` ≥ 110/116.

- [ ] **Step 4: Nếu tiêu chí không đạt: rollback `docker tag qtkd-app:before-nhanh-nhanh qtkd-app:local && docker compose up -d --no-deps --no-build api`, ghi lại dòng nào hỏng, quay lại Task 1/2.**

- [ ] **Step 5: Xuất bảng so sánh trước/sau ra `Docs/ket_qua_100_cau_<ngày>-sau-sua.xlsx`, mở PR từ `fix/nhanh-nhanh-bat-nham` với bảng 7 câu (trước/sau) trong mô tả.**
