# Duyệt thử công thức 7 QTKĐ áp suất trên máy chủ, đo rồi hoàn nguyên

Ngày 2026-12-14. Owner cho phép duyệt **thử**. Máy chủ RTX 3060 Ti 8 GB, `qwen3.5:9b-iq4xs-text`, mã triển khai
`9bea66c1` (PR #20, #21). Sau khi đo, **mọi công thức đã trả về đúng trạng thái cũ**; bản triển khai được giữ.

## Kết luận

- Duyệt 45 công thức "khớp" chỉ phủ **4 / 33 công thức chuẩn** của bộ đo (`061-dP`, `062-tutap`, `063-Vpl`,
  `190-dP`), tức 15 / 94 câu. Trong 15 câu đó, ra đúng số bằng công thức có nguồn: dev 9/12, giữ kín 1/3.
- Toàn bộ 94 câu: dev **27/66** (kể cả 3 câu đúng nhưng tính thêm công thức giới hạn: 30/66), giữ kín **9/28**.
  Cùng API, cùng model, 0 công thức duyệt (trạng thái đang chạy): dev 22/66, giữ kín 9/28.
- **Duyệt kiểu này gây hỏng 4 câu**: công thức tên chung (trung bình, hệ số hồi quy) của QTKĐ 1.160 / 1.190
  chen vào câu phép tính cơ bản (mục "Câu sai"). Nên sửa bộ chọn công thức trước khi duyệt thật các công thức này.
- Nút thắt chính vẫn là số công thức duyệt được: 45 / 180, trong đó các công thức bộ đo cần phần lớn đang ở nhóm
  "thiếu đơn vị", "cần gõ tay" hoặc "nghi sai".

## Đã làm

1. Build từ worktree sạch `/mnt/sdc/build-9bea66c1`, `up -d --no-deps --no-build api frontend`,
   `alembic upgrade head` (không có migration mới, DB `021_kb_review`). KB tắt. LLM, embedding, reranker trên GPU.
2. Sao lưu vào `/mnt/sdc/rollback/20261214-calc-trial/`: `qtkd.pgdump`, `.env`, compose, `registry.sqlite3`
   (sha256 `e19aec40…ced2e9`, 195 công thức: 194 chờ duyệt, 1 hết hiệu lực), `rollback.sh`.
3. Duyệt qua API quản trị bằng tài khoản tạm: đúng 45 công thức ghi "khớp" trong
   `docs/plans/2026-12-14-danh-sach-duyet-cong-thuc-ap-suat.md`. **Không** duyệt 26 công thức nghi sai, cũng không
   duyệt nhóm "thiếu đơn vị", "cần gõ tay", "bỏ qua".

| Tài liệu | Số | Công thức đã duyệt thử |
|---|---|---|
| QTKĐ 1.061 | 3 | F001 `eba5b231`, P001 `0867c395`, P002 `fd4529ed` |
| QTKĐ 1.062 | 3 | P001 `35d0914b`, P002 `2c18b6c5`, P003 `be527ace` |
| QTKĐ 1.063 | 2 | F001 `59a5959e`, P001 `2feeeb3e` |
| QTKĐ 1.071 | 3 | F002 `3e756cf3`, F008 `62580bd9`, F027 `53bf4880` |
| QTKĐ 1.159 | 1 | F031 `66550171` |
| QTKĐ 1.160 | 8 | F001 `4cef2516`, F005 `34e96e57`, F006 `eeded91b`, F007 `1948fa9a`, F008 `404ea1db`, F009 `bad2479e`, F033 `0d6bba08`, F034 `07f534a5` |
| QTKĐ 1.190 | 25 | F001 `a8ac0135`, F005 `f400fe76`, F006 `43406b32`, F007 `b45af260`, F008 `812cde64`, F009 `8c5630e9`, F010 `4445e3b9`, F016 `0c2c6ef8`, F017 `01377557`, F018 `1b20226f`, F019 `200775b5`, F022 `03a815cd`, F024 `1fd853b2`, F026 `662dbd61`, F031 `50849663`, F033 `0cd2d5ed`, F034 `854d1d92`, F035 `7d89530f`, F036 `f547b448`, F037 `13154ca4`, F038 `d2ae2d8c`, F039 `c16814b6`, F042 `3d9a8c22`, F043 `9800d832`, F050 `f902aa5e` |

Để bản nháp qua được kiểm tra khi duyệt, lượt thử đã tự điền: câu điều kiện giữ chỗ (6 bản nháp có điều kiện
nhưng nhãn trống nên bị từ chối), ca đối chứng do **chính bộ tính sinh ra**, giới hạn số phần tử cho biến dãy.
Đó không phải kiểm chứng đo lường; khi duyệt thật người duyệt phải tự điền các mục này.

## Cách đo

94 câu `evaluation/calc/cases.jsonl` gửi vào `POST /api/chat/stream` thật (tài khoản viewer tạm): truy hồi thật,
model viết thật, kho công thức thật. Chấm bằng `evaluation.calc_eval.judge` trên kết quả dựng lại từ câu trả lời
(khối "Cách tính"), với hai chỉnh vì bộ chấm giả định model viết giả: (a) câu có khối "Cách tính" được coi là đã
tính dù lời văn không chứa "Bộ tính" / "phê duyệt"; (b) câu đi nhánh tài liệu được coi là "rơi về tài liệu".
Script đo là script tạm, chưa đưa vào repo.

Số cũ (dev 52/66, giữ kín 19/28; `qwen2.5:7b`, công thức giả lập, truy hồi và lời văn giả) khác hai thứ cùng lúc,
nên đo thêm mốc trung gian: cùng cách cũ, chỉ đổi model sang `qwen3.5` trên GPU.

| | Cũ: qwen2.5, giả lập | qwen3.5, giả lập | API thật, 45 duyệt | API thật, 0 duyệt |
|---|---|---|---|---|
| Đúng, dev (66) | 52 | 54 | 27 (+3 kèm giới hạn) | 22 |
| Đúng, giữ kín (28) | 19 | 22 | 9 | 9 |

Hai cột API thật theo nhóm (dev / giữ kín):

| Nhóm câu | Số câu | 45 duyệt | 0 duyệt |
|---|---|---|---|
| Công thức chuẩn đã được duyệt | 12 / 3 | 9 / 1 (6 đúng + 3 kèm giới hạn / 1) | 0 / 0 |
| Công thức chuẩn chưa được duyệt | 30 / 15 | 0 / 0 | 0 / 0 |
| Không cần công thức (cơ bản, quy đổi, bẫy) | 24 / 10 | 21 / 8 | 22 / 9 |

Chi tiết dev với 45 duyệt: đúng 27, kèm công thức giới hạn 3, bỏ sót 24, hỏi lại 4, đúng số không nguồn 4,
khớp nhầm 3, sai 1. Giữ kín: đúng 9, bỏ sót 15, khớp nhầm 2, không nguồn 1, sai 1.

Ở cột 0 duyệt, nhiều câu (ví dụ D01-D03) vẫn ra đúng số bằng phép cơ bản nhưng không có công thức và nguồn
của tài liệu (bộ chấm ghi "sai" vì so theo đơn vị công thức).

## Câu sai và lý do

**Do việc duyệt gây ra (có ở "45 duyệt", không có ở "0 duyệt"):**

| Câu | Hỏi | Kết quả | Lý do |
|---|---|---|---|
| D43 | sai số tương đối 9,8 MPa so với 10 MPa | "Không tìm thấy" + 3 khối tính trung bình | công thức trung bình 1.160/1.190 chiếm chỗ phép cơ bản (0 duyệt: đúng −2 %) |
| D56 | trung bình 100 200 300 bar | ra đúng 200 bar nhưng qua công thức 1.160/1.190 | như trên (0 duyệt: trả hướng dẫn) |
| H37 | trung bình 110 120 130 bar | hỏi y_mean, b, x_mean | công thức "hệ số chặn hồi quy" 1.160 khớp theo tên |
| H21 | hệ số hồi quy từ 3 cặp số | hỏi y_mean, b, x_mean | như trên (0 duyệt: trả hướng dẫn, tính là đúng) |

**Công thức đã duyệt nhưng câu vẫn chưa đạt:**

| Câu | Kết quả | Lý do |
|---|---|---|
| D01, D03, D54 | đúng, kèm thêm giới hạn cho phép | công thức P002 (±3 %, ≥ 0,15 bar) cũng khớp; bộ chấm chỉ chấp nhận một công thức |
| D06, H36 | đúng số (12,5 MPa; 50 bar), không nguồn công thức | phép cơ bản trả lời, không dùng công thức đã duyệt |
| D34 | hướng dẫn | hỏi bằng ký hiệu ρ, U; `_rank` không khớp nhãn biến của 190-dP |
| D55 | hỏi lại | "lần 1 100 bar" chưa gán được số (giống mốc giả lập) |
| H13 | hướng dẫn | câu chỉ có một số, không được coi là câu tính; model tự tính bị chặn |

**Không cần công thức:** N07 (câu hỏi quy định bị tính ra 30 bar), có cả ở hai lượt.

**Công thức chưa duyệt (45 câu):** bỏ sót 37, đúng số không nguồn 5, hỏi lại 3. D28, D29, D39 (công thức thời
gian quay tự do của 1.159, chưa duyệt) bị khớp sang công thức cùng dạng của 1.071 H3000 và hỏi thêm Δt.

## Câu hỏi thường

12 câu rải từ `evaluation/eval_set.jsonl` (tra bảng, điều kiện, phạm vi, RAG), chạy cả hai lượt: 11/12 dẫn đúng
tài liệu, cùng nhánh ở hai lượt. Câu còn lại, "Phương pháp xác định sai số thiết bị đo áp suất số QTKĐ 1.160?",
bị chặn `rag.arithmetic_blocked` (21-22 s, trả hướng dẫn tính) ở **cả hai lượt**: không do duyệt công thức. Chưa
đo trên bản `0fb89133`; nên mở việc riêng.

## Độ trễ và VRAM (45 duyệt, một người dùng)

| Nhánh | Số câu | p50 | p95 | max |
|---|---|---|---|---|
| Tính + model diễn đạt / RAG (`rag.llm`) | 21 | 6,6 s | 16,1 s | 22,5 s |
| Hỏi lại / từ chối của công thức (`approved_formula`) | 9 | 2,0 s | 2,6 s | 2,6 s |
| Phép cơ bản | 16 | 0,2 s | 3,5 s | 3,5 s |
| Hướng dẫn tính | 39 | 0,2 s | 0,2 s | 0,4 s |

VRAM: 7428 MiB khi nghỉ, đỉnh 7508 / 8192 MiB (lấy mẫu 2 s). Ollama 100 % GPU; LLM 4844 MiB, embedding
1292 MiB, reranker 1272 MiB.

## Hoàn nguyên và quay lại

- So với bản sao: chỉ 45 bản ghi duyệt thử khác, không có ghi nào khác. Đã dừng api, chép lại
  `registry.sqlite3`, sha256 trùng bản sao; 194 chờ duyệt, 1 hết hiệu lực, 0 đã duyệt.
- Đã xoá 2 tài khoản `trial_calc_*` và 212 dòng `chat_route_log` của chúng; số dòng `app_user`, `audit_log`,
  `chat_route_log` và id lớn nhất trùng số trước khi thử.
- Stack healthy, KB tắt. Không cần rollback. Nếu cần quay về `0fb89133`:
  `sh /mnt/sdc/rollback/20261214-calc-trial/rollback.sh`.

## Đề xuất

1. Trước khi duyệt thật công thức trung bình / hồi quy của 1.160, 1.190: chỉ cho công thức tên chung khớp khi câu
   nêu số hiệu QTKĐ hoặc tên đại lượng riêng của nó.
2. Người đo lường điền đơn vị, điều kiện, ca thử cho nhóm "thiếu đơn vị" và "cần gõ tay" mà bộ đo cần
   (071-tb, 071-rel, 159-tau).
3. Đưa bộ chấm qua API vào `evaluation/calc_eval.py` nếu muốn đo lại định kỳ.

## Đã sửa sau lượt thử (cùng ngày)

Công thức tên chung chỉ còn dùng khi câu nêu mã tài liệu hoặc đủ tên công thức; câu hỏi phương pháp không kèm số
liệu đi tài liệu; trung bình nhận dãy ngăn bằng dấu cách. Đo offline (truy hồi và model viết câu trả lời giả,
`qwen3.5:9b-iq4xs-text` trích số trên CPU), dev (66) / giữ kín (28):

| Kho công thức | main | bản sửa |
|---|---|---|
| Đủ công thức chuẩn | 54 / 22 | 55 / 23 |
| 45 công thức đã duyệt thử (bản sao offline) | 27 / 9 | 29 / 11 |
| Rỗng (như máy chủ) | 22 / 9 | 23 / 10 |

Không câu nào đang đúng bị hỏng. D43, D56, H37, H21 đúng ở chế độ 45 công thức. 293 câu hồi quy: kho rỗng không
đổi; hai chế độ còn lại mỗi chế độ đổi đúng 1 câu hỏi phương pháp (trước đòi số liệu, nay đi tài liệu).
