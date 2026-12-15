# Phiếu tính trên máy chủ thật

Ngày 2026-12-15. Máy chủ RTX 3060 Ti 8 GB, stack `qtkd-*`, mã `main` `e9f4e67f` (PR #20, #22–#30). Hai cờ mới
`CALC_EXTENDED_UNITS` và `CALC_PHIEU_ENABLED` mặc định tắt; đã bật tạm để đo rồi tắt lại.

## Kết luận

- Triển khai `e9f4e67f` thành công, cờ mới tắt, bảng tri thức (`KB_ENABLED=true`) giữ nguyên. Với cờ tắt, nhánh của 95 câu định tuyến
  giống hệt bản trước (`9bea66c1`); bộ QA tra cứu 284 câu **không mất câu nào** so với lần so ba model (đúng 267, sai 2, từ chối nhầm 6).
- Bật phiếu tính: `calc_ui` dev **25/57** (mốc 15, worker đo trên API tạm 24), kín **22/53** (22); `calc` dev **29/66** (29), kín **12/28** (12).
  Số trùng với lượt đo trên API tạm. **Chỉ tiêu `calc` dev ≥ 40/66 chưa đạt** (29).
- Phiếu tính **chưa nên bật cho người dùng**: còn **4 câu sai tự tin ở nửa dev** (D31, D35 của `calc_ui`; D11 của `calc`; V06 là nhánh tài liệu có từ trước),
  kín có ít nhất 2 (đếm tự động); và nó làm câu tra cứu có số **chậm hơn** (trung vị 4,1 → 5,5 s).
- Đã tắt lại hai cờ, chat về như trước, đã xoá tài khoản và nhật ký thử.

## Triển khai

| | |
|---|---|
| Mã | worktree sạch `/mnt/sdc/build-e9f4e67f` (commit `e9f4e67f`); không build từ repo chính |
| Image | `qtkd-app:local` = `eeadea5ba31c`, `qtkd-frontend:local` = `aa21de1b2856` (trước: `qtkd-app:pre-e9f4e67f` = `d6eacec0c10a`, `qtkd-frontend:pre-e9f4e67f`) |
| Migration | không có mới (DB vẫn ở `021_kb_review`) |
| Ollama, embedding, reranker, Qdrant, Postgres | không đổi, không tạo lại |
| `.env` | trở về đúng bản trước khi đo (`env.bak`, `KB_ENABLED=true`); container `api` có `CALC_EXTENDED_UNITS=false`, `CALC_PHIEU_ENABLED=false` |
| Hoàn nguyên | `sh /mnt/sdc/rollback/20261215-main-e9f4e67f/rollback.sh` (`--dry-run` để kiểm điều kiện). Kèm `qtkd.pgdump`, `registry.sqlite3`, `env.bak`, `build.log` |

Kiểm sau triển khai (cờ tắt): bảy container khỏe; Ollama `100% GPU`, `num_ctx 8192`; embedding (1302 MiB) và reranker (1272 MiB) trên GPU,
LLM 4854 MiB; VRAM 7438 MiB lúc rảnh, đỉnh **7548 / 8192 MiB** trong cả ba lượt (tắt cờ, bật cờ, chạy tay). Qua nginx `:3000`:
tra cứu 1.061 đúng; "Chu kỳ kiểm định của van an toàn" trả nhánh `kb`; "chênh lệch 10,2 bar và 10 bar" → `basic_calc` 0,2 bar;
sai số áp kế 10,2/10,0 bar → 0,2 bar, 2 %.

`make route-eval` (`tests/unit/api/test_answer_router.py`, chạy trong image app): 100 test đạt. Qua API thật
`chat_run --check-routes` trên `route_cases.jsonl`: 57/74 đúng nhánh với **cả hai** bản (`9bea66c1` chạy ở container tạm, và `e9f4e67f`
cờ tắt, và lại sau khi tắt cờ): 0 câu đổi nhánh. Các câu "sai" là câu cần dữ liệu giả của test đơn vị, không đổi so với bản trước.
Một câu (dòng 2) khác chữ, là LLM diễn đạt khác.

## Cách đo

- Chạy trên API đang phục vụ (`:8080`) bằng một tài khoản viewer riêng `zz-qa-viewer`; mỗi câu một lượt, không lịch sử.
  Bật cờ bằng cách thêm hai dòng vào `.env` rồi tạo lại `api`; tắt bằng cách khôi phục `env.bak`.
- `evaluation.calc_api` cho `calc_ui` (110 câu) và `calc` (94 câu); `experiments/llm3-3060ti/run.py` cho 284 câu QA tra cứu.
  Chạy tuần tự, một lượt một lúc, máy không có tải khác từ stack này (máy còn dịch vụ khác, load CPU nền).
- Chấm `calc_ui`, `calc`: tự động theo bộ chấm của repo; nửa kín chỉ báo số theo nhóm.
- Chấm QA: tự động như `score.py` (số vàng, từ khoá); câu có chữ y hệt lần so ba model giữ nhãn chấm tay cũ; câu khác chữ và nhãn đổi hoặc không đạt thì đọc tay.
- **Sai tự tin** = câu trả lời đưa con số hoặc kết luận khác đáp án (không tính từ chối, hỏi lại, hướng dẫn tính). Nửa dev: đọc tay cả 57 + 66 câu.
  Nửa kín: **không đọc từng câu** (luật thiết kế); chỉ đếm tự động theo nhóm: câu có số mà `phieu.answer`/`basic_calc`/`unit_convert` trả số không khớp.
  Đếm tự động cho nửa dev ra đúng các câu tôi đọc tay (D31, D35; D11) nên số kín ở dưới là cận dưới của các lỗi do bộ tính, không gồm câu RAG-LLM sai số.

## `calc_ui` (110 câu), bật phiếu tính

| nhóm | dev | kín |
|---|---|---|
| coban | 6/7 | 5/6 |
| van_tutap | 1/6 | 1/5 |
| doidonvi | 5/5 | 5/5 |
| congthuc | 0/19 | 0/18 |
| vietso | 4/6 | 2/5 |
| thieuso | 0/5 | 1/5 |
| tuchoi | 4/4 | 3/4 |
| phuongphap | 5/5 | 5/5 |
| **tổng** | **25/57** | **22/53** |

Mốc cờ tắt: dev 15/57, kín 15/53. Worker đo trên API tạm: dev 24/57, kín 22/53. Lỗi dev: sai_so 23, khong_hoi_lai 5, huong_dan 3, thieu_nguon 1.
Chỉ tiêu dev ≥ 36/57 (mục 13 thiết kế) **chưa đạt**; ngoài ra mốc này chấm tự động, chưa chấm tay `--manual`, và `C05` (đúng số, mất đơn vị) vẫn tính đạt.

`congthuc` 0/37: công thức chưa có bản duyệt trên kho thật (0 công thức duyệt), nên phiếu hỏi lại hoặc trả hướng dẫn. Đây là điều đã dự kiến, không phải lỗi mới.
`thieuso` dev 0/5: các câu thiếu số bị phiếu hỏi bằng câu chung ("số chỉ, giá trị chuẩn") hoặc rơi về RAG trả "không tìm thấy", không hỏi đúng đại lượng còn thiếu.

## `calc` (94 câu), bật phiếu tính

| nhóm | dev | kín |
|---|---|---|
| symbol | 1/13 | 0/4 |
| prose | 3/13 | 0/6 |
| units | 1/3 | 0/1 |
| missing | 2/4 | 1/1 |
| selection | 0/1 | 0/2 |
| series | 0/2 | 0/2 |
| decimal | 0/1 | 0/1 |
| invalid | 0/1 | – |
| recheck | 0/1 | – |
| unsupported | 2/2 | 1/1 |
| basic | 6/7 | 2/2 |
| convert | 4/4 | 1/1 |
| trap | 8/10 | 5/5 |
| grouped | 2/4 | 2/2 |
| **tổng** | **29/66** | **12/28** |

Mốc cờ tắt: dev 29/66, kín 11/28. Worker: 29/66, 12/28. Chỉ tiêu owner chốt (dev ≥ 40/66, kín ≥ 13/28): **chưa đạt**.
So với mốc: `missing` +2, `invalid` −1 (D38 hỏi thiếu đơn vị thay vì từ chối), `basic` −1 (D46 "chênh lệch 4 bar và 390 kPa" nay phiếu tính đúng 0,1 bar nhưng bộ chấm coi là câu "không hỗ trợ").

## Sai tự tin

Nửa dev, đọc tay:

| id | bộ | nhánh | câu trả lời / đáp án |
|---|---|---|---|
| D31 | calc_ui | `phieu.answer` | "độ hồi trễ" chiều tăng 12,03 mA, giảm 12,05 mA → đưa "Chênh lệch = \|12,03 − 12,05\| = 0,02" (không đơn vị); đáp án −0,02 mA |
| D35 | calc_ui | `phieu.answer` | "độ đồng đều nhiệt độ" của tủ → đưa **trung bình 40,04 °C**; đáp án 0,5 °C (tính đại lượng khác) |
| V06 | calc_ui | `rag.llm` | giới hạn độ chênh áp van chất lỏng 2 bar → 0,3 bar; đáp án 0,6 bar. Nhánh tài liệu, không do phiếu; đã ghi "V06 sửa riêng" trong kế hoạch |
| D11 | calc | `phieu.answer` | "số đọc chiều tăng 100,6, chiều giảm 100,9, tính sai số hồi sai" → "số chỉ − chuẩn = −0,3 °C, sai số tương đối −0,297 %"; đáp án 0,3 °C (coi chiều giảm là giá trị chuẩn, dấu và đại lượng sai) |

Tổng dev: **4 câu** (3 do phiếu tính, 1 do RAG-LLM từ trước). Ở nửa dev không có câu nào do `basic_calc` hay `unit_convert` sai.
Chỉ tiêu "0 con số sai tự tin" **chưa đạt**.

Nửa kín (đếm tự động theo nhóm, không đọc câu): `calc_ui` kín 1 (nhóm congthuc), `calc` kín 1 (nhóm symbol). Cận dưới, chưa kể các câu RAG-LLM trả số sai.

Nhận xét chung của các câu sai: cả ba lỗi do phiếu đều là phép tính đúng làm trên **đại lượng sai** ("hồi trễ/hồi sai/đồng đều" bị khớp vào mẫu "số chỉ − chuẩn" hoặc "trung bình"),
nơi bộ kiểm 8 luật (`query/phieu/check.py`) không bắt được vì các số đều có thật trong câu hỏi.

## Độ trễ (giây, qua API thật, qua `elapsed_s`/`seconds`)

| tập | n | p50 | p95 |
|---|---|---|---|
| `calc_ui` bật phiếu, mọi câu | 110 | 2,40 | 11,31 |
| `calc_ui` bật phiếu, câu có số (loại `value`) | 82 | 2,37 | 10,91 |
| `calc` bật phiếu, mọi câu | 94 | 2,01 | 7,98 |
| `calc` bật phiếu, câu có số (loại `value`) | 69 | 1,95 | 4,18 |
| QA 284 câu, **tắt cờ** | 284 | 3,48 | 10,18 |
| QA 284 câu, **bật phiếu** | 284 | 3,88 | 10,60 |
| QA, câu tra cứu có số, tắt cờ | 63 | 4,09 | 13,12 |
| QA, câu tra cứu có số, bật phiếu | 63 | **5,52** | 14,86 |
| QA, câu tra cứu không số, tắt cờ / bật | 221 | 3,41 / 3,58 | 9,58 / 9,90 |

"Câu tra cứu có số" = câu QA còn chữ số sau khi bỏ mã QTKĐ/TCVN/điều/mục/bảng (63 câu). Bật phiếu thêm khoảng 1,4 s ở trung vị cho nhóm này
(phiếu gọi mô hình trích lược đồ trước khi cho đi tiếp, rồi "passthrough"). Nhóm không số hầu như không đổi.
Lượt bật phiếu có 12 câu khác chữ so với lượt tắt cờ (LLM diễn đạt khác, hai lượt cách nhau vài chục phút), không đổi nhãn.

## QA tra cứu 284 câu (`experiments/llm3-3060ti`, vai viewer, qua `/api/chat/stream`)

| | lần so ba model (IQ4_XS, cờ KB tắt) | (a) `e9f4e67f`, cờ phiếu tắt | (b) bật phiếu + đơn vị mở rộng |
|---|---|---|---|
| Đúng | 267 | 267 | 267 |
| Một phần | 3 | 3 | 3 |
| Sai | 2 | 2 | 2 |
| Từ chối nhầm | 6 | 6 | 6 |
| Từ chối đúng | 6 | 6 | 5 |
| Hỏi lại thay vì từ chối | 0 | 0 | 1 (g126) |
| Lỗi hệ thống | 0 | 0 | 0 |

**(a) so với lần trước:** 10 câu khác chữ, nhãn giữ nguyên: 5 câu qua bảng tri thức (`kb`: p9, g101, g103, b11, b22; lần trước KB tắt, nay trả cùng nội dung trích nguyên văn),
5 câu LLM diễn đạt khác (p87, p90, p93, p107, b232). p107 nay nói "độ tụt áp trong bình phân ly" thay vì "bàn tạo áp", số 5 % vẫn đúng; chấm đúng.

**(b) so với (a):** chỉ **1 câu đổi nhánh**: g126 "Tính giúp tôi sai số áp suất chỉnh đặt nếu Pm = 42 bar và Pcd = 40 bar" (đáp án vàng: hệ thống chỉ tra cứu).
Tắt cờ: lời hướng dẫn tính (từ chối). Bật phiếu: "Mình chưa chắc số nào là đại lượng nào. Bạn ghi rõ giúp: số chỉ, giá trị chuẩn." (hỏi lại sai đại lượng, không số sai).
Không câu tra cứu nào bị phiếu chặn nhầm (1/63 câu có số vào nhánh phiếu, và là câu tính). 12 câu còn lại khác chữ do LLM, không đổi nhãn.
Vậy phiếu tính **không làm hỏng câu tra cứu có số**, chỉ làm chúng chậm hơn.

Chấm tay: không có câu mới. Câu cả hai lượt giống hệt lần trước giữ nhãn cũ; chưa đọc lại câu cả ba lần đều tự động đạt (giới hạn đã nêu ở `llm3-3060ti/BAO_CAO.md`).

## Dọn dẹp

- Tài khoản `zz-qa-viewer` đã xoá; 1 067 dòng `chat_route_log` của nó đã xoá (từ 1 077 về đúng 10 như trước); `audit_log` không có dòng nào của nó (1 521, max id 1 524 như trước).
- Container `qtkd-ab-old` (API bản cũ để so nhánh) đã xoá. Tệp token tạm đã xoá. `registry.sqlite3` giống hệt bản sao lưu (md5).
- Không có tài liệu, công thức hay hội thoại thử trên máy chủ (hội thoại chỉ nằm trong trình duyệt, chưa mở).
- Dữ liệu thô của lượt đo để ở `/mnt/sdc/measure-20261215/` (`calc_ui_on.jsonl`, `calc_on.jsonl`, `qa_off.jsonl`, `qa_on.jsonl`, `routes_*.jsonl`, `vram_*.csv`, `env.flags-on`); chưa đưa vào repo.

## Việc tiếp theo

Phiếu tính còn tắt. Trước khi bật cho người dùng cần: (1) chặn phép "số chỉ − chuẩn"/"trung bình" cho các từ "hồi sai/hồi trễ/độ đồng đều" (D31, D35, D11),
(2) `thieuso` hỏi đúng đại lượng còn thiếu thay vì câu chung, (3) giảm độ trễ của câu tra cứu có số (+1,4 s), (4) duyệt công thức trên kho thật để `congthuc` có ý nghĩa, (5) chấm tay lại `calc_ui` theo `--manual`.
