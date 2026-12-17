# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Offline RAG chatbot for **looking up and citing** Vietnamese metrology calibration
procedures (QTKĐ — Quy trình Kiểm định) from the documents in `TC_DL/`. Users ask in
Vietnamese; the bot answers with exact passages + formulas + source citations (file,
section). The chat runs **fully offline** — every model is local, no cloud API calls.
General differences, arithmetic means, relative errors, user-supplied percentages and unit conversions run deterministically in `query/basic_calc.py` using the Decimal engine. Compliance limits must be extracted from retrieved sources and cited; missing sources mean no compliance verdict. Document formula execution still uses the reviewed-formula flow (`formula_registry/`): a human approves each formula before it can be used.
Target prod hardware is a single RTX 5060 8GB box; it must
scale from the current handful of files to thousands of procedures.

`docs/PLAN.md` is the full design doc (Vietnamese). `docs/spike_c_ui_setup.md` records the
framework bake-off. Both are background; the running system is the code below.

## The central problem: formulas are not text

In the source `.docx`, formulas are **MathType OLE objects** (`word/embeddings/oleObject*.bin`,
binary MTEF format) plus a rendered WMF image — there are **zero** native OMML (`m:oMath`)
formulas. A naive text extraction drops every formula. The entire `ingestion/` layer exists
to recover them losslessly. This is risk #1 of the project; treat formula fidelity as the
top correctness concern in any ingestion change.

## Architecture: a one-way pipeline

Each stage's output is the next stage's stable input - keep this boundary.
Formula accuracy is owned by `ingestion/`, not by any RAG framework.
Every runtime parameter and model name comes from `config/settings.yaml` (see "Cấu hình" below).

```
TC_DL/*.docx                          ← source corpus (read-only; never modify)
   │  ingestion/  (Stage 1: extract_docx → MTEF/LaTeX → Markdown → Chunk)
   ▼
build/spike_a/*.md  + assets/ + extraction_report.json   ← clean Markdown, $LaTeX$ inline
   │  embedding/ + vectorstore/  (Qdrant + in-memory BM25)
   ▼
Qdrant collection `qtkd_rag`          ← parent (section) + child (para/table/formula) chunks
   │  retrieval/ + reranking/ + llm/  (hybrid search → cross-encoder → prompt → generate)
   ▼
answer + citations  ──►  UI (one of):
   • React frontend :3000  ← api/ (FastAPI + SSE) :8080      ← primary (newer)
   • ui/gradio_app.py Gradio :7861                           ← original / alt
```

`core/` sits at the bottom: it loads settings, configures logging, and holds the shared schema and startup routine.
`core/` imports no other project package.
Above it the layers go one way: `embedding` → `vectorstore` → `reranking` → `retrieval` → `llm` → `api`.
A lower layer never imports a higher one;
`tests/unit/qa/test_architecture.py` guards this and the "settings-only" rule.

### Stage 1 — `ingestion/` (formula extraction)
- `extract_docx.py` — walks `word/document.xml` **in document order**, preserving heading
  hierarchy and tables (as Markdown). At each formula it inserts a placeholder token
  `⟦Fxxx⟧` and records the OLE `.bin` + image asset. Only depends on `lxml`.
  Only OLE objects whose `ProgID` starts with `Equation` (Equation.3, Equation.DSMT4) are formulas;
  Paintbrush images and other embedded OLE are skipped (QTKĐ 1.141 has 30 of them).
  Headings come from Word heading styles; a direct `w:outlineLvl` counts only when the text starts with a section number of that depth (QTKĐ 1.159 "6.3.2").
- `mtef.py` — parses the MathType "Equation Native" (MTEF) stream from the OLE via `olefile`
  to confirm a formula is recoverable (MTEF v3 = Equation Editor 3.0, v4/v5 = MathType).
- `mtef_to_latex.py` — converts OLE `.bin` → LaTeX via **`mathtype_to_mathml` (a Ruby gem,
  invoked as a subprocess)** → MathML → LaTeX (pure-Python lxml tree walk with a Unicode→LaTeX
  table). Returns `None` on any failure. **Requires Ruby + the gem installed** (`ingestion.ruby_bin`).
  The gem reads MTEF v5 only: Equation Editor 3.0 objects (MTEF v3) and objects the gem fails on go
  through **LibreOffice Math** (`soffice --convert-to mml`, needs `libreoffice-math`, in the image);
  `mathml_to_latex` drops the StarMath `<annotation>` and keeps `<mmultiscripts>` prescripts
  (an empty base attaches them to the previous symbol: t̄_k keeps its k). An empty equation object
  returns `""` and `spike_a` does not count it as a formula.
  `vendor/xsltml/mml2tex.xsl` is a vendored XSLT fallback for MathML→LaTeX.
  `vendor/mathtype_to_mathml/patch.rb` patches the gem at runtime (square roots it drops, nested parentheses, dangling prescripts, read-only OLE); regression fixtures are in `tests/fixtures/mtef/` (`make test-ruby`).
- `omml.py` — converts native Word OMML to LaTeX (present for completeness; corpus has none).
- `spike_a.py` — the runner. For each `.docx`: extracts, dumps every formula's `.bin`+`.wmf`
  to `build/spike_a/assets/<file>/`, converts to LaTeX, replaces `⟦Fxxx⟧` placeholders with
  `$LaTeX$`, writes `<file>.md`, and emits `extraction_report.json` (counts + per-formula
  detail + conversion rate — the verification artifact). Legacy `.doc`/`.xls` are converted by
  LibreOffice first (`ingestion/convert_legacy.py`, cached in `build/converted/`).

### Stage 2 - `ingestion/` (chunker) + `embedding/` + `vectorstore/`
- `ingestion/chunker.py` - **parent-document retrieval**. Each heading section becomes a PARENT
  chunk (full text, stored for context expansion, `is_parent=True`); paragraphs / tables / formula
  blocks within it become CHILD chunks (`is_parent=False`) carrying their `parent_id`. Children
  are what gets embedded and searched; parents are returned to give the LLM full context.
  `chunk_id = sha256(file + section + text)[:16]` (hex), converted to a uint64 for the Qdrant
  point ID. This hashing makes re-indexing idempotent.
- `embedding/embedder.py` + `embedding/batch_embed.py` - the single client of the embedding
  service (`services.embedding_url`): `embed_texts()` (batched with `embedding.batch_size`) and
  `embed_query()`.
- `vectorstore/index.py` + `vectorstore/upsert.py` - embed chunks and upsert them to Qdrant via
  `vectorstore/qdrant.py`. Skips files already indexed (by `file_stem`) unless `--force`.
- `vectorstore/hybrid_index.py` - the in-memory BM25 half of the hybrid index (see Stage 3).

### Stage 3 - `retrieval/` + `reranking/` + `llm/` + `api/` + `ui/`
- `vectorstore/hybrid_index.py` - in-memory BM25 (`rank_bm25`) built lazily by scrolling child
  chunks out of Qdrant. Its tokenizer **deliberately keeps technical codes/units intact** (e.g.
  `1.061:2021`, `MPa`, `bar`) - dense embeddings blur these, so BM25 is required for symbol/code
  precision. The corpus text for each chunk includes `file_stem` + `section_path` so BM25 can
  match QTKĐ numbers. `embedding/sparse_embedder.py` owns `tokenize()` + `sparse_document_text()`.
  After the first build, ingestion updates BM25 per file (`hybrid_index.refresh_files`) instead of re-scrolling the whole collection.
- `retrieval/router.py` - pins a query to a file by QTKĐ number or device alias.
  The number → file map comes from the `procedure` table (the number is read from the document header, not the file name), with a deterministic Qdrant file-name scan only when Postgres is unreachable.
- `retrieval/doc_scope.py` - question categories → document groups (`doc_scopes:` in settings): a question that names no document is searched only in the group of its category (thiết bị chuẩn mẫu → `A_*`, áp suất, nhiệt độ, dung tích, lưu lượng, tốc độ vòng quay, pH, ISO/IEC 17025, thuật ngữ).
  Groups are selected by file name, document title or section title from the profile, so new documents join their group automatically.
  A `priority` category ("thiết bị chuẩn mẫu") also overrides device names the router matched outside its group; an explicit QTKĐ number or TCVN code always wins.
  The group is a preference: when its best rerank score is below `doc_scopes.fallback_min_score` the retriever searches the whole corpus.
  A listing question for a whole group ("những thiết bị chuẩn mẫu nào có trong kho") is answered from the profiles by `query/doc_catalog.try_scope_listing`, not by the LLM.
- `core/outline.py` - Markdown without `#` headings but with numbered sections (A_* equipment guides, TCVN ISO/IEC 17025, TCVN 6165) gets its numbered lines promoted to headings.
  The chunker uses it (real sections with numbers for citations, oversized sections split into "(phần i)" on line boundaries) and so does `retrieval/doc_sections.py`.
  Definition questions ("X là gì / được định nghĩa thế nào / Theo TCVN 6165, X ...") are answered verbatim from term sections and from the TCVN 6165 term table rows.
- `ingestion/jobs.py` - upload accepts only `.docx`/`.doc`/`.pdf` (QTKĐ); older `.xlsx`/`.xls` already in the store stay viewable.
  A document whose Markdown header carries a QTKĐ code is treated as `qtkd` even when its file name does not say so.
  Each QTKĐ number keeps exactly one version in the index: the newer issue year wins (same year: the one processed later), the older one becomes `superseded` (removed from Qdrant, source file + Markdown kept), and deleting the current version re-indexes the newest superseded one.
- `retrieval/retriever.py` - full hybrid pipeline: `embed_query` → `dense_search` (children only) +
  `bm25_search` → `rrf_fuse` (Reciprocal Rank Fusion, k=60) → noise filter → `rerank_hits`
  (cross-encoder) → `fetch_parent` (return the full section). `retrieval/hybrid_retriever.py` holds
  `rrf_fuse`/`filter_noise`/`merge_per_file`/`search_both`; `reranking/reranker.py` holds the
  cross-encoder call. Boilerplate template sections ("Mẫu biên bản", "(Quy định)", …) are filtered
  out before reranking; `NOISE_PATH_MARKERS` now lives once in `vectorstore/noise.py`, and both
  `retrieval/hybrid_retriever.py` and `vectorstore/hybrid_index.py` import it.
  RRF weights each branch by `retrieval.rrf_weight_dense` / `rrf_weight_bm25` (only their ratio matters; default 1:1).
  `python -m evaluation.fusion_sweep` grid-searches the ratio and `rrf_k` through the real `retrieve()`.
  The 2026-10-02 sweep kept 1:1, see `docs/experiments/2026-10-02-weighted-rrf.md`.
  A question routed to N ≥ 2 files gets `max(top_n, retrieval.top_n_per_file × N)` sources, so each file keeps its own budget.
- `ui/gradio_app.py` - Gradio UI on **:7861** (original / alternative UI), run with `python -m ui.gradio_app`.
  Left = streaming chat (Gradio's built-in KaTeX, inline `$...$` enabled via `LATEX_DELIMITERS`).
  Right = source-document viewer with the retrieved child passage `<mark>`-highlighted inside its parent section.
  Gradio does not expose KaTeX to custom HTML, so the viewer loads KaTeX auto-render from `ui/static/katex/` (vendored, offline) through `launch(head=...)`.
  `llm/prompt.py` forces context-only answers, verbatim LaTeX (no recompute), Vietnamese, and `[n]` citations; it falls back to "không tìm thấy" when context lacks the answer.
- `api/` - **FastAPI + SSE backend** for the React frontend, on **:8080** (run with `python -m api.main`,
  or `uvicorn api.main:app`). `api/main.py` builds the app, `api/routes/` holds the route modules,
  `api/services/chat_stream.py` is the SSE stream. Endpoints `GET /api/health`, `GET /api/examples`,
  `POST /api/chat/stream` (SSE). Reuses the SAME pipeline as `ui/gradio_app.py`
  (`retrieval.retriever` + `llm/`: `guards.is_calculation_request` → `retrieve` →
  `prompt.build_messages` → `generator.stream_ollama`).
  `api/spa.py` serves the built React app from `paths.frontend_dist` (`frontend/dist`) with SPA
  fallback, so a native install needs one port and no nginx; Docker still serves it via nginx.
  Login is mandatory (`auth.enabled`, default true): every route except `/api/health` and `/api/auth/login` needs a bearer token, and the React app shows only a full-page login screen until signed in.
  There are two roles (`db.models.UserRole`, migration 018): `viewer` reads, asks and calculates; `admin` does every write (`auth.require_admin`).
  Create the first account with `python scripts/create_admin.py`; after that the admin manages accounts in the "Quản trị" tab (`api/routes/users.py`: create, change role, lock, reset password; accounts are never deleted, at least one active admin stays, an admin cannot demote or lock itself).
  `GET /api/documents/{id}/download` returns the original upload (same format) as an attachment named after the display name.
  Each SSE source carries `quote` (`retrieval/quote.py`): its matched children plus the formula each one refers to (a "trong đó" definition line brings the formula above it, a lead-in ending in ":" the formula after it), shown in the panel's "Đoạn trả lời" box.
- `api/services/answer_router.py` - một bộ định tuyến duy nhất: danh sách handler có thứ tự (`AUTO`, `CALC`), handler đầu tiên trả lời được thì thắng, còn lại đi RAG; thêm nhánh mới bằng cách thêm handler và ≥ 3 câu vào `tests/unit/api/route_cases.jsonl` (`make route-eval`).
  `api/services/chat_stream.py` chỉ phát SSE và chạy `_rag_events`; Gradio không dùng router.
  `api/services/route_log.py` ghi mỗi câu hỏi qua API một dòng vào `chat_route_log` (migration 020; `routing.log`, giữ 180 ngày, `store_question`), gồm nhánh, handler đã xét, tài liệu, cờ kiểm tra; `done` có thêm `route`, `family`, `request_id`.
- `api/services/chat_stream.py` — **chat chỉ còn nhánh văn bản**: câu hỏi đi thẳng
  `retrieve` → `build_messages` → `stream_ollama`, không còn bộ phân loại intent hay
  nhánh `data`/`mixed`. SSE event: `status` | `sources` | `delta` | `done{answer,sources}` |
  `error`. Câu hỏi nêu tên chung của nhiều loại thiết bị ("áp kế pít tông" → kiểu H3000 /
  tiêu chuẩn) được nhận diện ở `query/device_ambiguity.py`: câu trả lời liệt kê từng loại và
  trả lời riêng từng QTKĐ thay vì chọn một loại làm câu chung.
  Request có `mode`: `"auto"` (mặc định) như trên; `"calc"` là nút **Tính toán** ở khung hỏi đáp (`_calc_mode_events`): chỉ đi qua yêu cầu chuẩn → phép tính cơ bản → quy đổi đơn vị → công thức đã duyệt (`try_calc(forced=True)`, không cần động từ "tính"), không có nhánh trả lời bằng tài liệu; không khớp công thức thì trả `CALC_MODE_NO_FORMULA` (quản trị thấy link công thức chờ duyệt).
  Trạng thái nút lưu theo từng hội thoại (`Conversation.calcMode`), câu hỏi gửi ở chế độ này mang `Message.mode = "calc"`.
  Ngữ cảnh LLM của một mục dài (`retrieval.context_builder.window`) dựng từ
  khối trọn quanh MỌI đoạn con khớp của mục trong pool rerank (`anchor_texts`, theo thứ hạng
  RRF): mỗi đoạn neo kéo công thức nó nói tới và danh sách "trong đó" của công thức (mô hình
  khối của `retrieval/quote.py`), lần lượt tới hết ngân sách, phần dư mở rộng quanh các đoạn
  neo; không dành chỗ cố định cho đầu mục. Panel nguồn chỉ trích `llm.context.quote_anchors`
  đoạn khớp nhất. Ngân sách chia theo thứ hạng nguồn trong `total_context_chars` (đã trừ câu
  trả lời, 2,5 ký tự/token đo thật): nguồn trên lấy trước, nguồn dưới giữ chỗ
  `min_block_chars`, trần `max_block_chars` không áp cho nguồn top. Ngữ cảnh vượt num_ctx thì
  Ollama cắt prompt.
- `frontend/` — **React 18 + TypeScript + Vite + Tailwind** web UI (Docker nginx on **:3000**,
  proxies `/api` → the `api/` package; dev server is Vite on **:5173**). A 1:1 rebuild of
  `design/kiemdinh.html`, now **wired to the real backend**: `src/services/liveApi.ts`
  (`streamChat` SSE, `fetchExamples`, `pingHealth`) drives the chat. Answers render through
  `src/components/common/Markdown.tsx` — `react-markdown` + **`remark-gfm`** (pipe tables) +
  `remark-math`/`rehype-katex` (verbatim `$LaTeX$`, lenient mode) + `rehype-raw` for clickable
  `[n]` citation chips; a live source panel highlights `child_text` inside `parent_text`.
  Conversation history persists in `localStorage` (`src/store/persistence.ts`) and prior turns
  are replayed as short-term LLM memory (`toHistory` in `src/store/useAppStore.ts`).
  `src/services/mockEngine.ts` now retains only demo data + timing for the Documents/Guide tabs.
  Document viewer (`components/docs/DocContentPane.tsx`) shows the ORIGINAL file in its own
  scroll area: `.docx`/`.doc` via `docx-preview`, `.xlsx`/`.xls` via an Excel-like renderer in
  `components/docs/xlsx/` (ExcelJS, lazy-loaded; merges, borders, fonts, VN number formats,
  never silently truncates a number). Legacy `.doc`/`.xls` come from
  `GET /api/documents/{id}/preview`, which serves the LibreOffice-converted copy
  (`ingestion/jobs.py` `get_preview_path`). The source-excerpt viewer renders through
  `components/common/SourceExcerpt.tsx`: Markdown section with the quote highlighted by
  source offset (no `rehype-raw`).
  Formula review (`components/docs/FormulaReviewPanel.tsx`, `components/docs/formula/`): each row shows the formula (KaTeX), a "chỉ là ký hiệu" tag for formulas without "=", and ✕ to dismiss; the ⋯ menu dismisses all symbol-only formulas at once.
  The editor is five numbered steps with a ✓/○ checklist (`suggest.ts` `readySteps`, same rules the server checks on approval): formula (MathLive `MathInput.tsx`, lazy-loaded, offline fonts from KaTeX), calculation (`expr.ts` renders the engine expression readably), quantities, conditions, one test case.
  `UnitField.tsx` picks a unit from the list or takes a typed one.
  The guide (`components/guide/`) has one part per task (bắt đầu, hỏi đáp, tính toán, tài liệu, công thức, câu hỏi thường gặp) listed in `guideParts.tsx`; `#huong-dan/<id>` opens a part from any screen (the formula panel links to `#huong-dan/cong-thuc`). Keep its text in line with what the screens actually do.
  `frontend-legacy/` is the earlier plain-JS React prototype, kept for reference. Quick local
  run of the api + Vite together: `./run.sh`. See `frontend/README.md`.
- `query/kb_answer.py` - reviewed knowledge table answered before RAG, without the LLM; off by default (`kb.enabled`).
  It answers only when all five rules in the module docstring hold (procedure named, approved alias verbatim, no unexplained words or numbers, answer type matches); semantic similarity is only logged.
  `query/kb_store.py` keeps versions and history: an edit, a changed import or a changed source document sends a row back to review; aliases are approved separately.
  Admin review page "Bảng tri thức" in the Tài liệu tab (`api/routes/kb.py`, migration 021); any user can "Báo sai" an answer.
  Run `make kb-eval` after any change; the flag stays off until it passes with 0 wrong matches (`docs/experiments/2026-12-14-kb-gate.md`).
- `query/units.py` - closed unit table on pint (Decimal, offline); user text never goes to pint directly (`kg/cm2` means kgf/cm², `r/min` counts revolutions). `calc.extended_units` (`CALC_EXTENDED_UNITS`, on by default) makes `query/unit_convert.py` use it (psi, mbar, °C/°F, r/min...); `evaluation/calc_ui/score.py` uses the same table.
- `query/phieu/` - calculation slip (`docs/superpowers/specs/2026-12-15-phieu-tinh-design.md`): `extract` asks the model for a JSON slip (Ollama `format`), `check` re-reads every number and unit from the question and decides compute / ask / refuse / passthrough, `answer` computes with Decimal and writes the templated reply. Pure functions; `flow.py` runs one turn and the server-side follow-up (the client returns `done.phieu_cho` in `ChatMessage.phieu`, the server re-checks every number against the user turn it names, max 2 rounds), `shortcut.py` decides whether `basic_calc` used every number. `catalog.VERDICT` adds two ops that conclude Đạt/Không đạt (`van_an_toan`, `tut_ap_ban_tao_ap`); `verdict.py` calls `basic_calc.valve_verdict` / `pressure_drop_verdict` (same code as the shortcut), the limit is quoted from retrieved sources and without a source there is no verdict. `api/services/answer_router.py` wires them as handlers `phieu_tiep` / `phieu` only when `calc.phieu.enabled` (`CALC_PHIEU_ENABLED`, default on; flag off keeps `AUTO`/`CALC` unchanged); routes `phieu.answer|ask|refuse|shortcut_yield`, details in `chat_route_log.flags.phieu`. A wrong confident number is worse than a question back, so new doubts go to `ask`.
  Frontend (`answerLabel.ts`, `toHistory` in `useAppStore.ts`): the bot message keeps `done.phieu_cho` and resends it as `history[].phieu` on the next turn only; labels for `phieu.answer` (with Đạt / Không đạt read from the closing `**…**`), `phieu.ask` and `unreviewed`.
- `llm/number_check.py` - numbers in an answer must be in the context sent to the model. `llm.number_check.pair_mode: warn` (default) flags a number that appears nowhere and only logs unseen (number, unit) pairs; `enforce` flags the pair itself (unit from the same expression, or from the header / caption of the table holding the number; no unit conversion).
  `llm/required_points.py` (`llm.required_points`): an answer lacking a phrase its cited source states gets that source line appended verbatim.
  Every Ollama call sends `temperature 0` and `llm.chat.seed`; a prompt that nearly fills `num_ctx` is logged.
- `core/latex.py` - shared `fix_latex` normalizer (strip backticks around `$…$`; `\[…\]`/`\(…\)` →
  `$$…$$`/`$…$`; collapse `\\` → `\`) imported by **both** `ui/gradio_app.py` and the `api/`
  package (was duplicated); mirrored in the frontend as `liveApi.fixLatex`.
  Regression: `tests/unit/core/test_latex_fix.py`.
  `core.latex.restore_formulas(answer, context)` runs after `fix_latex` in the api, Gradio and `answer_eval`: it puts back the context's verbatim LaTeX when the model only changed a formula's form (qwen2.5:7b adds or drops `\left \right`, adds `\tag`), see `docs/experiments/2026-10-05-7b-answer-fixes.md`.
- `formula_registry/` - reviewed formula registry (PR #3), see `docs/FORMULA_DRAFT_APPROVAL.md`.
  `ingestion/jobs.py` registers one pending draft per extracted formula before embedding (`_register_formula_drafts`); a draft is never approved automatically. A draft is executed only when `calc.phieu.unreviewed_formulas` (`CALC_UNREVIEWED_FORMULAS`, default off) is on AND it passed the machine check (see below); every such answer starts with the ⚠ "chưa duyệt" line and `done.unreviewed`.
  Router `formula_registry/api.py` is mounted in `api/main.py`: admin creates, edits, approves and rejects drafts (the recorded reviewer is the signed-in account), anyone can calculate with an approved formula.
  Calculation uses the bounded Decimal engine `formula_lab/engine.py`; changing or deleting the source document invalidates its formulas.
  The SQLite store is `paths.formula_registry_db` (`FORMULA_REGISTRY_DB`); back it up together with `TC_DL/`.
  Chat first attempts supported generic arithmetic in `query/basic_calc.py`, then approved registry formulas in `query/chat_calc.py`; unsupported calculations receive `llm.guards.CALCULATION_GUIDE`. Generic arithmetic never approves or executes registry drafts.
  A calculation request is a calculation verb (`calc.intent_pattern`) or a value question ("là bao nhiêu") with at least `calc.min_given_values` numbers that are not document codes.
  An approved formula with a generic title (`calc.generic_title_pattern`: trung bình, hồi quy, độ lệch chuẩn) applies only when the question names its document or every word of the title, so it cannot take over a basic mean / difference / error question.
  A method question without any given number (`calc.method_pattern`, `chat_calc.is_method_question`) goes to the documents: no formula, no calculation guide, no arithmetic block.
  A question that names a QTKĐ/QTHC number uses only that document's formulas (approved and pending), never a same-named formula of another document; a device name alone does not restrict them (generic names point at sibling documents such as 1.159 / 1.160).
  If the LLM still writes arithmetic whose numbers are not in the sources or the question (`llm.number_check.arithmetic`, the 7B summed 10.2 + ... + 10.1 to 52), the answer is replaced by the calculation guide (admin: pending formula links).
  For an admin (role from the token, `api/routes/chat.py`) the guide is replaced by the matching pending drafts (`chat_calc.pending_matches`, named from the document's lead-in line through `formula_registry.analyze.describe`), each linked as `#cong-thuc/<document_id>/<draft id>`; the React app opens that draft in the document's "Công thức và phê duyệt" tab (`services/formulaLink.ts`, `actions.openFormula`).
  A variable's custom unit ("r/min") is accepted from the extraction only when it is exactly that unit.
  `formula_registry/analyze.py` suggests a draft from the formula's LaTeX and the document's "trong đó" lines: engine expression (overline → `_tb`, `Δt` → `delta_t`, `\frac{\sum_{i=1}^{N} x_i}{N}` → `mean(x)` with `x` a series), variables, meaning, units and title.
  Drafts are created with it at ingestion, and `POST /api/formula-drafts/{id}/analyze` re-runs it while the reviewer edits; it only suggests, never approves.
  `proposal.latex` holds a reviewer-corrected formula; `source.latex` always stays the verbatim extraction.
  `POST /api/formula-drafts/{id}/dismiss` (admin) marks a formula that needs no calculation as rejected with `review.decision = "dismiss"`; saving the draft again brings it back to review.
  Units: `formula_lab/engine.py` `unit_info()` accepts the `UNITS` table (incl. °C, %RH) and reviewer-typed custom units, which only match themselves (no conversion).
  Machine check (`formula_registry/machine_check.py`, `dimension.py`, spec 2026-12-15 section 10): `Registry.check_machine` stores `machine_check` on each unapproved draft (M1 source intact + verbatim LaTeX, M2 expression = analysis of the LaTeX, M3 labels/units from the document and in the unit table, M4 dimension + scale factor, M5 test cases, M6 not in `formula_registry/data/blocklist.json` (26 suspect formulas, keyed by sha256(document_id + normalized LaTeX)) and not rejected).
  A pass never approves anything: `status` stays `pending_review`, `Registry.machine_checked()` / `compute_unreviewed()` are separate from `approved()` / `compute()` and the phiếu tính uses them only behind `calc.phieu.unreviewed_formulas`; an edit, a changed document or a new `CHECKER_VERSION` voids the result.
  Formulas in the phiếu catalog (`query/phieu/formulas.py`): with `calc.phieu.enabled` the `approved_formula` handler is off and approved formulas (plus machine-checked ones behind the flag) enter the model's catalog as `ct:<id>` ops, picked per question by the same filters as `chat_calc` (named document, generic title, variable/title coverage). Each variable's declared unit converts the user's numbers; the engine (`formula_lab/engine.calculate`) computes; `quantity.mismatch` refuses a named quantity the formula does not compute. A pending slip carries the formula `revision`; a changed revision voids it.
  `python -m formula_registry.machine_report` checks the whole registry and prints the pass count; admins see the result per formula and run it from the document's "⋯" menu.
  `formula_lab/` holds the experiments and benchmarks that chose this approach (`TC_DL/TIEN_DO_NGHIEN_CUU_CONG_THUC.md`); only `engine.py` and `data/` are runtime code.
- `retrieval/doc_profile.py` + `query/doc_overview.py` - document profile built from the Markdown: code (QTKĐ/TCVN), title, verbatim "Phạm vi áp dụng", section list and device-model keywords.
  The router pins a question to a document by TCVN/ISO code or model keyword through it.
  Questions "để làm gì / nói về gì / gồm những mục nào" that name a document are answered from the profile without the LLM (patterns in `doc_profile:` of settings).
  The profile also yields the device name from the title (`subject`, "lưu lượng kế chất lỏng"), so the router pins documents by name without a device-alias row; a name that only confirms an explicit QTKĐ number adds no other document.
- `retrieval/doc_sections.py` + `query/doc_sections.py` - questions about a structural section of a named document (phương tiện kiểm định, điều kiện và chuẩn bị, chu kỳ, cơ quan biên soạn, thuật ngữ "X là gì") are answered with that section verbatim, without the LLM (`doc_sections:` in settings).
  Comparison questions over named documents get a verbatim "thông tin chính" block (scope, conditions, cycle) prepended to the LLM context.
  `query/doc_catalog.py` answers "những QTKĐ nào liên quan đến X" from every profile; `query/synonyms.py` adds the document's own term to the question ("độ kín" → "độ tụt áp", `query_synonyms:`).
  Chat tries catalog → sections → overview before retrieval; each returns `None` to fall back to RAG.
- `retrieval/doc_tables.py` + `query/limit_clarify.py` - "... có đạt không?" whose limit is looked up in a captioned table ("Bảng C.1: Sai số cho phép ...") asks back for the parameters the question leaves out (other columns, "(Theo ... và ...)" in the limit header, the differing part of the table names) instead of letting the LLM pick a cell.
  Once the parameters narrow it to exactly one row of one simple table, it decides deterministically; a follow-up that only supplies the parameters is joined to the previous question (`limit_clarify:` in settings).
- `query/standard_requirement.py` - "chuẩn mẫu phải có đặc tính đo lường thế nào" for a device with a range "(0 đến 10) bar" and a "cấp chính xác 2" is answered before any calculation guard, without the LLM.
  The standard must cover the device range, and its allowed error must be ≤ ratio × the device's allowed error = (Max − Min) × class / 100 (Decimal engine).
  The ratio (1/4...) is quoted from the "Phương tiện kiểm định" section of the document the question names (clauses conditioned on accuracy are matched to the class); a missing document or several unresolved ratios give no number.
- `retrieval/hybrid_retriever.filter_noise` keeps an appendix whose real title is content ("Bình định mức - Yêu cầu chung") even when `vectorstore/noise.py` flags its bare or "(Quy định)" path; appendices titled "Mẫu ..." stay filtered.
- `knowledge/doc_summary.py` - LLM summary written after ingestion (background thread, table `document_summary`, migration 016).
  It stays a draft until an admin approves it in the "Tóm tắt và phê duyệt" tab (`api/routes/summaries.py`); only an approved summary answers "tóm tắt / nói về gì".
  Numbers in the summary that are absent from the document are listed as warnings for the reviewer; re-processing a document whose Markdown changed turns its summary back into a new draft.
  Backfill existing documents with `python -m knowledge.doc_summary [stems] [--force]`.
- `evaluation/run_eval.py` - Spike E regression harness. Computes recall@k + MRR for hybrid vs
  dense-only against `evaluation/eval_set.jsonl` (question → expected file_stem + section_path).
  Run this after any retrieval change. Pass goal is recall@5 ≥ 0.85.
- `windows/` - native Windows bundle (no Docker): `build_bundle.py` creates a self-contained folder
  (portable Python 3.12, qdrant.exe, Postgres, ollama.exe, Ruby 3.3, wheels for win_amd64/cp312,
  frontend dist); `install.py` installs per-user under `%LOCALAPPDATA%\QTKD-RAG` with data in
  `data/` (TC_DL, build, Postgres, Qdrant, registry), generates `.env`, initialises Postgres,
  downloads models, runs migration/registration/index, and writes shortcuts + Apps & features entry.
  `launcher.py` starts the stack in GPU-priority order (Ollama → reranker → embedding → API), hosts
  one port (:8080), keeps children in a Windows Job Object, and exposes `setup|models|index|migrate|status`.
  `scripts/migrate_documents.py --source/--out` lets the installer register the seeded corpus.
  Settings: `paths.frontend_dist`, `ingestion.ruby_bin` (portable Ruby); `QTKD_SOURCE_DIR` /
  `QTKD_MARKDOWN_DIR` point data outside the install tree.
  `windows/README.md` is the operator guide.
- `query/intent_model.py` + `intent_training/` - Quyet-Small fine-tuned to classify a question in two tiers before retrieval (CPU, ~0.1-1 s, no text generation); **on by default** (`QUYET_ENABLED=true`), the model is not shipped and the step turns itself off without it.
  Tier 1 `group`: `van_ban` (TCVN/QTKĐ/QTHC/ĐLVN content), `danh_muc` (877 registry listings), `thiet_bi` (device guides, A_*), `tinh_toan`, `khac`; tier 2 `types` is the question form inside the group (`intent_model:` in settings).
  The model lives in `paths.intent_model_dir` (`models/quyet-qtkd`, gitignored, ~1.3 GB); with the feature off or without it/the `quyet` package the chat runs as before.
  Today it is used only as a gate: a confident `van_ban`/`tinh_toan` question skips the 877 registry listing.
  Train with `python -m intent_training.train` (GPU, real questions in `intent_training/data/train_real.jsonl` + template questions from `entities.json`), score with `python -m intent_training.evaluate` on the held-out `data/test.jsonl` (68 inspector questions + hand-written ones, never trained on).
  Changing a label or its description in settings means retraining.
- `evaluation/calc_eval.py` + `evaluation/calc/` - formula-calculation harness: `extraction` (document formula → draft expression/units, no services) and `chat` (question with data → formula, variables, number, cited steps; needs Ollama). Keep the `holdout` split untuned. A formula answer carries `CalcOutcome.steps` (document formula, source, substitution) appended by the engine, not written by the LLM.
- `evaluation/answer_eval.py` - answer-quality harness (coverage / citation / refusal / hallucination)
  against `evaluation/answer_set.jsonl`; `make answer-eval` needs Ollama + services.

## Virtualenvs

- **Project `.venv`** (`requirements.txt`: `olefile`, `lxml`, `scikit-image`) runs Stage 1
  ingestion only (`python -m ingestion.spike_a`).
- **`.venv-dev`** (`requirements-app.txt` + `requirements-dev.txt`) is the harness venv for
  `make check` and every Stage 2-3 command (`vectorstore`, `api`, `ui`, `evaluation`).
  It is the Makefile's default `PY`; build it with
  `python3.11 -m venv .venv-dev && .venv-dev/bin/python -m pip install -r requirements-app.txt -r requirements-dev.txt`.
- `kotaemon/.venv` (sibling repo `../kotaemon`) is only for **Mode B**; this repo's Docker stack
  and harness do not need it. The Stage 2-3 deps live in `requirements-app.txt`, not `requirements.txt`.

## Local services (all Docker, must be running for Stages 2-3)

| Service    | Port  | Model / detail                                   |
|------------|-------|--------------------------------------------------|
| Embedding  | 8010  | OpenAI-compat `/v1/embeddings`, **1024-dim** (`BAAI/bge-m3`) |
| Reranker   | 8011  | `/v1/rerank` (`BAAI/bge-reranker-v2-m3`)         |
| Qdrant     | 6333  | collection `qtkd_rag` (cosine, 1024 dims), bind mount `./qdrant_storage/` |
| Ollama     | 11434 | **native `/api/chat`** (`llm/generator.py` maps a `/v1` `OLLAMA_URL` to it); model `models.llm_chat` (default `qwen3.5:9b-iq4xs-text`: GGUF IQ4_XS không projector ảnh, tự tạo bởi `docker/ollama/text_model.sh`, xem `docs/GPU_8GB.md`; `llm.chat.think: false` tắt chế độ suy nghĩ; KV cache q8). KHÔNG quay lại `/v1/chat/completions`: endpoint đó BỎ QUA `options` → num_ctx/num_predict không có hiệu lực (đo 2026-06-11). |
| api        | 8080  | `python -m api.main` (FastAPI+SSE) - backend cho React frontend; same pipeline as `ui/gradio_app.py` |
| ui         | 7861  | `python -m ui.gradio_app` (Gradio, KaTeX vendored under `ui/static/katex/`) |
| frontend   | 3000 (Docker) / 5173 (Vite dev) | React UI (nginx, proxy `/api`→api:8080); **đã nối backend thật** (chat SSE + lịch sử/bộ nhớ) - xem `frontend/README.md` |

GPU 8 GB is split Ollama-first: compose starts the reranker only after Ollama is healthy (its healthcheck preloads the chat model, `keep_alive` -1), so the LLM sits 100% on GPU.
Then `reranker` and, after it (compose `depends_on`), `embedding` each go on GPU only if `GPU_MIN_FREE_MB` VRAM is still free (`docker/inference/server.py`), else CPU; with the default IQ4_XS LLM and rerank batch 4 all three fit on 8 GB (260 MiB spare, `EMBED_DEVICE=cpu` to opt out; VRAM per option in `docs/GPU_8GB.md`).
`core/startup.py` logs an error when Ollama runs partly on CPU.

Service URLs, ports, and model names are **not** hardcoded in code: they come from
`config/settings.yaml` and are read at call time via `get_settings()` (see "Cấu hình" below).

## Cấu hình

`config/settings.yaml` is the single source of truth for every runtime parameter and model name.
Never hardcode a service URL, port, model name, or threshold in code - read it via
`core.settings_loader.get_settings()` at call time (not at import), so tests can override it.

Environment variables override the YAML with `${VAR:-default}` (or `${VAR}` for a required value).
`.env` is loaded once at startup; disable it in tests with `QTKD_LOAD_DOTENV=0`.
Inspect any effective value with the CLI:

```bash
python -m core.settings_loader get retrieval.top_k
```

`core/startup.py` runs once at every entrypoint (API lifespan, Gradio, CLI).
With `APP_ENV=production` it refuses to start when `JWT_SECRET_KEY` is missing, is a placeholder the repo used to ship, or is shorter than 32 bytes, or when `POSTGRES_PASSWORD` is the dev default.
In development a missing `JWT_SECRET_KEY` gives a random per-process key (tokens die on restart).
It also warns about services that do not answer and logs an error when the embedding / reranker service runs a different model than settings.

`config/logging.yaml` configures logging.
The only code allowed to read `os.environ` is `core/settings_loader.py` and `core/logging_setup.py`.
`tests/unit/qa/test_architecture.py` guards both this rule and the layer direction.

## Commands

```bash
# Stage 1 — extract formulas + build clean Markdown (project .venv; needs Ruby + mathtype_to_mathml gem)
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python -m ingestion.spike_a                      # reads TC_DL/, writes build/spike_a/
python -m ingestion.spike_a SRC_DIR OUT_DIR      # custom paths

# Stage 2 - index into Qdrant (.venv-dev; Docker services up)
python -m vectorstore.index                      # incremental; skips already-indexed files
python -m vectorstore.index --force              # re-index everything
python -m vectorstore.index --query "phạm vi van an toàn 1400 bar"   # smoke-test query

# Stage 3 — run the chatbot UI (→ http://localhost:7861)
python -m ui.gradio_app

# Stage 3 - run the API backend for the React frontend (→ http://localhost:8080)
python -m api.main

# Eval — retrieval regression (run after any retrieval change)
python -m evaluation.run_eval                    # hybrid vs dense, recall@k + MRR
python -m evaluation.run_eval --mode hybrid -v

# Windows native bundle (no Docker; build once, install per machine)
python windows/build_bundle.py --out dist/QTKD-RAG --zip
```

Verification gates: `extraction_report.json` (Stage 1 formula fidelity), `evaluation/run_eval.py`
(Stage 3 retrieval), and **`make check`** — lint, backend unit tests and the formula-fidelity
guard (`scripts/check_fidelity.py`: every formula in `extraction_report.json` has LaTeX and every
`.md` span matches the report, 1066/1066 as of 2026-11-30), no Docker needed. The `frontend/` has its own gate (ESLint + Prettier + Vitest were added
as the refactor safety net):

```bash
cd frontend && npm install
npm run typecheck && npm run lint && npm run test && npm run build
```

## Conventions

- All user-facing strings, prompts, comments-about-domain, and doc-section names are in
  Vietnamese; keep that.
- `build/` is generated output — safe to delete and regenerate; don't hand-edit.
- `⟦Fxxx⟧` is the formula placeholder contract between `extract_docx.py` and `spike_a.py`.
- Never recompute or rewrite a formula's LaTeX downstream — it is indexed verbatim and the
  whole point is that the user can trust it against the source image.
