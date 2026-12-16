# Phiếu tính bước 9: analyzer đọc định nghĩa văn xuôi, danh sách owner duyệt tay

Ngày 2026-12-16. Nhánh `justtuananh/phieu-buoc9-van-xuoi`, tách từ `origin/dev` (`dfe21d6d`).
Cờ `CALC_PHIEU_ENABLED`, `CALC_UNREVIEWED_FORMULAS` vẫn **tắt** mặc định; chat người dùng không đổi.
Không sửa `main`; không nới luật kiểm máy M1–M6, `CHECKER_VERSION` (`mc-1`) và danh sách chặn 26 công thức giữ nguyên.
Máy chủ thật không bị đụng: mọi phép đo dùng bản sao sổ công thức SQLite và Postgres tạm, API tạm `:18081`
(Qdrant/Ollama/embedding/rerank đọc thật), xong thì xoá container tạm.

## Tóm tắt số đo

| Việc | Trước (`origin/dev`) | Sau (nhánh này) |
|---|---|---|
| `evaluation.calc_eval extraction` (33 công thức gold có LaTeX) | latex 33/33 · biểu thức 33/33 · đơn vị **24/33** | latex 33/33 · biểu thức 33/33 · đơn vị **28/33** |
| Nạp/làm mới toàn corpus (42 tài liệu, 618 bản nháp) — đủ nhãn + đơn vị | 106 | **118** |
| Kiểm máy M1–M6 trên bản sao sổ sau nạp/làm mới | **59/618** | **77/618** (+18, không mất bản nào) |
| Bộ công thức gold đạt kiểm máy (33 công thức có LaTeX) | **21/33** | **26/33** |
| `evaluation/calc` dev / giữ kín (chấm qua API tạm) | 31/66 / 13/28 | **32/66 / 13/28** |
| `evaluation/calc_ui` dev / giữ kín (chấm qua API tạm) | 29/57 / 24/53 | **29/57 / 24/53** |

Chỉ tiêu `calc` dev ≥ 40/66 **vẫn chưa đạt** (32/66). Nguyên nhân còn lại và đề xuất ở dưới; không nới M1–M6.

## 1. Analyzer đọc định nghĩa văn xuôi + sửa các nguyên nhân M3/M4 hợp lệ

`formula_registry/analyze.py`:

- **Toàn văn tài liệu làm nguồn định nghĩa thứ hai** (`analyze(..., document=...)`, có cache theo tài liệu):
  ưu tiên định nghĩa ngay quanh công thức, lùi về định nghĩa thu thập từ toàn văn:
  - dòng `trong đó:` / `x - ...` / `x: ...` (chịu được nhiều math span do trích `.docx` tách ký hiệu, ví dụ `$\Delta$ $ Δ_i $ - ...` của QTKĐ 1.071);
  - **văn xuôi định nghĩa thuật ngữ**: `Lượng cấp phát tối thiểu: Là ..., ký hiệu Vmin tính bằng lít (L).`
    (QTKĐ 1.062 — trước đây `Vmin` nằm ngoài cửa sổ ngữ cảnh công thức), kể cả câu `... $\\delta$ ...`;
  - **bảng ký hiệu** Markdown có cột `Ký hiệu` + `Ý nghĩa`/`Đơn vị`;
  - **dòng dẫn của công thức khác trong tài liệu** (`Tốc độ quay trung bình ... xác định theo biểu thức:` → `v_k` của QTKĐ 1.044) và đơn vị viết sau công thức (`..., r/min`);
  - **lan truyền đơn vị qua các công thức cùng tài liệu** bằng chính bộ kiểm thứ nguyên `formula_registry.dimension`
    (QTKĐ 1.092: `t_c = mean(t_ci)` → `Δ = t_ci - t̄c` → `Δ_i` và `S` cùng °C; `n - số lần đọc` là `1` vô thứ nguyên).
- **Phân biệt hoa/thường** trong khoá so khớp định nghĩa: `Δ` khác `δ`, `P` khác `p`, `R` khác `r`
  (vẫn có phép lùi không phân biệt hoa/thường khi tài liệu chỉ viết một dạng). Khoá biểu thức vẫn viết thường theo schema.
- **Đơn vị lựa chọn cùng loại**: `kPa/MPa`, `kPa hoặc MPa` chọn đơn vị đầu tiên (`kPa`) làm đơn vị chuẩn của công thức;
  engine vẫn quy đổi số liệu nhập từ đơn vị còn lại. **Không** tự đoán `kg/cm3` vì không cùng loại/không rõ tài liệu.
- **Suy đơn vị kết quả từ thứ nguyên** khi mọi biến đã có đơn vị, ưu tiên đơn vị của biến (ví dụ `S` theo °C);
  nhãn chứa "tương đối/phần trăm/tỷ lệ" + biểu thức `× 100` mới nhận `%` (QTKĐ 1.071 `δ = Δ/P × 100`).
- **Template lab cũ** (`formula_registry/drafts.py`): nếu bộ phân tích đọc đủ biểu thức, đơn vị, nhãn từ chính tài liệu hiện tại
  thì ưu tiên tài liệu, template cũ chỉ giữ tên + điều kiện (QTKĐ 1.190 F005 trước đây dùng nhãn `bias` của template).
  `--ignore-templates` của `scripts/backfill_formula_drafts.py` vẫn giữ.
- `formula_registry/machine_check.py` và `formula_registry/api.py` truyền Markdown tài liệu vào analyzer khi kiểm máy / phân tích lại.
  **Không sửa** điều kiện M1–M6, `CHECKER_VERSION`, `dimension.py`, danh sách chặn hay `formula_lab/engine.py`.

Độ phủ kiểm máy tăng 59 → 77/618 (+18, không mất bản nào). 18 bản mới đạt:
QTKĐ 1.190 F001/F005; QTHC 1.024 F048/F049; QTKĐ 1.071 F002/F008/F014/F015/F033;
QTKĐ 1.159 F031/F047; QTKĐ 1.160 F001/F004; QTKĐ 1.044 F004; QTKĐ 1.062 F004;
QTKĐ 1.092 F005; QTKĐ 1.139 F010; QTKĐ 1.213 F009.

## 2. Bộ công thức gold: 21/33 → 26/33

Mới đạt kiểm máy: `044-d` (nhãn `v̄k` lấy từ dòng dẫn công thức 2), `092-S` (lan truyền °C cho `Δ_i`, `S`; `n` = 1),
`139-hs` (đơn vị `kPa/MPa` → kPa; M4 cùng thang), `071-rel` (phân biệt `Δ`/`δ`, `P`; `Δ/P×100` → %).

Còn trượt 7 (cộng 1 công thức chỉ có lời văn `062-tutap`):

| Công thức | Lý do còn lại (không nới luật) |
|---|---|
| `063-Vpl` | M4: hằng số `500` (mL) bị luật coi là hằng số có đơn vị ẩn. |
| `018-dR` | M3: tài liệu không ghi đơn vị `Ω` cho điện trở; không bịa ngoài tài liệu. |
| `044-f`, `062x-Q` | M4: hằng số `60` (đổi giây → phút) bị luật coi là hằng số có đơn vị ẩn. |
| `062x-Emin` | M3 đã đạt (đọc được nhãn `Lượng cấp phát tối thiểu` + L từ mục thuật ngữ); còn **M4**: hệ số `0,01` bị luật coi là hệ số thang 100 lần so với L. |
| `159-M` | M3: tài liệu ghi `kg/cm3` (không rõ có phải `kg/m3`) và `A0` là `Pa`; đồng thời M6 chặn (danh sách 26 công thức nghi sai). |
| `190-ra` | M3: tài liệu không ghi đơn vị kết quả `kg/m3` trong mục công thức; đồng thời M6 chặn. |

Ngoài bộ gold, extraction còn 2 trường hợp đơn vị lệch do **bản gold ghi khác nguyên văn tài liệu**:
`106-hc` tài liệu ghi `°C-1` (analyzer → `1/°C`) nhưng gold ghi `1`; `159-tau` tài liệu ghi `cSt` nhưng gold ghi `Pa.s`.
Không sửa analyzer theo gold ở hai ca này; cần owner xem lại bản gold nếu muốn dùng để chấm.

## 3. Đo `evaluation/calc` và `calc_ui`

Cùng cách đo bước 8: API tạm `:18081` (bản sao Postgres từ sổ tạm, sổ công thức là bản sao đã nạp/làm mới với **77/618** đạt kiểm máy),
`CALC_PHIEU_ENABLED=true`, `CALC_UNREVIEWED_FORMULAS=true`, model `qwen3.5:9b-iq4xs-text`, chạy `evaluation.calc_api` cho cả hai bộ.

| Bộ | Trước dev / kín | Sau dev / kín |
|---|---|---|
| `evaluation/calc` | 31/66 / 13/28 | **32/66 / 13/28** |
| `evaluation/calc_ui` | 29/57 / 24/53 | **29/57 / 24/53** |

- `calc` dev: D30, D33 chuyển trượt → đạt (D33 dùng công thức `071-rel` mới vào danh mục, ra đúng `0,06 %`);
  D32 hồi quy đạt → hỏi lại (mô hình chọn công thức mới `071-rel` thay `071-tb` nên hỏi lại); D29 đi từ hỏi lại sang trả lời
  `180 s` đúng nhưng vẫn `thieu_nguon`; H03/H14 ra đúng giá trị nhưng bộ chấm vẫn `thieu_nguon`/`sai_so` như trước
  (tài liệu 1.044/1.159 không có trong Qdrant/DB tạm). Nửa kín giữ 13/28; một câu kín đổi sang trả lời bằng công thức `E=VFD−VREF`
  (đúng theo công thức đã chọn nhưng khác đáp án gold mong đợi `EFD`), ghi là rủi ro chọn nhầm công thức cùng họ, không phải số sai tự tin.
- `calc_ui`: dev 29/57 và kín 24/53 giữ nguyên; các câu dev đổi nhánh nhưng vẫn trượt (không câu nào ra số sai tự tin mới).
  Nửa kín không nêu chi tiết câu theo quy ước `evaluation/calc_ui/README.md`.
- Độ trễ `calc` trung vị 2,06 s (p90 7,14 s); `calc_ui` trung vị 2,59 s (p90 11,23 s) — không tăng đáng kể so với bước 8.

## 4. Danh sách owner duyệt thủ công

- Tài liệu: [`2026-12-16-phieu-buoc9-danh-sach-duyet-tay.md`](2026-12-16-phieu-buoc9-danh-sach-duyet-tay.md)
  (sinh từ bản sao sổ 618 bản nháp / 77 đạt kiểm máy, **không tự duyệt**).
- Script tái sinh: `python scripts/export_formula_review_list.py --registry <bản sao.sqlite3> --out <file.md>`.
- Mỗi công thức đạt kiểm máy có: tài liệu, mã, link `#cong-thuc/<document_id>/<id>`, công thức nguyên văn, biểu thức, đơn vị,
  định nghĩa từng biến, trạng thái kiểm máy và lý do khuyên duyệt (kèm ghi chú phải tự đối chiếu nguồn + thêm ca thử vì M5
  chưa áp dụng khi chưa có ví dụ). Mục 2 liệt kê công thức có biểu thức nhưng trượt kiểm máy với lý do chưa đủ căn cứ;
  mục 3 tóm tắt bản nháp chỉ là ký hiệu/chưa chuyển được biểu thức nên bỏ qua bằng ✕.
- Cách owner duyệt trên giao diện: **Tài liệu → chọn tài liệu → tab Công thức và phê duyệt → lọc Chờ duyệt → mở công thức →
  Chỉnh sửa đủ 5 bước → Lưu thay đổi → Mở tài liệu gốc đối chiếu → tick xác nhận → Duyệt**. Ghi rõ trong phần đầu tài liệu danh sách.
- Ứng viên nên xem trước (đạt kiểm máy, nhiều giá trị dùng): nhóm QTKĐ 1.071 (`F014`, `F015`, `F033`), QTKĐ 1.044 `F004`,
  QTKĐ 1.062 `F004`, QTKĐ 1.092 `F005`, QTKĐ 1.139 `F010`, QTKĐ 1.213 `F009`, QTKĐ 1.190 `F001`/`F005`, QTKĐ 1.160 `F001`/`F004`...
  (đầy đủ trong tài liệu danh sách).

## 5. Nguyên nhân còn lại và đề xuất

1. **Chỉ tiêu `calc` dev 32/66 còn xa 40/66**: trần chính vẫn là độ phủ công thức (chỉ 77/618 bản nháp đạt kiểm máy; 432/618 không có
   biểu thức) và **tài liệu chưa có trong Qdrant/DB** gây `thieu_nguon` (10 câu dev trong lượt này). Cần owner duyệt tay các công thức
   trong danh sách, nạp đủ tài liệu vào Qdrant/DB rồi mới đặt lại chỉ tiêu `congthuc`.
2. **Thêm công thức chưa duyệt vào danh mục (`CALC_UNREVIEWED_FORMULAS`) làm mô hình dễ chọn nhầm công thức cùng họ**
   (D32 hỏi lại; nửa kín chọn `E` thay `EFD`). Đề xuất: ưu tiên duyệt đúng các công thức chính, siết chọn theo tên đại lượng/tài liệu
   khi nhiều công thức cùng dạng; bước sau nên thêm test chọn công thức cho cặp `E`/`EFD`, `Δ`/`δ`.
3. **Hằng số `60`/`500`/`0,01` trong M4**: giữ luật để không hợp thức hóa hệ số sai; owner duyệt tay các công thức đã đối chiếu nguồn
   (có ca thử) hoặc bổ sung quy tắc tài liệu rõ ràng (ghi rõ hằng số chuyển đơn vị) rồi mới sửa nguồn/M4 theo spec.
4. **Đơn vị sai/mơ hồ trong nguồn** (`kg/cm3`, `A0` là Pa, thiếu `Ω`): không đoán thay tài liệu; để owner đối chiếu nguồn gốc.
5. **Tài liệu `.doc` legacy** vẫn bị bỏ qua khi nạp bản nháp (script chỉ nhận DOCX + báo cáo có sẵn Markdown); cần chuyển `.doc`
   qua `ingestion/convert_legacy.py` và bổ sung Markdown trước khi nạp tiếp.
6. **Bản gold `106-hc`/`159-tau` khác nguyên văn tài liệu** (`1` so với `°C-1`; `Pa.s` so với `cSt`): đề nghị owner/người đo
   xác nhận lại bản gold trước khi dùng làm đích chấm.

## 6. Tệp thay đổi

- `formula_registry/analyze.py` — định nghĩa văn xuôi + bảng + dòng dẫn công thức, phân biệt hoa/thường, đơn vị lựa chọn
  cùng loại, lan truyền/suy đơn vị bằng thứ nguyên, `document` tùy chọn.
- `formula_registry/drafts.py` — truyền Markdown vào analyzer; ưu tiên gợi ý đọc từ tài liệu khi template cũ lệch.
- `formula_registry/machine_check.py`, `formula_registry/api.py` — truyền Markdown tài liệu cho analyzer (không đổi luật M1–M6).
- `scripts/export_formula_review_list.py` — xuất danh sách owner duyệt tay (chỉ đọc sổ, không đổi trạng thái).
- `tests/unit/formula_registry/test_analyze.py`, `tests/unit/formula_registry/test_formula_registry.py` — test hồi quy cho văn xuôi,
  dòng dẫn công thức, hoa/thường Δ/δ, lan truyền đơn vị, đơn vị `kPa/MPa`, template cũ.
- `docs/experiments/2026-12-16-phieu-buoc9-van-xuoi.md` (báo cáo này),
  `docs/experiments/2026-12-16-phieu-buoc9-danh-sach-duyet-tay.md` (danh sách owner).

## 7. Kiểm tra cục bộ tương đương CI

Chạy trong Docker `qtkd-dev:pint` (không cần `.venv-dev` trên host):

- `ruff check tests scripts query intent_training evaluation core api embedding vectorstore reranking retrieval llm scoring ui formula_registry windows` — đạt.
- `ruff format --check` toàn bộ `LINT_PATHS` — 329 tệp đã định dạng.
- `python scripts/check_fidelity.py` — `FIDELITY OK — 1066/1066 công thức`.
- `python -m pytest -m unit tests/unit` — toàn bộ đạt (các test mới ở mục 6 đều qua).

Ghi chú đo: lệnh nạp corpus tương đương bước 8 nhưng dùng bản sao sổ mới:
`python scripts/backfill_formula_drafts.py --registry /tmp/registry-buoc9-final.sqlite3 --corpus /w --corpus /mnt/sdc/projects-old --report /tmp/buoc9-report-final.json`
(42 tài liệu, 618 bản nháp; 1 bản `stale` của bước 8 không tái tạo vì nguồn `HDSD_TAI_LIEU_THU` không còn trong corpus nạp mới;
không ghi vào sổ máy chủ).
