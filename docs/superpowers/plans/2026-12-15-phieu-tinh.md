# Phiếu tính: kế hoạch triển khai

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Mỗi bước dưới đây là một PR riêng từ `main` mới nhất; dừng chờ owner merge theo yêu cầu của từng đợt.

**Goal:** chat tính đúng từ số liệu người dùng nói theo cách của họ, hỏi lại khi thiếu, không bao giờ đưa số sai một cách tự tin.

**Architecture:** model lập phiếu JSON, mã tất định đọc số/đơn vị từ câu hỏi và kiểm, engine Decimal tính, câu trả lời theo khuôn. Đường regex hiện có là đường tắt.

**Tech Stack:** Python 3.12, FastAPI, Ollama `format` (JSON schema), pint, pytest; React/TypeScript.

**Spec:** [`../specs/2026-12-15-phieu-tinh-design.md`](../specs/2026-12-15-phieu-tinh-design.md)

## Global Constraints

- Mọi tính năng mới sau cờ, mặc định **TẮT**; cờ tắt thì hành vi y như trước.
- Không đổi cấu hình máy chủ, không triển khai, không bật cờ.
- Tham số và tên model chỉ ở `config/settings.yaml` + `core/schema.py`; không đọc `os.environ` ngoài `core/`.
- TDD: test đỏ trước, mã sau. `make check` xanh trước mỗi PR (chạy bằng image Python 3.12).
- Chữ cho người dùng viết tiếng Việt; LaTeX công thức giữ nguyên văn.
- Nửa **kín** (`evaluation/calc_ui/split.json`): không đọc câu trả lời từng câu khi sửa mã, không lấy làm ví dụ trong prompt, bảng từ hay test; chỉ báo số theo nhóm.
- Lượt gọi phiếu dùng đúng model và `num_ctx` của chat.
- Chỉ tiêu bộ `evaluation/calc` (owner chốt 2026-12-15, chấm bằng `calc_api`): dev ≥ 40/66, giữ kín ≥ 13/28 (mốc 29 và 11).

## Quyết định owner (2026-12-15, mục 17 của spec)

Khuôn trả lời, không thêm lượt model; công thức không có ví dụ vẫn dùng, kèm ⚠; owner/người đo viết khoảng 30 câu mù trước khi bật; làm bước 8; `kg/cm2` = kgf/cm², ghi rõ trong câu trả lời; bản đầu chỉ kết luận van an toàn và độ tụt áp bàn tạo áp. V06 là việc riêng.

## Review Focus

1. `5 mPa` không được đọc thành `5 MPa` (chỉ khác hoa/thường) → bước 1, Task 4.
2. Cờ đơn vị mở rộng bật: "đổi 5 bar sang psi" không bị nhánh cũ của `basic_calc` trả "đơn vị chưa hỗ trợ" → Task 5.
3. Người dùng trả lời câu hỏi lại bằng một số không đơn vị cho biến có thứ nguyên → hỏi đơn vị, không đoán → bước 3, Task 9.
4. Client gửi `ChatMessage.phieu` bịa số không có trong lịch sử → bỏ phiếu, không tính → Task 9.
5. Hai công thức cùng dạng của hai tài liệu khi câu không nêu tài liệu → hỏi lại tài liệu nào, không tự chọn → bước 7, Task 13.

---

## Bước 0 (PR 1): chia dev/kín, chấm qua API, đo mốc

### Task 1: File chia cố định và chấm theo nửa

**Files:** Create `evaluation/calc_ui/split.json`, `tests/unit/evaluation/test_calc_ui_split.py`. Modify `evaluation/calc_ui/score.py`, `evaluation/calc_ui/README.md`.

**Produces:** `score.load_split() -> dict[str, str]` (id → `"dev"|"kin"`); `score.summarize(cases, rows, manual) -> list[tuple[str, str, bool, str]]` (nhóm, nửa, đạt, lỗi); CLI `--split dev|kin`.

- [ ] Test: `split.json` đúng bằng luật "trong mỗi nhóm, `id` tăng dần, vị trí lẻ → dev, chẵn → kín"; dev 57, kín 53; mỗi id đúng một lần.
- [ ] Test: khi chấm có nửa kín, đầu ra **không** có dòng nào chứa id của câu kín (`TRƯỢT`/`ĐẠT (tay)` chỉ in cho dev).
- [ ] Chạy đỏ → sinh `split.json`, sửa `score.py` → xanh → commit.

### Task 2: Chạy bộ câu qua `/api/chat/stream`

**Files:** Create `evaluation/calc_api.py`, `tests/unit/evaluation/test_calc_api.py`.

**Consumes:** `evaluation.chat_run.done_event`, `evaluation.calc_eval.load_cases/load_formulas`, `calc_ui.score.grade/load_split`.

**Produces:** `to_ui_case(case: dict, formulas: dict) -> dict` (định dạng `calc_ui/cases.jsonl`); `run(cases, out: Path, post: Callable[[dict], dict])` ghi `{id, seconds, answer, route, family, sources}`, chạy tiếp được; CLI `python -m evaluation.calc_api --set calc|calc_ui --out F [--url] [--token-file] [--split]`.

Luật đổi câu `calc` sang câu chấm: `value` → `value` (đơn vị của công thức, câu cơ bản không đơn vị thì chấm số); `ask` → `ask`; `invalid`/`unsupported` → `refuse`; `none` → `method`. Câu có công thức đòi tài liệu của công thức trong nguồn. Nửa: `dev`→`dev`, `holdout`→`kin`. `history` của câu gửi nguyên.

- [ ] Test: `to_ui_case` cho từng loại ở trên, với D04 (`ask`), D38 (`refuse`), N01 (`method`), D43 (câu cơ bản).
- [ ] Test: `run` gửi `history`, bỏ câu đã có trong `out`, ghi `route` và `sources[].file_stem`; lỗi HTTP ghi `error` và đi tiếp.
- [ ] Đỏ → viết → xanh → commit.

### Task 3: Đo mốc

**Files:** Create `docs/experiments/2026-12-15-phieu-moc.md`.

- [ ] Chạy API của `main` trong container tạm (mạng stack, `AUTH_ENABLED=false`, `ROUTING_LOG_ENABLED=false`, kho công thức là **bản sao**, dữ liệu chỉ đọc); không ghi gì lên máy chủ; xoá container sau khi đo.
- [ ] Đo cả hai bộ; ghi số đạt theo nhóm và nửa, độ trễ, commit mã; nói rõ đây là chấm tự động (chấm tay chỉ có ở lượt 2026-12-14). Commit, mở PR 1.

## Bước 1 (PR 2): `query/units.py` + pint, cờ `calc.extended_units`

### Task 4: Bảng đơn vị đóng trên pint

**Files:** Create `query/units.py`, `tests/unit/query/test_units.py`. Modify `requirements-app.txt`, `requirements-app.lock`.

**Produces:**
```python
def lookup(written: str) -> str | None          # tên chuẩn ("MPa", "kgf/cm2", "°F", "r/min") hoặc None
def spellings() -> list[str]                    # mọi cách viết, dài trước (dựng regex)
def dimension(unit: str) -> str                 # pressure, volume, length, area, mass, time, viscosity, speed, flow, temperature, frequency
def convert(value: Decimal, src: str, dst: str) -> Decimal   # Invalid khi khác loại
def factor(src: str, dst: str) -> Decimal | None             # None khi không tỉ lệ (nhiệt độ)
```

Đơn vị: Pa kPa MPa hPa bar mbar psi mmHg kgf/cm2 · mL L · mm cm m mm2 m2 · g kg · s min h · Pa.s mPa.s · mm/min mm/s · L/h L/min m3/h · °C °F · Hz r/min. Cách viết thêm: kg/cm2, kg/cm², phút, giây, giờ, lít, oC, ℃, độ C, độ F, rpm, vòng/phút. pint chỉ nạp khi dùng lần đầu, `non_int_type=Decimal`, `cache_folder=None`; `r/min` = 1/min, `Hz` = 1/s (đếm vòng).

- [ ] Test (đúng số của spec): `convert(5,"kgf/cm2","kPa")==Decimal("490.3325")`; `lookup("kg/cm2")=="kgf/cm2"`; `convert(1500,"r/min","Hz")==25`; `convert(36,"°C","°F")` ≈ 96.8; `convert(25,"psi","bar")` ≈ 1.723689; `convert(760,"mmHg","hPa")` ≈ 1013.250; `convert(3,"kg","m")` raise `Invalid`; `lookup("%RH") is None`; `lookup("M") is None`; `lookup("mPa") is None`; `lookup("MPA")=="MPa"`; mọi đơn vị áp suất/thể tích/… trong `engine.UNITS` quy đổi cho cùng hệ số với engine.
- [ ] Đỏ → viết, thêm `pint>=0.24,<0.26` và khoá phiên bản → xanh → commit.

### Task 5: `unit_convert` dùng bảng mới sau cờ

**Files:** Modify `core/schema.py` (`CalcSettings.extended_units: bool = False`), `config/settings.yaml` (`extended_units: ${CALC_EXTENDED_UNITS:-false}`), `docker-compose.yml` (api), `query/unit_convert.py`, `api/services/answer_router.py`. Test: `tests/unit/query/test_unit_convert.py`, `tests/unit/api/test_answer_router.py`.

**Consumes:** Task 4. **Produces:** `try_convert(message) -> Conversion | None` không đổi chữ ký.

Cờ bật: nhận mọi cách viết của `units.spellings()`, thêm "bằng mấy", "ứng với bao nhiêu"; số hiển thị tối đa 7 chữ số có nghĩa; đơn vị không tỉ lệ (nhiệt độ) ghi công thức `°F = °C × 9/5 + 32`; `kg/cm2` ghi "(hiểu kg/cm² là kgf/cm²)". `_basic_calc` nhường (trả `None`, `ctx.note`) khi cờ bật và `try_convert` nhận được câu.

- [ ] Test cờ tắt: "25 psi là bao nhiêu bar", "350 kPa bằng mấy bar" → `None`; câu cũ cho đúng chữ cũ.
- [ ] Test cờ bật, đúng năm câu `doidonvi` nửa dev: U01 → `3,5 bar`, U04 → `101,325 kPa`, U06 → `490,3325 kPa` và có "kgf/cm²", U10 → `0,012 Pa.s`, U12 → `25 Hz`; thêm "Đổi 5 bar sang lít" → "không cùng loại".
- [ ] Test định tuyến cờ bật: "đổi 5 bar sang psi" đi `unit_convert`.
- [ ] Đỏ → viết → xanh → commit.

### Task 6: Bộ chấm dùng chung bảng đơn vị, ghi tài liệu

**Files:** Modify `evaluation/calc_ui/score.py` (`info` dùng `query.units` cho đơn vị engine không có, bỏ `EXTRA`), `CLAUDE.md`. Test: `tests/unit/evaluation/test_calc_ui_split.py`.

- [ ] Test: `score.has_value("= 1,723689 bar", "1.72369", "bar")`, `has_value("= 0,1723689 MPa", "1.72369", "bar")`; điểm của `results.jsonl` cũ không đổi (dev 12, kín 15).
- [ ] Đỏ → viết → xanh; đo `doidonvi` nửa dev qua API container tạm với cờ bật (chỉ tiêu 5/5), báo nửa kín theo tổng số. Commit, mở PR 2.

---

## Bước 2 (PR 3): lược đồ, bộ kiểm, khuôn trả lời (hàm thuần, chưa cắm)

### Task 7: Danh mục và lược đồ

**Files:** Create `query/phieu/__init__.py`, `query/phieu/catalog.py`, `query/phieu/extract.py`, `tests/unit/query/phieu/test_extract.py`; cấu hình `calc.phieu` (spec mục 15) trong `core/schema.py`, `settings.yaml`.

**Produces:**
```python
@dataclass(frozen=True)
class Var: key: str; label: str; unit: str | None = None; series: bool = False; tolerance: bool = False  # từ gợi ý vai trò ở calc.phieu.cues
@dataclass(frozen=True)
class Op: id: str; title: str; variables: tuple[Var, ...]; kind: str  # basic | verdict | formula
BASIC: tuple[Op, ...]   # sai_so, chenh_lech, trung_binh, phan_tram, ti_so, doi_don_vi
def schema(ops) -> dict                      # mảng phẳng, `so` trước `trich`, có pattern, maxItems 20
def messages(question, ops, pending=None) -> list[dict]
def extract(question, ops, chat=generator.chat_once) -> dict | None   # None khi lỗi/quá giờ/JSON hỏng
```
`generator.chat_once` thêm tham số `schema: dict | None` (đặt `format`) và `presence_penalty: float | None`.
- [ ] Test: thứ tự khoá `ten, so, don_vi, trich`; enum `phep` = id + "khong"; `extract` gửi `presence_penalty` 0 và schema; lỗi mạng → `None`.

### Task 8: Bộ kiểm 8 luật và khuôn trả lời

**Files:** Create `query/phieu/check.py`, `query/phieu/answer.py`, `tests/unit/query/phieu/test_check.py`, `test_answer.py`. Từ gợi ý vai trò: `calc.phieu.cues` trong `settings.yaml`.

**Produces:**
```python
@dataclass(frozen=True)
class Value: key: str; raw: str; value: Decimal; unit: str; span: tuple[int, int]
@dataclass(frozen=True)
class Verdict: status: str  # compute | ask | refuse | passthrough; op: Op | None; values: tuple[Value,...]; missing: tuple[Var,...]; reason: str; detail: str
def check(question: str, phieu: dict, ops: tuple[Op, ...]) -> Verdict
def render(verdict: Verdict, *, unreviewed: bool = False, source: dict | None = None) -> str
```
`reason` lấy đúng danh sách của spec mục 11. Số đọc bằng `query.numbers`; luật bỏ qua số thừa đúng spec mục 5 luật 3.

- [ ] Test theo từng luật bằng phiếu ghi sẵn (chép từ `docs/superpowers/research/.../kq_B_pp0.json`): M03 (số dùng hai lần → `ask`), F10 ("5,000 35"), C03 (khoá không thuộc phép), M01 (`ngoai_danh_muc` + phép → `ask`), R01 (không kết luận), vai trò tráo C01, đơn vị thiếu, dấu chấm mơ hồ, dãy D07.
- [ ] Test `render`: in "Hiểu đề", phép thay số, ⚠ chỉ khi `unreviewed`.

## Bước 3 (PR 4): cắm handler phép cơ bản, đường tắt, hỏi lại, nhật ký

### Task 9
**Files:** Modify `api/services/answer_router.py`, `query/basic_calc.py` (trả thêm số đã dùng), `api/schemas.py` (`ChatMessage.phieu: dict | None`), `api/services/chat_stream.py` (`phieu_cho` trong `done`, `flags.phieu`). Create `query/phieu/followup.py`. Test: `tests/unit/api/test_phieu_route.py`, thêm ≥ 3 câu `route_cases.jsonl`.

**Produces:** `followup.merge(pending: dict, history, message) -> Verdict | None` (kiểm lại toàn bộ với câu người dùng gốc; tối đa 2 vòng); thứ tự handler đúng spec mục 8; `try_basic_calc` trả `(answer, hits, used_numbers)`.

- [ ] Test: cờ tắt → `make route-eval` không đổi; đường tắt nhường khi còn số chưa dùng; lỗi model → hành vi cũ; trả lời bổ sung không đơn vị → hỏi đơn vị; `phieu` bịa số → bỏ; đổi chủ đề → bỏ phiếu chờ; `route`/`ly_do` đúng spec mục 11.

## Bước 4 (PR 5): frontend

### Task 10
**Files:** Modify `frontend/src/services/liveApi.ts`, `store/useAppStore.ts` (`toHistory`), kiểu `Message`, `components/chat/answerLabel.ts`. Test Vitest cạnh từng file.
- [ ] Test: `done.phieu_cho` lưu vào tin nhắn và gửi lại trong `history[].phieu`; nhãn "Công thức chưa duyệt (đã kiểm máy)" khi `meta.unreviewed`.

## Bước 5 (PR 6): van an toàn, độ tụt áp bàn tạo áp

### Task 11
**Files:** Modify `query/basic_calc.py` (tách `valve_verdict(pm, pu, pcd, cu, retrieve)`, `pressure_drop_verdict(limit, unit, drop, retrieve)` từ mã đang có), `query/phieu/catalog.py`, `answer.py`.
- [ ] Test: V02, V04, T01 (dev) qua phiếu ghi sẵn; không trích được giới hạn → không kết luận; hai đường (tắt, phiếu) cùng đầu vào cùng kết quả.

## Bước 6 (PR 7): kiểm máy công thức, chưa dùng trong chat

### Task 12
**Files:** Create `formula_registry/machine_check.py`, `formula_registry/blocklist.json` (26 công thức, khoá `sha256(document_id + LaTeX chuẩn hoá)`), `query/units.py` thêm `expression_dimension`. Modify `formula_registry/store.py` (`machine_checked()`, `compute_unreviewed()`), `api.py`, tab công thức.
**Produces:** `check_record(record, markdown) -> {passed, results:[{id: "M1".."M6", ok, note}], digest, checker_version}`.
- [ ] Test từng M1–M6 (ρgh với h mm và kết quả Pa trượt); cả 26 công thức chặn không bao giờ đạt; `compute()` vẫn chỉ nhận công thức đã duyệt; sửa bản nháp làm mất kết quả kiểm. Báo số công thức đạt trên bản sao kho.

## Bước 7 (PR 8): công thức vào danh mục

### Task 13
**Files:** Modify `query/phieu/catalog.py` (tối đa 5 công thức: lọc theo văn bản câu nêu, xếp bằng reranker), `check.py`, `answer.py`, cờ `calc.phieu.unreviewed_formulas`, handler `approved_formula` tắt khi cờ phiếu bật, `CLAUDE.md`, `docs/FORMULA_DRAFT_APPROVAL.md`.
**Produces:** `catalog.candidates(question, registry) -> tuple[Op, ...]`.
- [ ] Test: công thức chặn/từ chối không vào danh mục; cờ unreviewed tắt thì chỉ công thức đã duyệt; hai công thức cùng dạng hai tài liệu → hỏi lại; câu trả lời công thức chưa duyệt có ⚠ và LaTeX nguyên văn. Đo đủ hai bộ, đối chiếu chỉ tiêu mục 13.

## Bước 8 (PR 9): độ phủ công thức

### Task 14
**Files:** Create `scripts/backfill_formula_drafts.py` (dùng `formula_registry.drafts.generate_from_docx`, chạy trên **bản sao** kho), báo cáo `docs/experiments/`.
- [ ] Liệt kê theo tài liệu: số bản nháp, số đủ đơn vị và nhãn, công thức nào của bộ đo còn thiếu và vì sao. Ghi vào kho thật là việc của owner (thay đổi dữ liệu máy chủ); đặt lại chỉ tiêu `congthuc` sau đó.

## Trước khi bật cờ (không thuộc các PR trên)

V06 sửa riêng; khoảng 30 câu mù do owner/người đo viết; cả hai bộ đạt chỉ tiêu và **0** con số sai tự tin, đọc tay.
