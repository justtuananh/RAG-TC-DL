# Chặn câu sai tự tin của phiếu tính + sửa V06

Ngày 2026-12-15. Đo trên API tạm (cờ `CALC_PHIEU_ENABLED` bật, qwen3.5:9b-iq4xs-text thật, Postgres và kho công thức là bản sao; không đụng máy chủ đang chạy).

## Cơ chế

- `query/phieu/quantity.py`: đọc tên đại lượng người hỏi muốn tính ("tính X", "X là bao nhiêu") rồi đối chiếu với đại lượng phép đã chọn trả ra (`Op.answers`).
  Tên "độ ..." hoặc tên có công thức riêng (hồi sai, hồi trễ, đồng đều, lệch chuẩn, lặp lại...) mà phép không khai thì `check` từ chối `dai_luong_khac`, nêu tên đại lượng,
  không thay bằng hiệu/trung bình. Nó chạy với MỌI phép, nên đại lượng mới cũng bị chặn mà không cần vá riêng.
- V06: nguồn 1.061 mục 6.3.2 có hai mệnh đề "Pcd < 3 bar" (chung: 0,3 bar; chất lỏng không chịu nén: 0,6 bar). Mô hình lấy mệnh đề chung. Gốc là prompt không bảo chọn
  trường hợp khớp ĐỦ điều kiện câu hỏi; thêm quy tắc 8 vào `llm/prompt.py` (tổng quát, không nhắc 1.061).

## Kết quả (trước → sau)

| | trước | sau |
|---|---|---|
| Sai tự tin, nửa dev (đọc tay) | 4 (D31, D35, D11, V06) | **0** |
| Sai tự tin, nửa kín (đếm tự động, cận dưới) | 1 `calc_ui` + 1 `calc` | 1 + 2 (đếm tự động chỉ là câu bộ chấm không nhận; chưa đọc từng câu theo luật nửa kín) |
| `calc_ui` dev / kín | 25/57 / 22/53 (đo lại mốc trước PR: 29 / 23) | **29/57 / 23/53** |
| `calc` dev / kín | 29/66 / 12/28 | **29/66 / 12/28** |
| QA 284 câu | 267 đúng, 2 sai, 6 từ chối nhầm | không câu nào tụt; p67 từ chối nhầm → đúng; p74, b198 đổi nhãn tự động D→P chỉ do LLM diễn đạt khác (đọc tay: p74 vẫn đúng 5 min; b198 cả hai bản cùng thiếu ý vàng) |

D31, D11 nay ra hướng dẫn tính (không có công thức đã duyệt), D35 từ chối. Còn 9 câu `calc` dev bộ chấm tự động đánh trượt nhưng đọc tay số đúng (D10, D12–D14, D17, D21, D25, D46, N07); không câu nào sai số.
Chỉ tiêu `calc` dev ≥ 40/66 vẫn chưa đạt (29).
