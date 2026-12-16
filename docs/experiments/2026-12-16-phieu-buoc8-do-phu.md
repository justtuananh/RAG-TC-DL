# Phiếu tính bước 8: độ phủ công thức (làm mới bản nháp, đơn vị, bộ phân tích)

Ngày 2026-12-16. Nhánh `justtuananh/phieu-buoc8-do-phu`, tách từ `dev` (`8a29842b`).
Cờ `CALC_PHIEU_ENABLED`, `CALC_UNREVIEWED_FORMULAS` vẫn **tắt** mặc định; chat người dùng không đổi.
Máy chủ thật không bị đụng: mọi phép đo chạy trên API tạm (`:18081`), Postgres là bản sao, kho công thức
là bản sao được nạp lại từ corpus và kiểm máy bằng mã nhánh này.

## Tóm tắt số đo

| Việc | Trước (`dev`) | Sau (nhánh này) |
|---|---|---|
| `evaluation.calc_eval extraction` (33 công thức gold có LaTeX) | latex 33/33, biểu thức 31/33, đơn vị 21/33 | **latex 33/33, biểu thức 33/33, đơn vị 24/33** |
| Kiểm máy, bản sao sổ máy chủ để nguyên (195 bản ghi, 9 tài liệu) | **2/195** | không ghi vào bản gốc |
| Nạp/làm mới 10 tài liệu như `/tmp/opencode/regen3.sqlite3` (436 bản ghi) | 7/436 | **20/436** |
| Nạp/làm mới toàn corpus DOCX (41 tài liệu, 619 bản ghi, gồm 1 bản `stale`) | 28/619 | **59/619** (hoặc **64/619** với `--ignore-templates`) |
| Bộ công thức gold đạt kiểm máy (33 công thức có LaTeX) | 13/33 | **21/33** (22/33 với `--ignore-templates`) |
| `evaluation/calc` dev / giữ kín | 30/66 / 13/28 | **31/66 / 13/28** |
| `evaluation/calc_ui` dev / giữ kín | 29/57 / 23/53 | **29/57 / 24/53** |

Chỉ tiêu `calc` dev ≥ 40/66 **vẫn chưa đạt**. Lý do và số từng tài liệu/công thức ở dưới; không nới M1–M6.

## 1. Sửa bảng đơn vị và bộ phân tích

Các sửa nhỏ worker trước để lại được giữ, hoàn thiện và kiểm thử lại:

- `formula_lab/engine.py`: thêm `REGISTRY_EXTRA_UNITS` (`hPa`, `mbar`, `psi`, `mmHg`, `kgf/cm2` cùng hệ số
  `query/units.py`, `h`, `g/cm3`, `N`, `N/m`, `cSt`, `mm2/s`, `Hz`, `r/min`, `L/h`/`L/min` cùng loại `flow_rate`,
  `cm3` cùng loại `volume` với `mL`, `pH`, `1/°C`) và `REGISTRY_UNITS = UNITS | extra`. Bảng `UNITS` dùng chung của
  `basic_calc`/`chat_calc`/`unit_convert` **giữ nguyên** nên chat không đổi khi cờ tắt; `unit_info()`/`calculate()`
  nhận cả hai bảng để tính công thức đã kiểm.
- `formula_registry/dimension.py`: dùng `REGISTRY_UNITS`, thêm thứ nguyên/hệ số tương ứng (`flow_rate`, `kinematic_viscosity`,
  `rotation_rate`, `frequency`, `ph`, `inverse_temperature`, `force`, `surface_tension`). Bỏ các loại tách rời
  `flow_l_min`/`flow_l_h`/`volume_cm3` để `calculate()` quy đổi được giữa các đơn vị cùng loại.
- `formula_registry/analyze.py`:
  - `_UNIT_ALIASES` thêm `1/oC`, `ºC`, `°C-1`, `g/cm3`, `kgf/cm²`, `kg/cm2`…
  - định nghĩa ký hiệu chuẩn hoá tiếng Việt như `_Parser` (`CPTĐ` → `cptd`), chịu dấu câu trong chỉ số
    (`t_{ch(tg/g),i}`, `tk, tg/g`), gạch trên dùng định nghĩa có chỉ số (`t̄ch` ← `tch,i`), và `δch`/`Δch`
    dùng định nghĩa văn xuôi `ch - số hiệu chính…` khi tài liệu bỏ chữ Hy Lạp.
  - nhận `\sqrt{\sum Δ_i^2/(n-1)}` → `rss(delta)/sqrt(n-1)`; bổ sung ký hiệu mẫu số bị tách khỏi công thức
    (`Q=(V_FD×60)/ $ t` của QTKĐ 1.062) và đơn vị sau công thức (`mbar`, `1/°C`, …).
- `formula_registry/drafts.py`: `register_extraction(..., use_templates=True)` / `generate_from_docx(...,
  use_templates=True)` (mặc định giữ nguyên hành vi ingestion). `--ignore-templates` cho phép bỏ gợi ý template
  lab cũ khi đo độ phủ; không đổi luật kiểm.
- `query/units.py`: thêm `cm3` (`cm³`) vào bảng đóng để cùng hệ số với engine.
- Test: `tests/unit/formula_registry/test_analyze.py`, `test_machine_check.py`,
  `tests/unit/scripts/test_backfill_formula_drafts.py` (và toàn bộ `make check` đạt, xem cuối báo cáo).

Không sửa `formula_registry/machine_check.py`, `CHECKER_VERSION`, danh sách chặn, hay bất kỳ luật M1–M6 nào.

## 2. Script `scripts/backfill_formula_drafts.py`

- Đọc `build/spike_a/extraction_report.json` + Markdown có sẵn (`--corpus ROOT` lặp lại được; mặc định thư mục dự
  án), không cần Ruby/LibreOffice. `--from-docx` gọi `formula_registry.drafts.generate_from_docx`.
- `Registry.add` tạo bản nháp còn thiếu; với bản `pending_review` do máy tạo và **chưa ai sửa/duyệt/từ chối**
  (`history` chỉ có `draft_created`/`draft_refreshed`/`source_restored_for_review`), script cập nhật ngữ cảnh +
  gợi ý mới, tăng `revision`, ghi lịch sử `draft_refreshed`. Bản đã duyệt, đã từ chối hoặc người dùng đã sửa
  (`draft_updated`) không bị ghi đè. Không có chuyển trạng thái sang `approved`.
- Chạy kiểm máy M1–M6 và lưu `machine_check` (trừ `--no-check`); `--report` ghi JSON theo tài liệu, tổng, và
  từng công thức gold (`passed`/`failed`/`no_draft`/`prose` kèm lý do). Chạy lại khi không đổi gì:
  `created=0, refreshed=0`.
- Tài liệu legacy `.doc` bị bỏ qua (`QTHC_1.021_2020` 50 công thức, `QTKĐ_1.016_2014` 5 công thức) vì
  `register_extraction` hiện chỉ nhận DOCX và Markdown của hai tài liệu này không có trong `build/spike_a` máy chủ.

Lệnh đo chính (trên bản sao sổ):

```bash
python scripts/backfill_formula_drafts.py \
  --registry /tmp/registry-buoc8.sqlite3 \
  --corpus . --corpus /mnt/sdc/projects-old \
  --report /tmp/buoc8-report.json
```

## 3. Độ phủ kiểm máy theo tài liệu (bản sao sổ sau khi nạp/làm mới, mặc định giữ template)

| Tài liệu | Bản nháp | Đủ nhãn + đơn vị | Đạt kiểm máy |
|---|---:|---:|---:|
| 2023._QTKD_1.190_2023_DPI_610_ND_24.01.24 | 50 | 26 | 1 |
| QTHC_1.024_2021 | 69 | 5 | 5 |
| QTKD_1.061_2021_ND_V2 | 6 | 3 | 1 |
| QTKD_1.062_2021_ND | 3 | 3 | 0 |
| QTKD_1.063_2021_BPL | 4 | 2 | 0 |
| QTKD_1.071_2022_FINAL | 35 | 7 | 5 |
| QTKD_1.159_2021_ND_FINAL | 210 | 3 | 2 |
| QTKD_1.160_2021_ND_FINAL | 49 | 8 | 0 |
| QTKĐ_1.005_2013_3 | 14 | 3 | 3 |
| QTKĐ_1.017_2014 | 3 | 3 | 3 |
| QTKĐ_1.018_2014 | 16 | 3 | 3 |
| QTKĐ_1.021_2014 | 6 | 3 | 3 |
| QTKĐ_1.037_2021 | 4 | 2 | 1 |
| QTKĐ_1.044_2015 | 5 | 2 | 1 |
| QTKĐ_1.062_2016 | 4 | 2 | 1 |
| QTKĐ_1.085_2017 | 3 | 1 | 1 |
| QTKĐ_1.092_2017 | 12 | 2 | 2 |
| QTKĐ_1.106_2018 | 64 | 4 | 4 |
| QTKĐ_1.107_2018 | 4 | 2 | 2 |
| QTKĐ_1.133_2020 | 2 | 2 | 2 |
| QTKĐ_1.139_2020 | 10 | 1 | 1 |
| QTKĐ_1.140_2020 | 5 | 3 | 3 |
| QTKĐ_1.141_2020 | 2 | 1 | 1 |
| QTKĐ_1.158_2021 | 8 | 4 | 4 |
| QTKĐ_1.197_2024 | 12 | 4 | 4 |
| QTKĐ_1.205_2024 | 7 | 3 | 3 |
| QTKĐ_1.213_2025 | 11 | 4 | 3 |
| HDSD_TAI_LIEU_THU (stale) | 1 | 1 | 0 |
| **Tổng** | **619** | **107** | **59** |

20 tài liệu còn lại trong corpus không có công thức trích được (các tài liệu A_*, TCVN, QTHC 1.021, QTKĐ 1.016/1.033/1.072/1.061_2016…) hoặc là bản legacy `.doc` bị bỏ qua.

## 4. Bộ gold còn thiếu / trượt kiểm máy (12/33 trượt, 1 công thức chỉ có lời văn)

Đạt 21/33: `061-dP`, `037-giamap`, `017-tang`, `017-giam`, `017-hoi`, `005-ttb`, `005-dH`, `021-dt`, `062x-E`,
`085-d`, `141-d`, `197-Ttb`, `197-dT`, `197-od`, `205-d`, `106-hc`, `106-dt`, `107-d`, `139-cl`, `159-tau`, `071-tb`.
Với `--ignore-templates` thêm `190-dP` (22/33).

Trượt (lý do chính, không nới luật):

| Công thức | Lý do |
|---|---|
| `063-Vpl` | M4: hằng số `500` là hằng số khác 10^n, luật coi là đơn vị ẩn (dù là 500 mL). |
| `018-dR` | M3: thiếu định nghĩa `R̄k` và đơn vị `Ω` trong đoạn văn quanh công thức; tài liệu không ghi `Ω` ở dòng định nghĩa. |
| `044-f`, `062x-Q` | M4: hằng số `60` (đổi giây → phút) bị luật coi là hằng số có đơn vị ẩn. Riêng `062x-Q` đã trích đúng biểu thức/đơn vị sau khi bổ sung `t` bị tách khỏi công thức. |
| `044-d` | M3: `v̄k` không có dòng định nghĩa ký hiệu (chỉ có câu văn “Tốc độ quay trung bình…”). |
| `062x-Emin` | M3: `Vmin` không có dòng định nghĩa/đơn vị trong “trong đó” (chỉ xuất hiện ở tiêu đề/văn xuôi). |
| `092-S` | M3: biểu thức `rss(delta)/sqrt(n-1)` đã phân tích được, nhưng tài liệu không ghi đơn vị của `Δi`, `n` và kết quả trong đoạn công thức. |
| `139-hs` | M3: tài liệu ghi đơn vị `kPa/MPa` (hai đơn vị tuỳ thang), không phải một đơn vị xác định. |
| `159-M` | M3: tài liệu ghi `kg/cm3` (có lẽ là `kg/m3`) và `A0` là `Pa`; đồng thời M6: nằm trong danh sách chặn 26 công thức nghi sai. |
| `071-rel` | M3: `Δ`/`P` không có định nghĩa trong cửa sổ ngữ cảnh (định nghĩa bị trích thành các ký hiệu rời `⟦Fxxx⟧`) và khoá ký hiệu không phân biệt `Δ`/`δ`. |
| `190-dP` | M3: bản nháp lấy từ template lab cũ (nhãn `bias` không khớp ngữ cảnh); với `--ignore-templates` thì đạt. |
| `190-ra` | M3: tài liệu không ghi đơn vị kết quả `kg/m3` trong mục công thức; M6: nằm trong danh sách chặn nghi sai. |

`062-tutap` của bộ gold chỉ là quy định bằng lời văn (không có LaTeX để kiểm máy; là `prose`).

## 5. Đo `calc` và `calc_ui` trên API tạm

Cùng cách đo bước 7: `CALC_PHIEU_ENABLED=true`, `CALC_UNREVIEWED_FORMULAS=true`, qwen3.5:9b-iq4xs-text thật,
truy hồi/Qdrant thật; sổ công thức là bản sao đã nạp/làm mới (59/619 đạt kiểm máy). Điểm "trước" lấy từ lượt
bước 7 (`docs/experiments/2026-12-16-phieu-cong-thuc.md`, cùng HEAD `8a29842b`).

| Bộ | Trước dev / kín | Sau dev / kín |
|---|---|---|
| `evaluation/calc` | 30/66 / 13/28 | **31/66 / 13/28** |
| `evaluation/calc_ui` | 29/57 / 23/53 | **29/57 / 24/53** |

- `calc` dev: `symbol` 1→2/13 (D32 — công thức 071-tb dùng bản nháp mới); D19, D28, H16 ra đúng số bằng công
  thức nhưng bộ chấm vẫn ghi `thieu_nguon` (tài liệu 1.085/1.159 không có trong Qdrant/DB máy chủ, hoặc câu
  D28 chọn công thức cùng dạng của 1.071 thay vì 1.159). D29 giờ hỏi lại vì `mPa.s` khác loại `cSt` (đúng thứ
  nguyên); H14 mất số đúng (đi RAG) nhưng trước đó cũng đã trượt `thieu_nguon`.
- `calc_ui` dev: `congthuc` 0→1/19 (D20 dùng công thức 1.071), `tuchoi` **4→3/4** (R05: trước `phieu.refuse`,
  nay rơi `calculation_guide` vì danh mục công thức mới làm model bỏ qua phiếu; đây là hồi quy UX, không phải
  con số sai). Tổng dev giữ nguyên 29/57. `calc_ui` kín `congthuc` 0→1/18 nên tổng kín 23→24/53; không nêu chi
  tiết câu kín.
- Không có con số sai tự tin mới: các câu dev mới ra số (D19/D28/H16, D20, D32, …) đều đúng giá trị; phần trượt
  còn lại là thiếu nguồn SSE (`_document_hits` không có tài liệu trong Qdrant) hoặc bộ chấm không đọc đơn vị
  (`L/h`…), không phải tính sai.
- Độ trễ: `calc` trung vị 2,22 s (p90 7,06 s); `calc_ui` trung vị 2,44 s (p90 10,66 s) — không tăng so với bước 7.

## 6. Nguyên nhân độ phủ còn thấp và đề xuất

1. **184/619 bản nháp không có dấu `=`** (chỉ là ký hiệu/định nghĩa rời) nên không thể thành biểu thức tính;
   loại này chỉ nên bỏ qua khi rà soát, không tính vào "công thức tính được".
2. **Định nghĩa ký hiệu nằm ngoài cửa sổ 700/1200 ký tự hoặc viết trong văn xuôi/tiêu đề** (dạng
   “Mô tả …: ký hiệu”, “lượng cấp phát tối thiểu Vmin”): bộ phân tích chỉ đọc cửa sổ quanh công thức. Đề xuất
   bước sau: thu thập định nghĩa ký hiệu từ toàn văn xuôi tài liệu (hoặc mở rộng ngữ cảnh lưu trong bản nháp).
3. **Không phân biệt hoa/thường của định danh**: `_Symbol.key()`/`match()` và `definitions()` hạ chữ thường nên
   `Δ`/`δ`, `P`/`p`, `R`/`r` trùng khoá (QTKĐ 1.071 `071-rel` là ví dụ). Đề xuất: giữ hoa/thường trong khoá hoặc
   tách ký hiệu Hy Lạp hoa/thường; sửa kèm test.
4. **Template lab cũ** (`formula_lab/data/…/sources.json`) phủ 45 bản nháp; nhãn của chúng không khớp ngữ cảnh
   M3 hiện tại. `--ignore-templates` làm 190-dP và 4 bản khác đạt hơn (64/619; gold 22/33). Đề xuất owner cập
   nhật template hoặc dùng `--ignore-templates` khi chạy backfill sau khi rà soát.
5. **Hằng số đổi đơn vị 60/500 và đơn vị tài liệu ghi sai/mơ hồ** (`kg/cm3`, `A0` là `Pa`, `kPa/MPa`): không nới
   M4 để hợp thức hoá; nên để owner **duyệt thủ công** các công thức đã đối chiếu nguồn (có ca kiểm tra), hoặc
   bổ sung quy tắc tài liệu rõ ràng rồi mới sửa nguồn.
6. **Tài liệu legacy `.doc`** (`QTHC_1.021_2020` 50 công thức, `QTKĐ_1.016_2014` 5 công thức) chưa có bản nháp vì
   `register_extraction` chỉ nhận DOCX; cần chạy qua `convert_legacy` (hoặc mở rộng nhận `.doc` sau khi chuyển)
   và đưa Markdown của chúng vào `build/spike_a`.
7. **Nhiều tài liệu trong corpus chưa có trong DB/Qdrant máy chủ** (chỉ 15/38 tài liệu trên Qdrant): công thức
   tính đúng nhưng `_document_hits` không có nguồn (`thieu_nguon`, D19). Cần owner nạp các tài liệu còn thiếu vào
   kho trước khi đặt lại chỉ tiêu `congthuc`.
8. **Trùng công thức giữa 1.071 và 1.159** (cùng dạng τ = τt·ηt/η): model chọn 1.071 khi câu không nêu số hiệu
   nên lệch nguồn gold (D28). Cần ưu tiên tài liệu được nêu hoặc tên đại lượng khớp ngữ cảnh.

## 7. Tệp thay đổi

- `formula_lab/engine.py`, `formula_registry/dimension.py`, `formula_registry/analyze.py` (và import `REGISTRY_UNITS`
  ở `formula_registry/machine_check.py`, `formula_registry/api.py`) — đơn vị + bộ phân tích.
- `formula_registry/drafts.py` — tham số `use_templates` (mặc định giữ nguyên hành vi cũ).
- `query/units.py` — thêm `cm3` cho khớp bảng engine.
- `scripts/backfill_formula_drafts.py` — nạp/làm mới bản nháp, kiểm máy, báo cáo JSON.
- `tests/unit/formula_registry/test_analyze.py`, `test_machine_check.py`,
  `tests/unit/scripts/test_backfill_formula_drafts.py` — test hồi quy.
- Báo cáo này.
