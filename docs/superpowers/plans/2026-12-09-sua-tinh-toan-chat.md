# Sửa tính toán trong chat (ký hiệu Hy Lạp + trung bình cộng): kế hoạch triển khai

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Câu hỏi tính toán trong chat ra kết quả tất định, đúng cho hai lỗi khách báo: công thức đã duyệt viết bằng ký hiệu Hy Lạp (γ = δmax − δmin) và trung bình cộng của một dãy số.

**Architecture:** Ba chỗ sửa nằm trong hai module tất định có sẵn, không đụng LLM.
- `query/chat_calc.py`: nhận ký hiệu Hy Lạp khi chọn công thức đã duyệt; đọc trực tiếp kiểu "ký hiệu = số"; biến có đơn vị `%`/`1` nhận đơn vị đó khi câu hỏi không ghi.
- `query/basic_calc.py`: thêm phép trung bình cộng bằng Decimal. `basic_calc` chạy trước `chat_calc`, nên một câu trung bình có dãy số sẽ được trả lời bằng trung bình cộng phổ thông, kể cả khi kho có công thức `mean(x)` đã duyệt; hai cách cho cùng một kết quả.

Kèm theo là bộ test hồi quy ở mức module và mức `chat_stream`, rồi một agent độc lập duyệt toàn nhánh.

**Tech Stack:** Python 3.12, Decimal (`formula_lab/engine.py`), pytest. Test chạy trong Docker image `qtkd-app:local`, vì host có Python 3.10.

**Spec:** phần "Chẩn đoán" ngay dưới đây. Nó được tái hiện trong container `api` ngày 2026-12-09.

## Chẩn đoán (spec)

**Lỗi 1.** Công thức F037 "Độ lặp lại γ (2)" của QTKĐ 1.042 đã duyệt. Câu "Cho δmax=0.2;δmin=0.1.Tính giá trị γ?" lại trả về `CALCULATION_GUIDE`. Có ba nguyên nhân nối tiếp nhau:
1. `chat_calc._tokens`/`_fold` chỉ giữ `[a-z0-9]`, nên δ và γ bị bỏ. `δmax` thành `max`, không khớp với khoá `delta_max`. Tên công thức chỉ khớp 1/3. Kết quả là `_rank` trả `[]`.
2. Nếu đã chọn được công thức, LLM trả `unit: null` vì câu không ghi `%`. `_extract` chỉ nhận số không đơn vị khi biến có đơn vị `"1"`, nên mọi biến đều bị loại. `try_calc` trả `None` (không hỏi lại), và câu rơi vào bộ chặn rồi trả `CALCULATION_GUIDE`.
3. Bước trích số phụ thuộc LLM, trong khi câu "ký hiệu = số" đã đủ để đọc tất định.

**Lỗi 2.** Câu "Theo QTKĐ 1.021:2014, giá trị nhiệt độ chuẩn trung bình là bao nhiêu khi lần lượt thu được các giá trị tại các lần đo khác nhau là: 10.2, 10.3, 10.4, 10.2, 10.1?" được trả lời 10,4 °C; đúng phải là **10,24**. Câu không có chữ "tính", nên cả `chat_calc` lẫn bộ chặn đều bỏ qua. `basic_calc` chưa có phép trung bình, nên qwen2.5:7b tự cộng (51,2 bị ghi thành "52"). `number_check` chỉ kiểm số có xuất hiện trong nguồn hoặc câu hỏi hay không, nên "10.4" (có sẵn trong câu hỏi) lọt qua.

## Global Constraints

- Chỉ sửa `query/chat_calc.py`, `query/basic_calc.py`, test và một câu trong `CLAUDE.md`. Không đổi `config/settings.yaml`, prompt LLM chính, `llm/guards.py` hay `formula_registry/`.
- Công thức nháp không bao giờ được thực thi. Chat chỉ tính bằng `Registry().approved()` như hiện nay.
- Số liệu lấy NGUYÊN VĂN từ câu hỏi, giữ dấu âm. Số kiểu Việt (`0,2`, `1 400`, `1.400`) đọc bằng `query.numbers.NUMBER` + `normalize`.
- Câu trả lời và chú thích viết bằng tiếng Việt. Số hiển thị dùng dấu phẩy thập phân (`_fmt` có sẵn của từng module).
- Không đoán đơn vị cho đại lượng có thứ nguyên (Pa, bar, °C, …). Chỉ biến có đơn vị `"%"` hoặc `"1"` mới nhận đơn vị của biến khi câu hỏi không ghi.
- Lệnh test (repo mount chỉ đọc), dùng ở mọi bước "Run":
  `docker run --rm -v "$PWD":/src:ro -w /src --entrypoint sh qtkd-app:local -c "pip install -q -r requirements-dev.txt; python -m pytest -p no:cacheprovider -q <đường dẫn test>"`
  Lệnh này gọi tắt là `DTEST <đường dẫn test>`.
- Làm trong worktree `/home/hiennt/stg/tinh-toan-chat`, nhánh `fix/tinh-toan-chat` tách từ `origin/main` (a0c0b1b7). Chạy `DTEST` từ thư mục worktree. Không commit `test-case/`, `build/`, `TC_DL/`.

## Review Focus

1. Câu viết ký hiệu có dấu cách hoặc gạch dưới ("δ max = 0,2", "δ_max=0,2"): phải khớp như "δmax". Test nằm ở Task 1 và Task 2.
2. Dãy số có số hiệu tài liệu hoặc số lần đo đứng trước ("QTKĐ 1.021:2014", "5 lần đo: 20.1, …"): 1.021, 2014 và 5 không được tính vào trung bình. Test ở Task 3.
3. Biến áp suất không có đơn vị trong câu ("Pcd = 40, Pm = 42"): phải hỏi lại, không được tự gán Pa. Test ở Task 2.
4. Chữ Hy Lạp khác ký hiệu của công thức ("σ=0.2; τ=0.1. Tính γ"): không được chọn công thức γ. Test ở Task 1.
5. Dãy số không cùng đơn vị ("10 bar, 1 MPa"): từ chối tất định, không đưa sang LLM. Test ở Task 3.

---

### Task 1: Nhận ký hiệu Hy Lạp khi chọn công thức đã duyệt

**Files:**
- Modify: `query/chat_calc.py` (`_fold`, `_ASK_FILLER`, `_rank`, `_extract`)
- Test: `tests/unit/query/test_chat_calc.py`

**Interfaces:**
- Consumes (đã có trên `origin/main`, commit a0c0b1b7): `_asked_quantity(message)` lấy đại lượng sau chữ "Tính". `_rank` bỏ công thức nào có từ của đại lượng đó không nằm trong tên, nhãn hoặc khoá biến. `_ASK_FILLER` là các từ không phải tên đại lượng.
- Produces:
  - `_ASK_FILLER` thêm `gia` và `tri`. "Tính giá trị γ" phải còn lại đại lượng {gamma}; không có hai từ này thì công thức γ bị loại vì "giá trị" không có trong tên.
  - `_GREEK: dict[str, str]`: chữ Hy Lạp thường → tên. Gồm: α alpha, β beta, γ gamma, δ delta, ε epsilon, η eta, θ theta, λ lambda, μ mu, µ (U+00B5) mu, ν nu, π pi, ρ rho, σ sigma, τ tau, φ phi, χ chi, ψ psi, ω omega.
  - `_fold(text: str) -> str`: như cũ, thêm bước thay chữ Hy Lạp bằng tên sau khi `lower()` và bỏ dấu. Δ thành δ rồi thành `delta`.
  - `_key_forms(text: str) -> set[str]`: các từ `[a-z0-9]+` của `_fold(text)` theo thứ tự, cộng với mọi cặp từ liền kề ghép lại. Ví dụ "δ max = 0.2" cho {delta, max, 0, 2, deltamax, max0, 02}.
  - `_symbol(key: str) -> str`: khoá bắt đầu bằng tên chữ Hy Lạp thì đổi phần đó thành chữ, ví dụ `delta_max` → `δ_max`. Khoá khác giữ nguyên.

- [ ] **Step 1: Viết test hỏng.** File test hiện chưa import `pytest` và `core.settings_loader.get_settings`; thêm hai import này. Thêm helper `_gamma()`: công thức `F037`, `proposal.title = "Độ lặp lại γ (2)"`, `expression = "delta_max-delta_min"`, `unit = "%"`, biến `delta_max` ("Sai số tương đối lớn nhất", `%`) và `delta_min` ("Sai số tương đối nhỏ nhất", `%`), `conditions = []`, `source = {"file": "QTKD_1.042_2009.docx", "section": "6.3.2.4", "document_id": "D1042"}`.

```python
@pytest.mark.parametrize("q", [
    "Cho δmax=0.2;δmin=0.1.Tính giá trị γ?",
    "Tính γ với δ_max = 0,2 % và δ_min = 0,1 %",
    "δ max = 0.2; δ min = 0.1. Tính độ lặp lại γ",
])
def test_greek_symbols_select_the_formula(q):
    f = _gamma()
    assert chat_calc._rank(q, [f], get_settings().calc) == [f]

def test_capital_delta_matches_delta_key():
    # tên và nhãn cố ý không có trong câu: chỉ khớp được qua khoá delta_p (ΔP) và p_thu (Pthu)
    f = _formula(title="Hệ số rò rỉ", expression="delta_p/p_thu*100", unit="%")
    f["proposal"]["variables"] = [
        {"key": "delta_p", "label": "Độ tụt áp", "unit": "bar"},
        {"key": "p_thu", "label": "Áp suất thử", "unit": "bar"},
    ]
    assert chat_calc._rank("Cho ΔP=0.5 bar, Pthu=10 bar. Tính K",
                           [f], get_settings().calc) == [f]

def test_other_greek_letters_do_not_select_the_formula():
    assert chat_calc._rank("Cho σ=0.2; τ=0.1. Tính γ", [_gamma()], get_settings().calc) == []

def test_extract_prompt_shows_the_greek_symbol(monkeypatch):
    prompts = []
    monkeypatch.setattr(generator, "chat_once",
                        lambda msgs, **k: prompts.append(msgs[-1]["content"]) or "{}")
    chat_calc._extract("Tính độ lặp lại", [_gamma()], get_settings().calc)
    assert "δ_max" in prompts[0] and "δ_min" in prompts[0]
```

- [ ] **Step 2: Chạy để thấy hỏng.** `DTEST tests/unit/query/test_chat_calc.py -k "greek or capital_delta"`. Kỳ vọng: FAIL ở `_rank == [f]` và ở `"δ_max" in prompts[0]`.
- [ ] **Step 3: Cài đặt.** Thêm `_GREEK`, đổi `_fold`, thêm `_key_forms` và `_symbol`, thêm `gia`/`tri` vào `_ASK_FILLER`. Trong `_rank`, so khoá bằng `key in _key_forms(message)` thay cho `key in msg`; vẫn giữ điều kiện `len(key) >= 2`. Trong `_extract`, mỗi biến ghi thành `f'{v["key"]} (ký hiệu {_symbol(v["key"])}) = "{label}" …'` khi `_symbol(key) != key`, còn lại giữ như cũ.
- [ ] **Step 4: Chạy toàn file.** `DTEST tests/unit/query/test_chat_calc.py`. Kỳ vọng: tất cả PASS, kể cả các test cũ.
- [ ] **Step 5: Commit.** `git commit -m "Chat tính: nhận ký hiệu Hy Lạp (δmax, ΔP, γ) khi chọn công thức đã duyệt"`

### Task 2: Đọc "ký hiệu = số" tất định và nhận đơn vị % khi câu hỏi không ghi

**Files:**
- Modify: `query/chat_calc.py` (`_extract`, `try_calc`)
- Test: `tests/unit/query/test_chat_calc.py`

**Interfaces:**
- Consumes: `_fold`, `_key_forms` của Task 1.
- Produces:
  - `_UNITLESS_DEFAULT = frozenset({"1", "%"})`
  - `_resolve_unit(given: object, var_unit: str) -> str | None`, xét theo thứ tự:
    1. `_norm_unit(given)` nếu có.
    2. `var_unit` khi `str(given or "").strip() == var_unit`. Đây là quy tắc đơn vị gõ tay ("r/min") đã có trên `origin/main`; phải giữ.
    3. `var_unit` khi câu không ghi đơn vị và `var_unit in _UNITLESS_DEFAULT`.
    4. Còn lại trả `None`.
  - `_assigned(message: str, variables: list[dict]) -> dict[str, tuple[str, str]]`: với mỗi chỗ `vế trái [=:] số [đơn vị]` trong câu, vế trái là đoạn từ dấu `; , . \n` (hoặc đầu câu) gần nhất tới dấu `=`/`:`. Lấy hai dạng: từ cuối, và hai từ cuối ghép lại, của `_fold(vế trái)`. Dạng nào bằng `_fold(key).replace("_", "")` của một biến thì gán. Số đọc bằng `query.numbers.NUMBER` có dấu `[+-]?` rồi `normalize`. Đơn vị đi qua `_resolve_unit`. Biến không xác định được đơn vị thì bỏ qua. Chỉ trả về biến không phải `series`.

- [ ] **Step 1: Viết test hỏng.** Thêm `GammaRegistry(FakeRegistry)` có `compute` trả `{"status": "ok", "value": str(Decimal(a) - Decimal(b)), "unit": "%"}`, với a, b lấy từ `inputs["delta_max"]` và `inputs["delta_min"]`.

```python
def _no_llm(monkeypatch):
    def fail(*a, **k):
        raise AssertionError("đủ 'ký hiệu = số' thì không gọi LLM")
    monkeypatch.setattr(generator, "chat_once", fail)

def test_assigned_symbols_compute_without_llm(monkeypatch):
    _no_llm(monkeypatch)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc("Cho δmax=0.2;δmin=0.1.Tính giá trị γ?", registry=reg)
    assert out.kind == "answer" and "0,1 %" in out.block
    assert reg.calls[0][2] == {"delta_max": {"value": "0.2", "unit": "%"},
                               "delta_min": {"value": "0.1", "unit": "%"}}

def test_assigned_symbols_with_decimal_comma_and_unit(monkeypatch):
    _no_llm(monkeypatch)
    reg = GammaRegistry([_gamma()])
    out = chat_calc.try_calc("δ_max = 0,2 %; δ_min = 0,1 %. Tính γ", registry=reg)
    assert out.kind == "answer" and reg.calls[0][2]["delta_max"]["value"] == "0.2"

def test_percent_variable_takes_its_unit_when_the_question_has_none(monkeypatch):
    _llm(monkeypatch, {"F1": {"delta_max": {"value": "0.2", "unit": None},
                              "delta_min": {"value": "0.1", "unit": None}}})
    out = chat_calc.try_calc("Tính độ lặp lại với sai số tương đối lớn nhất 0.2, nhỏ nhất 0.1",
                             registry=GammaRegistry([_gamma()]))
    assert out.kind == "answer" and "0,1 %" in out.block

def test_pressure_without_unit_asks_instead_of_guessing(monkeypatch):
    _llm(monkeypatch, {"F1": {"pm": {"value": "42", "unit": None}, "pcd": {"value": "40", "unit": None}}})
    reg = FakeRegistry([_formula()])
    out = chat_calc.try_calc("Pcd = 40, Pm = 42. Tính sai số áp suất chỉnh đặt", registry=reg)
    assert out.kind == "ask" and reg.calls == []

def test_matched_formula_with_no_usable_values_asks(monkeypatch):
    _llm(monkeypatch, {})
    out = chat_calc.try_calc("Tính độ lặp lại γ với 0.2 và 0.1", registry=GammaRegistry([_gamma()]))
    assert out.kind == "ask"
```

- [ ] **Step 2: Chạy để thấy hỏng.** `DTEST tests/unit/query/test_chat_calc.py -k "assigned or percent_variable or pressure_without or no_usable"`. Kỳ vọng: FAIL. Hiện tại LLM bị gọi, `out` là `None`, hoặc kind không phải `ask`.
- [ ] **Step 3: Cài đặt.** Thêm `_UNITLESS_DEFAULT`, `_resolve_unit`, `_assigned`. Trong `_extract`, thay khối tính `unit` hiện có (`raw_unit` …) bằng `unit = _resolve_unit(e.get("unit"), v["unit"])`. Trong `try_calc`, khi không phải `chain`:
  - Tính `assigned = {f["id"]: _assigned(message, f["proposal"]["variables"]) for f in cands}`.
  - Chỉ gọi `_extract` cho những công thức còn thiếu biến.
  - Gộp `extracted[fid] = {**llm.get(fid, {}), **assigned[fid]}`, giá trị đọc tất định thắng.
  - Cuối hàm, nếu `partial is None` và không có `done`/`errors`, trả `_ask(cands[0], cands[0]["proposal"]["variables"])` thay cho `None`.
  - Nhánh LLM ném lỗi vẫn trả `None` như cũ.
- [ ] **Step 4: Chạy toàn file.** `DTEST tests/unit/query/test_chat_calc.py`. Kỳ vọng: tất cả PASS, trừ hai test cũ đã biết trước sẽ đổi. Câu `Q` của chúng ("Pcd = 40 bar, … Pm = 42 bar") giờ được đọc tất định, nên không còn đi qua LLM:
  - `test_value_not_in_question_is_discarded_then_asks`
  - `test_llm_failure_means_fallback`

  Giữ nguyên ý định và kỳ vọng của hai test này, chỉ đổi câu hỏi sang dạng không có dấu `=`: `Q_TEXT = "Van an toàn có áp suất chỉnh đặt 40 bar, áp suất mở van 42 bar. Tính sai số áp suất chỉnh đặt."`. Thêm `test_llm_failure_does_not_matter_when_all_values_are_assigned`: dùng `Q`, `chat_once` ném lỗi, kết quả vẫn là `kind == "answer"`. Test cũ nào khác đổi kết quả là lỗi của code, không được sửa test cho xanh.
- [ ] **Step 5: Commit.** `git commit -m "Chat tính: đọc 'ký hiệu = số' không qua LLM; biến % nhận đơn vị khi câu không ghi; khớp công thức mà thiếu số thì hỏi lại"`

### Task 3: Trung bình cộng tất định trong `basic_calc`

**Files:**
- Modify: `query/basic_calc.py` (thêm `_mean`, gọi trong `_try_basic_calc` ngay sau `_difference`)
- Modify: `CLAUDE.md`: trong câu "General differences, relative errors, user-supplied percentages and unit conversions run deterministically in `query/basic_calc.py`", thêm "arithmetic means".
- Test: `tests/unit/query/test_basic_calc.py`

**Interfaces:**
- Produces: `_mean(text: str) -> str | None`. `text` là câu đã `_fold`. Hàm trả `None` khi câu không hỏi trung bình hoặc không có đúng một dãy từ 2 số trở lên.
  - Từ khoá: `\b(trung binh|binh quan)\b`.
  - Trước khi tìm dãy, xoá số hiệu tài liệu bằng `\b\d\.\d{3}(?:\s*:\s*\d{4})?|:\s*\d{4}\b`. Mẫu này giống `llm.guards._DOCUMENT_CODE_RE`; chép lại, không import, vì `query` không phụ thuộc vào cách đặt tên nội bộ của `llm.guards`.
  - Một phần tử là `[+-]?NUMBER` kèm đơn vị tuỳ chọn: các khoá của `UNITS` trừ `"1"` và `"delta_degC"`, khoá dài thử trước, so theo bảng `_UNITS` (chữ thường → chuẩn) có sẵn, tính cả `°C` và `%`.
  - Dấu ngăn là `;`, `,` có dấu cách theo sau, hoặc ` va `.
  - Có hơn một dãy ≥ 2 số thì trả `None`.
  - Đơn vị phải giống nhau hoặc đều vắng. Nếu lệch, trả `"Không tính được trung bình: các giá trị không cùng đơn vị."`.
  - Kết quả dùng `expression('mean(x)', {'x': [...]})` của `formula_lab.engine`, `quantize(_ROUND)`, rồi hiển thị bằng `_fmt`.
  - Câu trả lời đúng định dạng: `"Trung bình cộng của {n} giá trị ({a}; {b}; …): **{tb}{đv}**.\n\nx̄ = (x₁ + … + xₙ) / n = {tổng}{đv} / {n}."`

- [ ] **Step 1: Viết test hỏng.** File test hiện chưa có `import pytest`; thêm vào.

```python
SCREEN_Q = ("Theo QTKĐ 1.021:2014, giá trị nhiệt độ chuẩn trung bình là bao nhiêu khi lần lượt thu được "
            "các giá trị tại các lần đo khác nhau là: 10.2, 10.3, 10.4, 10.2, 10.1?")

def test_mean_of_the_reported_question():
    answer, refs = try_basic_calc(SCREEN_Q, lambda q: [])
    assert "**10,24**" in answer and "51,2 / 5" in answer and refs == []

@pytest.mark.parametrize("q, expected", [
    ("Tính trung bình cộng của 10,2; 10,3; 10,4", "**10,3**"),
    ("Giá trị bình quân của 5 lần đo: 20.1, 20.3 và 20.2 là bao nhiêu?", "**20,2**"),
    ("Nhiệt độ trung bình khi đo được 10,2 °C, 10,3 °C là bao nhiêu?", "**10,25 °C**"),
    ("Trung bình của 1, 2 và 2 là bao nhiêu?", "**1,6667**"),
    ("Theo QTKĐ 1.021:2014, trung bình của 10.2, 10.3 là bao nhiêu?", "**10,25**"),
    ("Trung bình của -0,2; 0,4 là bao nhiêu?", "**0,1**"),
])
def test_mean_variants(q, expected):
    assert expected in try_basic_calc(q, lambda q: [])[0]

def test_mean_with_mixed_units_is_refused():
    answer, _ = try_basic_calc("Trung bình của 10 bar, 1 MPa là bao nhiêu?", lambda q: [])
    assert "không cùng đơn vị" in answer

@pytest.mark.parametrize("q", [
    "Công thức tính nhiệt độ chuẩn trung bình là gì?",
    "Nhiệt độ trung bình 10,2 °C có đạt không?",
])
def test_mean_without_a_list_is_left_to_rag(q):
    assert try_basic_calc(q, lambda q: []) is None
```

- [ ] **Step 2: Chạy để thấy hỏng.** `DTEST tests/unit/query/test_basic_calc.py -k mean`. Kỳ vọng: FAIL, vì `try_basic_calc` trả `None` cho các câu có dãy số.
- [ ] **Step 3: Cài đặt** `_mean`, gọi trong `_try_basic_calc` sau khối `_difference`: `mean = _mean(text)`; `if mean: return mean, []`. Sửa câu trong `CLAUDE.md`.
- [ ] **Step 4: Chạy toàn file.** `DTEST tests/unit/query/test_basic_calc.py`. Kỳ vọng: tất cả PASS.
- [ ] **Step 5: Commit.** `git commit -m "Tính phổ thông: trung bình cộng của dãy số bằng Decimal, không để model tự cộng"`

### Task 4: Bộ hồi quy ở mức chat (đi qua `chat_stream_events`)

**Files:**
- Test: `tests/unit/api/test_chat_stream.py`, dùng lại `_events`, `_hit` và fixture `_no_faq` có sẵn.

**Interfaces:**
- Consumes: Task 1–3 qua `chat_stream.chat_stream_events(ChatRequest(...), None)`. Registry thay bằng `monkeypatch.setattr(chat_stream.chat_calc, "Registry", lambda: GammaRegistry(...))`. Câu không tính được giờ trả `pending or CALCULATION_GUIDE`, với `pending` lấy từ `chat_calc.pending_matches`, tức `Registry().pending()`. Vì vậy registry giả phải có `pending()` trả `[]`. Định nghĩa lại `GammaRegistry`, `_gamma()` (có `source.document_id`, để đi được nhánh `retrieve_pinned`) và `SCREEN_Q` trong file này; không import từ file test khác.

- [ ] **Step 1: Viết test.** Có thể đã xanh nhờ Task 1–3; nếu có test đỏ thì phải sửa code, không sửa test.

```python
def test_mean_question_is_answered_without_the_model(monkeypatch):
    # retrieval.retriever.retrieve và llm.generator.stream_ollama bị cấm như test đổi đơn vị
    events = _events(chat_stream.chat_stream_events(ChatRequest(message=SCREEN_Q), None))
    assert len(events) == 1 and events[0]["type"] == "done"
    assert "**10,24**" in events[0]["answer"] and "10,4 " not in events[0]["answer"]

def test_greek_question_reaches_the_approved_formula(monkeypatch):
    # Registry = GammaRegistry([gamma]); generator.chat_once bị cấm (đọc tất định);
    # retrieve/retrieve_pinned/_object_out_of_scope/stream_ollama giả như test_calc_follow_up_cites_the_formula_document
    events = _events(chat_stream.chat_stream_events(
        ChatRequest(message="Cho δmax=0.2;δmin=0.1.Tính giá trị γ?"), None))
    assert events[-1]["answer"] != CALCULATION_GUIDE
    assert "KẾT QUẢ TÍNH" in prompts[0] and "0,1 %" in prompts[0]

def test_greek_question_without_approved_formula_still_guides(monkeypatch):
    # Registry rỗng -> hành vi cũ giữ nguyên
    events = _events(chat_stream.chat_stream_events(
        ChatRequest(message="Cho δmax=0.2;δmin=0.1.Tính giá trị γ?"), None))
    assert events[-1]["answer"] == CALCULATION_GUIDE
```

- [ ] **Step 2: Chạy.** `DTEST tests/unit/api/test_chat_stream.py`. Kỳ vọng: tất cả PASS.
- [ ] **Step 3: Chạy cổng đầy đủ.** Trong Docker: `ruff check` + `ruff format --check` trên `LINT_PATHS` của Makefile, rồi `python -m pytest -m unit tests/unit -p no:cacheprovider -q`. Kỳ vọng: không có lỗi lint, không có test FAIL. Những test vốn đỏ trước nhánh này phải được liệt kê kèm bằng chứng chúng đỏ trên `main`.
- [ ] **Step 4: Commit.** `git commit -m "Hồi quy chat: câu trung bình cộng và câu ký hiệu Hy Lạp của khách"`

### Task 5: Agent độc lập duyệt kết quả

Agent mới, không có ngữ cảnh của người cài đặt. Agent chỉ nhận: file plan này, tên nhánh, và mô tả hai lỗi gốc (hai câu hỏi trong phần Chẩn đoán cùng đáp án đúng: γ = 0,1 %, trung bình = 10,24). Agent không sửa code.

- [ ] **Step 1: Duyệt mã.** Chạy `/code-review high` trên nhánh so với `main`. Đối chiếu từng mục của Global Constraints và Review Focus với diff.
- [ ] **Step 2: Thử đối kháng.** Agent tự viết ít nhất 10 biến thể mới cho mỗi lỗi, không chép từ test của nhánh: cách viết ký hiệu khác, dấu phẩy thập phân, có hoặc không có đơn vị, thêm số hiệu tài liệu, số lần đo, số âm, dãy dài, câu không phải câu tính. Chạy qua `try_calc` (với `GammaRegistry`) và `try_basic_calc` trong Docker bằng một script ở scratchpad (không commit). Mỗi biến thể ghi kết quả thực tế so với kỳ vọng.
- [ ] **Step 3: Chạy lại cổng.** Chạy lại toàn bộ Task 4 Step 3 một cách độc lập.
- [ ] **Step 4: Báo cáo.** Ghi vào `docs/experiments/2026-12-09-sua-tinh-toan-chat-review.md`: các phát hiện xếp theo mức nghiêm trọng, bảng biến thể đối kháng (đạt/trượt), kết quả cổng. Kết luận "chấp nhận" chỉ khi không có biến thể nào cho ra số sai. Một biến thể chuyển sang hỏi lại hoặc từ chối không tính là sai, nhưng phải ghi vào bảng. Biến thể trượt sẽ thành test mới và quay về task sở hữu code đó.
- [ ] **Step 5: Commit báo cáo.** `git commit -m "Báo cáo duyệt độc lập: sửa tính toán trong chat"`

**Ngoài phạm vi:** triển khai lên máy Windows của khách (`windows/build_bundle.py`) và chạy bộ nghiệm thu `test-case/chuc-nang-tinh-toan` (KB4) trên stack thật. Hai việc này làm sau khi nhánh được duyệt.
