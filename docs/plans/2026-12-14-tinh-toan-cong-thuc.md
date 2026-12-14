# Tính toán theo công thức: hiện trạng, đo mốc, cải tiến

Ngày 2026-12-14. Trọng tâm (owner): **chất lượng**, với kịch bản người dùng đưa số liệu của mình vào chat và muốn
tính theo công thức nằm trong tài liệu (QTKĐ, TCVN).

## 1. Luồng hiện tại

`api/services/chat_stream.py` (chế độ tự động), theo thứ tự:

1. `faq`, `kb_answer`, `standard_requirement` (đặc tính chuẩn mẫu, tính tất định).
2. `basic_calc.try_basic_calc`: sai số số chỉ, chênh lệch, trung bình, %, van an toàn 1.061, độ tụt áp 1.062.
   Nếu ra kết quả thì vẫn thử `chat_calc` trước: công thức đã duyệt được ưu tiên.
3. `limit_clarify` (hỏi lại thông số tra bảng), rồi `unit_convert` (đổi đơn vị thuần).
4. `chat_calc.try_calc` (công thức đã duyệt):
   - **Nhận diện câu cần tính**: động từ tính (`calc.intent_pattern`), hoặc "là bao nhiêu" kèm ≥ 2 số; câu
     "cách tính / công thức / thế nào" đi tài liệu. Nút Tính toán bỏ qua hai điều kiện này.
   - **Chọn công thức** (`_rank`): theo độ phủ nhãn biến và tên công thức; câu nêu mã QTKĐ thì chỉ xét công
     thức của tài liệu đó; lấy tối đa 3.
   - **Gán số liệu**: "ký hiệu = số" đọc tất định; phần còn lại do model trích (JSON), số trích phải có nguyên
     văn trong câu. Thiếu biến thì hỏi lại.
   - **Tính**: `formula_lab.engine` (Decimal, quy đổi đơn vị, miền giá trị).
   - **Trình bày**: khối "KẾT QUẢ TÍNH" đưa vào ngữ cảnh, model viết câu trả lời; số lạ thì thay bằng kết quả
     của bộ tính.
5. Câu yêu cầu tính mà không khớp (`guards.is_calculation_request`): trả hướng dẫn (quản trị thấy công thức chờ
   duyệt). Còn lại đi RAG; nếu model tự tính (`number_check.arithmetic`) thì câu trả lời bị thay bằng hướng dẫn.

Công thức vào kho: `ingestion` trích LaTeX, `formula_registry/analyze.py` gợi ý biểu thức, biến, đơn vị, người
rà soát duyệt.

**Phát hiện quan trọng nhất:** kho công thức đang chạy (bản sao đọc ngày 2026-12-14) có 195 công thức,
**0 đã duyệt** (194 chờ duyệt, 1 hết hiệu lực). Vì vậy trên hệ đang chạy, bước 4 hiện không tính được gì.

## 2. Bộ đánh giá

`evaluation/calc/` (xem README ở đó) và `evaluation/calc_eval.py`:

- 33 công thức của 22 tài liệu; mỗi công thức ghi tài liệu, mục, LaTeX nguyên văn, biểu thức chuẩn, biến, đơn vị.
- 88 câu (62 dev, 26 giữ kín `holdout`), đáp án tính tay, kiểm lại bằng bộ tính.
- Chấm riêng: trích công thức (LaTeX, biểu thức, đơn vị); chọn công thức, gán biến, số đúng, trình bày có nguồn.
- Model trích số: `qwen2.5:7b-instruct` trong container Ollama thử riêng (CPU, cổng 11499), không đụng prod.
  Truy hồi và câu chữ của model viết câu trả lời được thay bằng đồ giả, nên **chưa đo** chất lượng lời văn.
- Công thức chuẩn của bộ được coi là đã duyệt trong lúc đo chat (kho thật không có công thức duyệt).
- Phần giữ kín do cùng một người viết trước khi sửa mã và không dùng để chỉnh mẫu; muốn khách quan hơn cần
  người đo lường viết thêm câu.

## 3. Đo mốc và kết quả

Mốc là mã tại `c5a8ca9f`; sau là nhánh này. Cùng bộ câu, cùng model trích số.

**Trích công thức từ tài liệu** (32 công thức có LaTeX; bản nháp `formula_registry`):

| | Mốc | Sau |
|---|---|---|
| LaTeX đúng | 32/32 | 32/32 |
| Biểu thức tính đúng | 24/32 | 30/32 |
| Đơn vị đúng | 9/32 | 21/32 |

Hai biểu thức còn sai: `062x-Q` (công thức bị cắt trong tài liệu), `092-S` (tổng bình phương, bộ tính chưa có).

**Hỏi đáp tính toán** (đúng = đúng cả số, công thức, nguồn hoặc đúng kiểu từ chối / hỏi lại):

| | Mốc dev | Sau dev | Mốc giữ kín | Sau giữ kín |
|---|---|---|---|---|
| Đúng | 39/62 | **49/62** | 19/26 | **19/26** |
| Hỏi lại dù đủ số | 5 | 3 | 3 | 3 |
| Bỏ sót | 11 | 6 | 4 | 4 |
| Khớp nhầm | 7 | 3 | 0 | 0 |
| Sai | 0 | 1 | 0 | 0 |
| Chọn đúng công thức | 29/34 | 28/34 | 12/16 | 12/16 |
| Gán đúng biến | 24/34 | 25/34 | 10/16 | 10/16 |
| Số đúng | 24/34 | 25/34 | 10/16 | 10/16 |
| Trình bày có công thức và nguồn | 0/34 | 23/34 | 0/16 | 10/16 |

- Phần giữ kín **không tăng số câu đúng**; lợi ích đo được ở đó chỉ là trình bày có nguồn. Phần tăng ở dev đến từ
  việc phép cơ bản / quy đổi không còn bị công thức khớp theo tên che mất, và vài cách hỏi mới được nhận.
- Câu "sai" mới (D02): model không gán được số, câu rơi về phép cơ bản van an toàn: ra đúng 0,13 bar và kết luận
  theo giới hạn, nhưng không qua công thức đã duyệt nên bộ chấm tính là sai.
- Đã thử để model chỉ chọn mã số liệu (`Q1`, `Q2`…): `qwen2.5:7b` hay trả sai dạng (trả tên biến, bỏ số), dev có
  thêm câu đúng bị hỏng, nên đã bỏ; giữ mẫu nhắc cũ.
- Phần giữ kín đã được xem khi phân tích lỗi của lần thử đó; không có luật nào được viết riêng cho câu giữ kín.

**Câu cũ không xấu đi:** 293 câu của các bộ đo sẵn có (gồm 100 câu diễn đạt lại), truy hồi và model viết câu trả lời
thay bằng đồ giả: kho công thức rỗng (như hệ đang chạy) không câu nào đổi; coi công thức của bộ là đã duyệt thì 1 câu
đổi, chỉ thêm khối "Cách tính". Phép so này chỉ xét luồng và phần tất định, chưa xét lời văn.

**Unit test:** toàn bộ `tests/unit` chỉ còn 2 test lỗi (`test_legacy_formats_converted_by_spike_a[G01/G02]`), lỗi sẵn
trên mã mốc.

**Còn sai sau sửa** (20 câu):

| Loại | Câu | Nguyên nhân |
|---|---|---|
| Bỏ sót, không chọn được công thức | D11 D18 D26 D34 D36 D37 H04 H11 | `_rank` chỉ so chữ của nhãn biến / tên công thức; câu hỏi bằng ký hiệu (Emin, ΔPCL, δ) hoặc cách gọi khác |
| Bỏ sót, không nhận là câu tính | H01 H13 | câu hỏi giá trị chỉ có một số |
| Hỏi lại dù đủ số | D03 D10 D19 H07 H10 H14 | model trích thiếu, sai đơn vị, hoặc trả sai dạng |
| Khớp nhầm | D40 N07 N09 | đại lượng khác nhưng trùng chữ; câu hỏi quy định bị tính |
| Sai | D02 | nêu trên |

## 4. Nguyên nhân gốc

| # | Nguyên nhân | Hệ quả đo được (mốc) | Xử lý |
|---|---|---|---|
| 1 | Kho không có công thức đã duyệt | hệ đang chạy không tính được theo công thức tài liệu | owner quyết (mục 6) |
| 2 | qwen2.5 trích số không ổn định: tự đổi đơn vị ("4,13 bar" → 41300 Pa), trả thiếu biến | đủ số liệu mà hỏi lại, hoặc rơi về hướng dẫn | **chưa sửa được** (mục 5); thêm chặn: biến "sai số" không nhận số chỉ / giá trị chuẩn |
| 3 | Công thức chỉ khớp theo tên (không gán được số nào) vẫn che kết quả phép tính cơ bản | hỏi trung bình / sai số tương đối lại bị đòi biến của công thức khác | đã sửa |
| 4 | Câu trả lời không bảo đảm nêu công thức, mục, phép thay số | trình bày có nguồn 0 câu | đã sửa: khối "Cách tính" do bộ tính viết |
| 5 | `analyze.py`: số hiệu "(5)" thành thừa số; đơn vị viết sau công thức; chỉ số tiếng Việt (đ, PTĐ); dạng (1/n)Σ; dòng định nghĩa nhiều ký hiệu; đơn vị r/min, L/h, cm3 | 8 biểu thức không dùng được, 1 sai gấp 5 lần | đã sửa |
| 6 | Quy đổi: "3" trong "m3/h" bị tính là số liệu; thiếu cách nói "đổi ra", "tương ứng bao nhiêu" | đổi đơn vị rơi về RAG | đã sửa |
| 7 | "độ chênh", "tính sai số" (không nói tuyệt đối/tương đối) | phép cơ bản không nhận | đã sửa |

## 5. Đề xuất chưa làm (xếp theo lợi ích / chi phí)

1. **Duyệt công thức** (chi phí: thời gian người đo lường; lợi ích: lớn nhất). Sau bản sửa này bản nháp mới đủ
   biểu thức và đơn vị hơn; bản nháp cũ cần bấm phân tích lại.
2. **Chọn công thức theo ký hiệu** (8 câu bỏ sót): cho `_rank` khớp ký hiệu kết quả / biến (Emin, ΔPCL, δ) và
   từ đồng nghĩa; rủi ro khớp nhầm, cần đo trên bộ 100 câu.
3. **Model trích số** (6 câu hỏi lại): thử model lớn hơn (`qwen3.5:9b` trên GPU, chưa đo ở đây) trước khi viết thêm luật.
4. Câu hỏi giá trị chỉ có **một** số ("van chịu tối đa 250 bar thì áp suất thử là bao nhiêu?") không được coi là
   câu tính. Nới cần đo trên bộ câu tra cứu để không khớp nhầm.
5. Van an toàn: khi có công thức ΔP đã duyệt, kết luận đạt/không đạt do model viết, mất phần kết luận tất định
   của `basic_calc`. Nên gộp: số từ công thức duyệt, kết luận từ giới hạn trích nguồn.
6. Bộ tính thiếu tổng bình phương / tổng theo phần tử (độ lệch chuẩn, hồi quy, u gộp): thêm `std(x)`,
   `sumsq(x)` và cho `analyze` nhận.
7. Trích công thức ở `ingestion`: QTKĐ 1.062:2016 công thức (1) mất mẫu số (`Q=(V_FD×60)/`); cần rà công thức
   bị cắt giữa OMML và chữ thường.
8. Chọn công thức giữa các tài liệu có đại lượng trùng tên (trung bình t̄, Δ) chỉ dựa vào mã QTKĐ hoặc nhãn:
   khi điểm sát nhau nên hỏi lại tài liệu nào thay vì tính cả ba.
9. Đo thêm lời văn của model trên câu đã tính (cần dịch vụ truy hồi và GPU).

## 6. Cần owner quyết

- Ai duyệt công thức, và thứ tự tài liệu ưu tiên? Có cho phép tính bằng công thức **chưa duyệt** (gắn nhãn rõ)
  không? Hiện là không, bản này giữ nguyên.
- Chênh lệch giữa hai số khác đơn vị (4 bar và 390 kPa): hiện cố ý không đoán; có muốn tự quy đổi không?
- Biến có đơn vị mà câu hỏi không ghi đơn vị: hiện hỏi lại (trừ 1, %, và nay thêm pH). Giữ vậy?

## 7. Sửa đọc số viết theo nhóm chữ số (sau PR #17)

- `formula_registry/analyze.py`: "3,484 4", "0,002 52", "1 000", "12\ 500,5" là một số; hai số còn đứng cạnh nhau thì
  không tạo biểu thức (trước đây hiểu thành phép nhân).
- `query/numbers.py`: "100 200 300" (từ ba nhóm, không nhóm nào "000") và "lần 1 100 bar" không còn bị gộp.
  Hai nhóm ("200 250") vẫn đọc là một số, như "101 325 Pa".

Thêm 6 câu nhóm `grouped` (D53-D56, H36, H37) và công thức `190-ra`; đo cùng bộ câu trên `0fb89133` và bản sửa:

| | main | bản sửa |
|---|---|---|
| Hỏi đáp đúng, dev | 51/66 | 52/66 |
| Hỏi đáp đúng, giữ kín | 19/28 | 19/28 |
| Trích biểu thức | 30/33 | 31/33 |

Còn sai trong nhóm mới: D56, H37 (phép trung bình cơ bản chưa nhận dãy cách nhau bằng khoảng trắng), H36 (ra đúng
50 bar nhưng qua phép cơ bản nên bộ chấm tính là sai).
