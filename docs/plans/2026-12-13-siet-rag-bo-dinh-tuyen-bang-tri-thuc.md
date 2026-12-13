# Siết RAG → bộ định tuyến → bảng tri thức: kế hoạch triển khai

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Câu trả lời ổn định và không sai số liệu; mọi câu hỏi có vết "đi nhánh nào"; bảng tri thức chỉ bật khi 0 khớp nhầm.

**Architecture:** Ba bước độc lập, mỗi bước phát hành được: (1) siết luồng RAG đang chạy; (2) gom các nhánh tất định vào một danh sách handler có thứ tự, giữ nguyên hành vi, thêm nhật ký; (3) siết điều kiện khớp của bảng tri thức, thêm duyệt/phiên bản, đo rồi mới bật.

**Tech Stack:** FastAPI + SSE, PostgreSQL + Alembic, Ollama `/api/chat`, React 18 + TS, pytest.

**Spec:** "Giải pháp tùy biến AI-ME trả lời theo bảng tri thức đã duyệt.docx" (@Dang, 10/12/2026) và `docs/superpowers/specs/2026-12-11-kb-tra-bang-design.md`.

## Global Constraints

- Chat chạy hoàn toàn offline; không thêm lời gọi mạng ngoài.
- Mọi tham số, ngưỡng, danh sách từ nằm trong `config/settings.yaml`, đọc bằng `get_settings()` lúc gọi.
- Thứ tự tầng: `embedding → vectorstore → reranking → retrieval → llm → api`; `tests/unit/qa/test_architecture.py` phải xanh.
- Không tính lại, không viết lại LaTeX của công thức.
- Chuỗi hiển thị, chú thích nghiệp vụ: tiếng Việt.
- Mỗi task kết thúc bằng `make check` xanh và một commit. Không push khi chưa được yêu cầu.
- Spec yêu cầu: bảng tri thức 100 % đúng hành vi và đáp án; cùng câu 5 lần ra cùng câu trả lời; 0 câu khớp nhầm; bộ 100 câu ≥ 96/100 (mốc 10/11/2026); câu tra bảng < 1 giây.

## Review Focus

1. Câu chứa hai số cùng loại (áp suất làm việc và áp suất chỉnh đặt): phải hỏi lại, không lấy số đầu. (Task 3.1)
2. Câu nêu thiết bị khác nhưng có chữ "van" ("van xả của áp kế pít tông"): không dùng bảng 1.061. (Task 3.1)
3. Ghi nhật ký lỗi (DB chết): chat vẫn trả lời. (Task 2.2)
4. Số đúng nhưng đơn vị đổi ("14 MPa" khi nguồn ghi "140 bar"): phải bị gắn cờ. (Task 1.2)
5. Nhập lại Sheet sau khi đã duyệt trên web: không được mất hoặc tự cấp trạng thái duyệt. (Task 3.2)

---

## 0. Hiện trạng đã kiểm chứng

- `feat/kb-tra-bang` = `main` + 8 commit (gồm `feat/llm-qwen35`, `fix/nhanh-nhanh-bat-nham`, kho KB, migration 019). `main` chưa có các commit đó.
- Chưa có bộ định tuyến riêng: thứ tự nhánh nằm cứng trong `api/services/chat_stream.py:447-541`, nhánh tất định còn nằm trong `_rag_events` (`reference_answer`, `table_lookup`, `extractive`).
- `llm/generator.py`: `temperature 0`, `num_ctx 8192`; thiếu `seed`.
- `llm/number_check.unsupported` chỉ xét *giá trị* có xuất hiện ở đâu đó trong ngữ cảnh; không ghép đơn vị; danh sách đơn vị thiếu (DN, vòng/phút, %RH, m³/h, V…). `ui/gradio_app.py` không chạy kiểm tra này.
- `scripts/kb_import.py` thay toàn bộ dòng, **lấy trạng thái duyệt từ Sheet**; "tài liệu đổi → chờ duyệt" chỉ đổi trong RAM, không ghi DB; không có phiên bản, nhật ký, trang duyệt.
- KB phủ 1/10 quy trình; 33 dòng, hiện 30 dùng được (1061-13, -14, -17 rớt kiểm tra lúc nạp); tất cả đang là nháp.

### Mốc đo (100 câu diễn đạt lại, dữ liệu đã chép vào `docs/plans/data/`)

| Cấu hình | Đúng / một phần / sai | Tra bảng | RAG |
|---|---|---|---|
| v2: KB + RAG qwen3.5:9b | 94 / 2 / 4 | 15 đúng, 4 sai (19 câu theo bảng tổng hợp; log hiện có nhãn «Tra bảng» ở 15 câu — xem ghi chú) | 79 đúng, 2 một phần, 0 sai |
| v3: KB + RAG qwen2.5:7b | 89 / 5 / 6 | cùng 4 câu sai | thêm câu 3 và 53 sai (nhầm "chế độ" với "phép kiểm định") |

Ghi chú: bảng tổng hợp của phiên đo ghi 19 câu KB / 81 câu RAG, nhưng đếm lại từ `kb_v2_qwen3_5_9b.jsonl` chỉ 15 câu trả lời mở đầu "Tra bảng" (dòng 5, 9, 10, 11, 14, 17, 22, 25, 26, 28, 33, 36, 37, 41, 48), tức 4/15 sai nếu tính theo nhãn. Task 2.3 phải lấy nhánh từ nhật ký để hết mơ hồ. "RAG 0 sai" chỉ đúng với qwen3.5:9b.

## 1. Bốn câu khớp nhầm

Đã tái hiện cả 4 bằng mã của `feat/kb-tra-bang` trong container tách mạng (`kb.source=files`, tắt nhánh ngữ nghĩa): cả 4 xảy ra ở đường **khớp chuỗi / điều kiện**, không phải do ngưỡng ngữ nghĩa.

| Dòng | Câu (rút gọn) | Trả lời sai | Nguyên nhân gốc (`query/kb_answer.py`) |
|---|---|---|---|
| 9 | "khái niệm độ chênh áp … được hiểu như thế nào?" | Bảng độ chênh áp cho phép (1061-24) thay vì định nghĩa (1061-31) | `_DEFINITION_FORMS` chỉ nhận 3 mẫu câu; cụm con "độ chênh áp" khớp nhóm `chenh_ap`; phần còn lại "khái niệm … được hiểu như thế nào" bị bỏ qua |
| 26 | "DN 50–65, … trên 63 bar" | 3 phút (đúng: 4) | `read_conditions` chỉ hiểu dải khi có chữ "từ"; dấu "–" không nhận → DN=50 → ô DN ≤ 50. Số 65 thừa không ai kiểm |
| 28 | "DN 500 đến 600, … trên 63 bar" | 22 phút (đúng: 24) | Cùng lỗi: thiếu "từ" → DN=500 → ô 450 < DN ≤ 500 |
| 41 | "sai số của áp kế hiện số chuẩn … bao nhiêu phần sai số cho phép của van?" | ±3 % (hỏi về chuẩn, trả sai số của van) | Alias "sai số cho phép" khớp chuỗi con; alias "áp kế chuẩn" trượt vì chen chữ "hiện số"; không xét đối tượng của câu hỏi |

Nguyên nhân chung: **khớp một phần câu là đủ để trả lời; phần câu không hiểu bị im lặng bỏ qua.**

Thử thêm 8 câu bẫy, phát hiện lỗi cùng loại (chưa nằm trong con số 4):

| Câu | Kết quả sai | Gốc |
|---|---|---|
| "Chu kỳ kiểm định van xả của áp kế pít tông" / "… đồng hồ đo nước có van một chiều" | Trả chu kỳ van an toàn 12 tháng | `extra_aliases`: "van" trơn → QTKĐ 1.061 |
| "Van DN 65, chỉnh đặt 70 bar thử ở **áp suất** bao nhiêu?" | Trả **thời gian** 4 phút | đường khớp "điều kiện" (có DN là vào bảng tra) không xét câu hỏi gì |
| "DN 100 áp suất làm việc 10 bar, chỉnh đặt 70 bar, thời gian thử?" | 2 phút (dùng 10 bar; đúng: theo 70 bar là 3 phút) | lấy con số áp suất đầu tiên |
| "Độ chênh áp cho phép … tính bằng công thức nào?" / "Vì sao phải quy định…" | Trả bảng giá trị | không xét loại câu hỏi |

---

## Bước 1 — Siết RAG (3–4 ngày công, không phụ thuộc KB)

### Task 1.1: `seed` và cảnh báo tràn ngữ cảnh

**Files:** Modify `config/settings.yaml` (`llm.chat.seed: 42`), `core/schema.py` (model cấu hình chat), `llm/generator.py` (`stream_ollama`, `chat_once`). Test `tests/unit/llm/test_generator.py`.

**Interfaces:** cả hai lời gọi gửi `options.seed = llm.chat.seed`. Chunk cuối (`done: true`) có `prompt_eval_count >= num_ctx - num_predict` → `log.warning("Ngữ cảnh sát num_ctx: %s/%s")`.

- [ ] Test `test_stream_and_once_send_seed`: body của cả hai có `options["seed"] == 42`, `options["temperature"] == 0`.
- [ ] Test `test_warns_when_prompt_fills_context`: chunk cuối `prompt_eval_count=8000` → có warning.
- [ ] Chạy đỏ → cài đặt → xanh → commit.
- [ ] Đo: 20 câu RAG × 5 lần, đếm số câu trả lời khác nhau (mục tiêu 0). `prompt_eval_count` của Ollama có thể không tính phần đã cache: kiểm một lần bằng câu mới.

Không thêm `top_k: 1` (spec đề xuất): ở `temperature 0` Ollama đã chọn tham lam.

### Task 1.2: Đối chiếu cặp số + đơn vị

**Files:** Modify `llm/number_check.py`, `config/settings.yaml` (`llm.number_check.units`, `llm.number_check.pair_mode: warn|enforce`), `core/schema.py`. Test `tests/unit/llm/test_number_check.py`.

**Interfaces:**
- `quantities(text: str) -> list[tuple[str, str]]` — `(giá trị chuẩn hóa, đơn vị chuẩn)`.
- `unsupported(answer: str, context: str) -> list[str]` giữ nguyên chữ ký (chat và multi-doc không phải sửa).

**Quy tắc:**
- Bảng đơn vị: tên viết → tên chuẩn (`min→phút`, `h→giờ`, `oC/℃→°C`, `rpm, r/min→vòng/phút`), gồm cả `%RH, m³/h, L/h, kg/h, V, DN n`. **Không quy đổi** giữa MPa/bar/kPa: đổi đơn vị là gắn cờ.
- Đơn vị lan cho cả biểu thức: `(20 ± 5) °C`, `từ 0,4 đến 60 MPa`, `7 %; 15 %`.
- Một cặp được chấp nhận khi: (a) cặp đó có trong ngữ cảnh; hoặc (b) giá trị nằm trong ô của bảng Markdown/dòng đã tuyến tính hóa mà tiêu đề cột hoặc chú thích bảng mang đơn vị đó; hoặc (c) có trong câu hỏi, lịch sử hỏi, khối KẾT QUẢ TÍNH.
- Số không đơn vị: không xét (phép tính lạ đã có `arithmetic`).

- [ ] Test, mỗi dòng một case:
  - ctx "giữ 3 phút; mục 5" / ans "5 phút" → `["5 phút"]` (hiện tại lọt).
  - ctx "140 bar" / ans "14 MPa" → `["14 MPa"]`.
  - ctx "(20 ± 5) °C" / ans "5 °C" → `[]`.
  - ctx bảng "| DN | Thời gian (phút) |\n| 50 | 3 |" / ans "3 phút" → `[]`.
  - ctx "65 min" / ans "65 phút" → `[]`.
  - Toàn bộ test cũ của file giữ nguyên.
- [ ] Đỏ → cài → xanh → commit.
- [ ] `pair_mode: warn` (chỉ log, ghi chú vẫn theo luật cũ). Chạy lại bộ 100 câu, đọc tay mọi cờ; **chuyển `enforce` khi báo nhầm ≤ 2 câu** trên số câu đi RAG. Commit riêng.

**Giới hạn phải nói với owner:** kiểm tra này không bắt được chọn nhầm ô (cả "3 phút" và "5 phút" đều có trong bảng). Lỗi câu 11 của spec chỉ bị bắt nếu "5 phút" không có trong nguồn; phần còn lại do `table_lookup` và bảng tri thức.

**Khi còn số lạ:** giữ như hiện nay (sinh lại 1 lần + ghi chú). Spec muốn thay bằng trích nguyên văn — quyết định Q4.

### Task 1.3 (chỉ làm nếu đo sau 1.2 còn thiếu ý): danh sách ý bắt buộc

**Files:** Create `llm/required_points.py`; modify `config/settings.yaml` (`llm.required_points`), `api/services/chat_stream.py` (`_rag_events`, sau `_verify_numbers`). Test `tests/unit/llm/test_required_points.py`.

**Interfaces:** `missing(question: str, answer: str, sources: list[str], rules: list) -> list[tuple[str, int]]` — `(câu nguyên văn, số nguồn)`. Luật: `{question_pattern, section_pattern, phrase_patterns}`. Thiếu thì nối "Bổ sung theo nguồn [n]: «…»".

- [ ] Test: nguồn có "không có bụi", câu trả lời không có → trả đúng câu chứa cụm đó; câu trả lời đã có → `[]`; câu hỏi không khớp loại → `[]`.
- [ ] Ứng viên luật từ số đo: điều kiện phòng, phương tiện chuẩn, niêm phong (câu 18), ghi lý lịch (câu 82), "không rò rỉ" (câu 69).

`doc_sections` đã trả nguyên mục cho câu nêu đích danh tài liệu, nên phần lợi còn lại chưa rõ: đo trước.

### Đạt bước 1
- 5 lần lặp: 0 câu khác nhau.
- Bộ 100 câu diễn đạt lại, KB tắt: câu sai ≤ mốc (chạy mốc KB tắt trước khi sửa, cùng model), một phần không tăng.
- Bộ 116 gốc: không giảm so với 102/116. `run_eval` recall@5 ≥ 0,85 (không đổi truy xuất, chạy để chắc).
- Độ trễ trung vị tăng ≤ 10 % (sinh lại chỉ khi có cờ).

---

## Bước 2 — Một bộ định tuyến + nhật ký (4–5 ngày công)

Refactor **không đổi hành vi**: giữ nguyên thứ tự nhánh, chuỗi trả lời, sự kiện SSE.

### Task 2.1: Danh sách handler

**Files:** Create `api/services/answer_router.py`, `tests/unit/api/test_answer_router.py`, `tests/unit/api/route_cases.jsonl`. Modify `api/services/chat_stream.py` (chỉ còn SSE, gọi router; `_rag_events` giữ tại chỗ).

**Interfaces (Produces):**

```python
@dataclass
class RouteContext:
    req: ChatRequest; db: Session | None; is_admin: bool
    message: str            # câu người dùng gõ
    expanded: str           # sau synonyms.expand
    trace: list[TraceStep]  # handler nào đã xét, vì sao bỏ qua
    # lazy, tính một lần: calc(), registry_plan(), routed_message()
    def note(self, reason: str) -> None: ...

@dataclass(frozen=True)
class Decision:
    route: str              # tên handler
    family: str             # tra_bang|hoi_lai|tong_hop|bieu_mau|trich_nguyen_van|danh_muc|tu_choi|rag
    answer: str | None      # None khi family == "rag"
    hits: list[dict]
    meta: dict              # fact_ids, versions, match ("alias"|"lookup"), scores

Handler = Callable[[RouteContext], Decision | None]
AUTO: tuple[tuple[str, Handler], ...]
CALC: tuple[tuple[str, Handler], ...]
def decide(ctx: RouteContext) -> Decision
```

Thứ tự `AUTO` (đúng như hiện nay): `faq, kb, standard_requirement, basic_calc, limit_clarify, unit_convert, approved_formula, calculation_guide, registry, doc_catalog, scope_listing, doc_sections, doc_overview, rag`. `faq` giữ cách phát chậm riêng; `synonyms.expand` chạy sau `kb`. `CALC`: `standard_requirement, basic_calc, unit_convert, approved_formula, calc_no_formula`. Handler gọi qua tên module để test cũ vẫn patch được.

- [ ] **Trước khi sửa mã:** viết `route_cases.jsonl` (≥ 60 câu: ≥ 3 mỗi nhánh, lấy từ test hiện có và 100 câu) dạng `{"q":…,"mode":…,"route":…}`, ghi theo hành vi hiện tại.
- [ ] Test `test_route_order`: danh sách tên trong `AUTO`/`CALC` đúng như trên. Test `test_first_match_wins`, `test_route_cases` (stub truy xuất/LLM).
- [ ] Refactor; `tests/unit/api/test_chat_stream.py` (1105 dòng) **không sửa dòng nào** và phải xanh → commit.
- [ ] Trong `_rag_events`, gắn `route` phụ: `rag.reference`, `rag.table_cell`, `rag.extractive`, `rag.llm`, `rag.arithmetic_blocked`, `rag.refusal_extractive`, `rag.object_out_of_scope`. Commit.

### Task 2.2: Nhật ký định tuyến

**Files:** Create `db/migrations/versions/020_chat_route_log.py`, `api/services/route_log.py`, `tests/unit/db/test_migration_020_route_log.py`, `tests/unit/api/test_route_log.py`. Modify `db/models.py`, `config/settings.yaml` (`routing.log.{enabled, keep_days, store_question}`), `api/services/chat_stream.py`.

Bảng `chat_route_log`: `id, request_id (uuid), created_at, user_id, mode, question, route, family, trace JSON [{handler, outcome: skip|answer|ask|abstain, reason, ms}], doc_stems JSON, facts JSON [{id, version}], scores JSON, flags JSON {unsupported_numbers, required_points_added, refusal}, answer_sha256, latency_ms, model`.

**Interfaces:** `route_log.write(session, entry: dict) -> None` — nuốt và log mọi lỗi. Sự kiện `done` thêm `route`, `family`, `request_id` (frontend bỏ qua trường lạ).

- [ ] Test: mỗi nhánh ghi đúng 1 dòng; `write` ném lỗi → SSE vẫn có `done`; `store_question=false` → `question` rỗng.
- [ ] Đỏ → cài → xanh → `alembic upgrade head` trên DB thử → commit.

Nhật ký dùng để: thấy câu nào rơi RAG (bổ sung bảng), dựng lại câu bị "Báo sai", và đo KB ở bước 3.

### Task 2.3: Bộ chạy đo trong kho mã

**Files:** Create `evaluation/chat_run.py`, `evaluation/paraphrase_set.jsonl` (từ `docs/plans/data/cases_v2.jsonl`), `Makefile` (`route-eval`).

**Interfaces:** `python -m evaluation.chat_run --cases F --out O [--repeat N] [--url U]`: gọi `/api/chat/stream`, ghi `{row, q, gold, answer, route, family, elapsed_s}`, chạy tiếp được; `--check-routes` so `route` với `route_cases.jsonl`; `--repeat` in số câu không ổn định.

Thay cho `~/.pi/agent/skills/qtkd/scripts/run_set.py` (nằm ngoài kho). Chấm đúng/sai vẫn dùng `judge.py` hoặc người chấm; không đưa giám khảo đám mây vào kho.

### Đạt bước 2
`test_chat_stream.py` không đổi và xanh; `route-eval` 100 %; bộ 100 câu cho câu trả lời **giống hệt** trước refactor (so chuỗi, có `seed` từ bước 1); phần thêm độ trễ < 50 ms.

---

## Bước 3 — Bật bảng tri thức (10–13 ngày công mã + công soạn/duyệt bảng)

Đến khi đạt cổng 3.4: `kb.enabled: false` ở prod.

### Task 3.1: Cổng chống khớp nhầm

**Files:** Modify `query/kb_answer.py` (`read_conditions`, `_procedure`, `_target`, `try_kb_answer`), `config/settings.yaml` (`kb.filler_words`, `kb.definition_patterns`, bỏ `kb.extra_aliases`). Test `tests/unit/query/test_kb_answer.py`.

**Interfaces:**
- `read_conditions(q) -> tuple[dict, list[tuple[int,int]]]` — điều kiện và các đoạn ký tự đã tiêu thụ; `dn` có thể là khoảng `(a, b)`.
- `residual(question, spans_alias, spans_cond, spans_proc) -> list[str]` — từ còn lại sau khi bỏ cả `filler_words`.
- `try_kb_answer` trả `None` kèm lý do (`ctx.note`) khi một điều kiện dưới đây không đạt.

Chỉ trả lời khi đạt **cả 5**; không đạt thì hỏi lại hoặc để RAG, không đoán:

1. **Quy trình rõ:** có số hiệu 1.061 hoặc alias quy trình đã duyệt ("van an toàn"). Bỏ "van" trơn và "áp suất chỉnh đặt".
2. **Alias đã duyệt khớp nguyên văn.** Ngữ nghĩa bge-m3 **không bao giờ tự trả lời**: chỉ ghi ứng viên vào nhật ký để người duyệt thêm alias (Q3). Bỏ đường khớp "chỉ có điều kiện".
3. **Không còn từ lạ:** `residual == []`. `filler_words` chỉ gồm từ đệm/từ hỏi (là, bao nhiêu, bao lâu, của, cho, thì, anh, chị…); **cấm** đưa vào: không, vì sao, công thức, khái niệm, định nghĩa, chuẩn, áp kế, phần.
4. **Mọi con số được giải thích** và mỗi chiều đúng một giá trị. Dải "a–b", "a - b", "a đến b", "từ a đến b" nằm trọn trong một ô (a, b]; vắt qua hai ô → hỏi lại. Hai áp suất → hỏi lại áp suất chỉnh đặt. "đường kính danh nghĩa N" = DN N.
5. **Đúng loại câu hỏi:** mỗi dòng có `answer_type` (value|definition|list|procedure); câu khớp `definition_patterns` chỉ được dùng dòng `definition`.

Không dùng ngưỡng điểm làm điều kiện trả lời, vì cả 4 lỗi đã gặp không đi qua điểm số.

- [ ] Test (đỏ trước): câu 9 → `["1061-31"]` hoặc `None`, không bao giờ 1061-24; câu 26 → "4 phút" hoặc `None`, không bao giờ "3 phút"; câu 28 → "24 phút" hoặc `None`; câu 41 → `None`; 2 câu "van xả / van một chiều" → `None`; "áp suất bao nhiêu" → `None`; hai áp suất → `ask`; "công thức nào", "vì sao", "không phải … định kỳ" → `None`.
- [ ] Cài đặt → 16 câu `kb_test` vẫn 16/16 (thiếu thì thêm alias đã duyệt, **không** nới luật) → commit.

Hệ quả: tỷ lệ câu được tra bảng giảm; những câu đó đi RAG (0 sai với qwen3.5:9b). Báo cáo cả tỷ lệ phủ.

### Task 3.2: Phiên bản, người duyệt, tự về chờ duyệt

**Files:** Create `db/migrations/versions/021_kb_review.py`, `tests/unit/db/test_migration_021_kb_review.py`. Modify `db/models.py` (`KbFact.version`, `KbAliasRow.status`, bảng `kb_fact_history`, `kb_report`), `query/kb_store.py`, `scripts/kb_import.py`, `ingestion/jobs.py` (tài liệu đổi/gỡ). Test `tests/unit/query/test_kb_store.py`.

**Interfaces:**
- `import_bundle(session, bundle, actor: str) -> ImportReport(added, changed, unchanged, removed)`: dòng nội dung không đổi giữ trạng thái; đổi giá trị/điều kiện/câu mẫu/ô bảng tra → `review`, `version+1`, bản cũ vào `kb_fact_history`; **trạng thái trong Sheet bị bỏ qua**, dòng mới là `draft`.
- `update_fact(session, fact_id, changes, actor) -> KbFact`; `set_status` thêm ghi history.
- `invalidate_source(session, file_stem, reason) -> int`: ghi `review` vào DB khi băm đổi hoặc tài liệu bị xóa/`superseded`.
- `load_kb` chỉ nạp alias `approved` (môi trường thử `allow_draft` thì cả nháp).

- [ ] Test: nhập lại gói không đổi giữ `approved`; sửa một ô lookup → `review`, version 2, history 1 dòng; Sheet ghi "Đã duyệt" cho dòng mới → `draft`; `invalidate_source` ghi xuống DB.
- [ ] Đỏ → cài → xanh → commit.

### Task 3.3: Trang duyệt, nhãn nguồn, "Báo sai"

**Files:** Create `api/routes/kb.py`, `tests/unit/api/test_kb_routes.py`, `frontend/src/components/docs/KbReviewPanel.tsx` (+ `.test.tsx`). Modify `api/main.py`, `tests/unit/api/routes_snapshot.json`, `api/services/chat_stream.py`, `frontend/src/services/liveApi.ts`, `frontend/src/components/chat/MessageBubble.tsx`, `components/guide/`.

**API** (ghi: `require_admin`):
`GET /api/kb/procedures` · `GET /api/kb/facts?procedure=` (kèm đoạn gốc và lỗi `check_fact`/`check_lookup`) · `PATCH /api/kb/facts/{id}` · `POST /api/kb/facts/{id}/approve|return` (422 nếu còn lỗi kiểm tra) · `GET|POST /api/kb/aliases` + approve · `POST /api/kb/import` (.xlsx, dùng `scripts/kb_from_xlsx` chuyển thành module) · `POST /api/kb/report {request_id, note}` (mọi người dùng) · `GET /api/kb/reports`.

- [ ] Test API: viewer không duyệt được (403); duyệt dòng rớt kiểm tra → 422; người duyệt = tài khoản đăng nhập; report gắn đúng `request_id`.
- [ ] Test UI: nhãn theo `family` ("Tra bảng đã duyệt" xanh, "Công thức đã duyệt" xanh, "AI tổng hợp, cần đối chiếu" vàng); nút "Báo sai" gọi đúng API.
- [ ] Đỏ → cài → xanh → `npm run typecheck && npm run lint && npm run test && npm run build` → commit (tách API / UI).

Để đợt sau: sửa dòng «Hiểu câu hỏi» rồi hỏi lại, nút chọn nhanh khi hỏi lại, nhớ quy trình theo phiên.

### Task 3.4: Cổng nghiệm thu

**Files:** Modify `evaluation/kb_eval.py`, `Makefile` (`kb-eval`); create `evaluation/kb_adversarial.jsonl`, `evaluation/kb_heldout.jsonl`.

**Interfaces:** mỗi case `{q, expect: "fact"|"ask"|"pass", fact_ids}`; kết quả chấm tất định (so mã dòng, không cần LLM): `khop_nham` = trả lời bằng dòng ngoài `fact_ids` (hoặc trả lời khi `expect=pass`), `phu` = số câu `fact` được trả đúng.

Ba bộ: 100 câu đã có (đã biết 4 lỗi nên **chỉ còn là hồi quy**); bộ bẫy (8 câu ở mục 1 + mỗi dòng ≥ 2 câu gần giống nhưng khác ý); bộ **giữ kín** sinh mới sau khi đóng mã 3.1, không dùng để chỉnh.

- [ ] Viết test cho phép chấm → cài → chạy → ghi `docs/experiments/<ngày>-kb-gate.md` → commit.

**Cổng bật (tất cả):** `kb_test` 100 %; `khop_nham = 0` trên cả ba bộ; 5 lần giống nhau; câu tra bảng < 1 s; 100 câu diễn đạt lại: sai ≤ kết quả bước 1; bộ 100 câu báo cáo ≥ 96/100; mọi dòng đang dùng là `approved`, `allow_draft=false`.

**Độ mạnh của "0 lỗi":** 0 sai trên n câu được tra bảng chỉ cho biết tỷ lệ lỗi < 3/n (tin cậy 95 %). Với 15 câu như hiện nay là < 20 %. Muốn khẳng định < 1 % cần ≥ 300 câu được tra bảng trong bộ giữ kín (khoảng 10 cách hỏi × 30 dòng).

9 quy trình còn lại: mỗi quy trình lên bảng phải qua cùng cổng; thêm quy trình thì chạy lại toàn bộ (alias có thể đụng nhau).

---

## Cách đo lại (dùng chung)

```bash
python -m evaluation.chat_run --cases evaluation/paraphrase_set.jsonl --out out.jsonl   # trước và sau mỗi bước, cùng model
python -m evaluation.chat_run --cases evaluation/paraphrase_set.jsonl --repeat 5 --out rep.jsonl
python -m evaluation.kb_eval --repeat 5      # bước 3
python -m evaluation.run_eval                # recall@5 ≥ 0,85
make check
```

Chạy trên stack thử (cổng và DB riêng như `qtkd_kbtest`), không đụng prod. Reranker trên GPU: khoảng 3 s/câu (100 câu ≈ 5 phút); reranker CPU: trung vị 35 s, có câu hơn 400 s.

## Rủi ro

| Rủi ro | Giảm bằng |
|---|---|
| Kiểm tra số+đơn vị báo nhầm, ghi chú "cần đối chiếu" tràn lan | chạy `warn` trước, ngưỡng ≤ 2 câu |
| `seed` không đủ ổn định khi model tràn sang CPU | đo 5 lần; cảnh báo sẵn có trong `core/startup.py` |
| Refactor đổi ngầm hành vi (thứ tự, lazy `calc`, `synonyms`) | golden route cases + test cũ không sửa + so chuỗi 100 câu |
| Cổng 3.1 quá chặt, bảng gần như không được dùng | đo `phu`, bổ sung alias từ nhật ký; không nới luật 2–5 |
| Bộ 100 câu bị học thuộc | bộ giữ kín + bộ bẫy |
| Sheet soạn sai nhưng qua kiểm tra tự động (số đúng, ý sai) | người duyệt xem cạnh đoạn gốc; "Báo sai" |
| Nhật ký chứa câu hỏi người dùng | `keep_days`, `store_question` |

## Điểm cần owner quyết

| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Gộp `feat/llm-qwen35` + `fix/nhanh-nhanh-bat-nham` vào `main` trước bước 1, và đưa mã KB vào `main` với `kb.enabled=false`? | Có |
| Q2 | Model prod chốt qwen3.5:9b? (7B sai thêm 2 câu khi diễn đạt lại) | qwen3.5:9b, reranker GPU phải đo lại VRAM |
| Q3 | Câu chỉ giống về ngữ nghĩa: đi RAG, hay hỏi lại "Bạn muốn hỏi …?" | Đi RAG, ghi nhật ký |
| Q4 | Số không thấy trong nguồn sau khi sinh lại: ghi chú như nay, hay thay bằng trích nguyên văn (spec)? | Ghi chú đến khi đo được tỷ lệ báo nhầm |
| Q5 | Bỏ "van" trơn và "áp suất chỉnh đặt" làm tên quy trình (giảm phủ)? | Bỏ |
| Q6 | Ai soạn, ai duyệt bảng? Spec muốn 3 vai; hệ thống chỉ có `viewer`/`admin` | Giữ 2 vai, ghi người sửa và người duyệt, cấm tự duyệt dòng mình sửa nếu có ≥ 2 admin |
| Q7 | Lưu nguyên văn câu hỏi trong nhật ký, bao lâu? | Lưu, 180 ngày |
| Q8 | Cổng "0 khớp nhầm" đo trên bao nhiêu câu (15, hay ≥ 300 giữ kín)? | ≥ 300 trước khi công bố con số; thử nội bộ thì ~100 |
| Q9 | Gradio (`ui/gradio_app.py`) có cần cùng router/kiểm tra số không? | Không; ghi rõ là giao diện phụ |
| Q10 | Spec chia 5 nhánh; hệ thống còn trích nguyên văn mục, danh mục, từ chối. Nhãn giao diện cho các nhánh này? | "Trích nguyên văn tài liệu" (xanh) |
