# Phiếu tính bước 6 và 7: kiểm máy và công thức tài liệu trong danh mục

Ngày 2026-12-16. API tạm (cờ `CALC_PHIEU_ENABLED` và `CALC_UNREVIEWED_FORMULAS` bật, qwen3.5:9b-iq4xs-text thật), kho công thức là **bản sao** kho máy chủ (195 bản ghi, 0 đã duyệt) đã chạy kiểm máy. Máy chủ không bị đụng.

## Kiểm máy (bước 6)

2/195 đạt: QTKĐ 1.061 F001 (`pm − pcd`, Pa) và QTKĐ 1.071 F027 (`P0·gd/g0`, bar). 26/26 công thức nghi sai bị M6 chặn. Trượt chủ yếu do thiếu đơn vị biến hoặc đơn vị kết quả
(M3: 131 lần đơn vị kết quả trống hoặc ngoài bảng), nhãn không đối chiếu được với tài liệu, và M2 khi phân tích không ra biểu thức. Không nới luật để tăng số; độ phủ là việc của bước 8.

## Công thức vào danh mục phiếu (bước 7)

`approved_formula` tắt khi bật phiếu; công thức (đã duyệt, và đã kiểm máy sau cờ) thành phép `ct:<id>`, chọn theo câu bằng bộ lọc của `chat_calc`, một lượt gọi model.

| | sau #33 (phiếu, không công thức) | bước 7 |
|---|---|---|
| `calc_ui` dev / kín | 29/57 / 23/53 | 29/57 / 23/53 |
| `calc` dev / kín | 29/66 / 12/28 | **30/66 / 13/28** (D55; H10 ra đúng nhưng bộ chấm đã tính) |
| QA 284 câu (chấm tự động) | D 263, P 9, R 4, T 5, S 3 | giống hệt; p74 P→D, p81 D→P chỉ do LLM diễn đạt khác (p81 bỏ một ý) |

Sai tự tin: nửa dev đọc tay **0** (9 câu `calc` + 1 `calc_ui` bộ chấm trượt đều đúng số: D09, D10, D12–D14, D17, D21, D25, D46, N07). Nửa kín, đọc từng câu bộ chấm không nhận và có nhánh tính: **0** sai
(`calc_ui` D02; `calc` H14, H15: đúng số, bộ chấm lệch đơn vị/định dạng). Cơ chế chặn đại lượng của #33 còn nguyên: công thức chỉ nhận đại lượng nằm trong tên/nhãn của nó (`quantity.mismatch`).

Đổi nhánh so với sau #33: `calc` D28 ask → calculation_guide, N10 rag → phieu.refuse (câu tra cứu, gold "không có"), H10, D55 ask → answer (công thức 1.061, nhãn ⚠); `calc_ui` T05 ask → rag, D22 rag → ask
("1.071" không có tiền tố QTKĐ bị đọc là số cần giải thích), M05 refuse → calculation_guide. Không câu nào sai số.

Chỉ tiêu `calc` dev ≥ 40/66 **chưa đạt** (30): trần là độ phủ công thức (spec mục 10, bước 8): kho chỉ có 2 công thức qua kiểm máy và 0 đã duyệt.
