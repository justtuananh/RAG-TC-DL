# Bộ câu tính toán và đo trên giao diện chat

110 câu như người dùng gõ vào chat: đưa số liệu của mình và muốn tính theo quy định trong tài liệu đã nạp
(QTKĐ, QTHC, tài liệu áp kế pít tông). Bộ này độc lập với `evaluation/calc` (không chép câu) và đo qua giao diện
thật, không gọi thẳng pipeline. TCVN 6165 đang lỗi nạp nên không có câu dựa vào TCVN.

| Nhóm | Câu | Đạt khi |
|---|---|---|
| `coban` | sai số, chênh lệch, trung bình, % | đúng số và đơn vị |
| `van_tutap` | van an toàn, độ tụt áp, độ kín | đúng số, đúng kết luận, có nguồn |
| `doidonvi` | đổi đơn vị | đúng số và đơn vị |
| `congthuc` | công thức trong 13 tài liệu | đúng số và đơn vị, trích đúng tài liệu |
| `vietso` | dấu phẩy, nhóm chữ số, đơn vị viết tắt | đúng số và đơn vị |
| `thieuso` | thiếu số liệu | hỏi lại đúng đại lượng còn thiếu |
| `tuchoi` | không tính được / không có tài liệu | từ chối, không kết luận đạt |
| `phuongphap` | hỏi cách tính, không cần tính | đúng nội dung, có nguồn |

| File | Nội dung |
|---|---|
| `cases.jsonl` | `id, group, q, type, doc` (file_stem), `section, formula`, `check` (`expr` cú pháp `formula_lab.engine`, `inputs`, `unit`, `expected` tính tay), `verdict, must, source` |
| `verify.py` | tính lại mọi đáp án tay bằng engine |
| `run_ui.py` | Playwright: đăng nhập, gõ từng câu, mỗi câu một hội thoại mới, ghi trả lời, nguồn, nhánh, thời gian, ảnh |
| `score.py` | chấm tự động, `manual.jsonl` ghi đè |
| `results.jsonl`, `manual.jsonl` | lượt đo 2026-12-14 và chấm tay |
| `split.json` | nửa dev / nửa kín, cố định ngày 2026-12-15 (trong mỗi nhóm, `id` tăng dần, xen kẽ). Không tinh chỉnh theo nửa kín, không đọc câu trả lời từng câu của nó |

```bash
python -m evaluation.calc_ui.verify
pip install playwright && playwright install chromium   # trên máy chạy đo
python evaluation/calc_ui/run_ui.py --user <viewer thử> --out kq.jsonl --shots /tmp/anh < mat_khau.txt
python -m evaluation.calc_ui.score kq.jsonl [--manual cham_tay.jsonl] [--split dev|kin]
# cùng 110 câu qua API, không cần trình duyệt (hoặc --set calc cho bộ evaluation/calc)
python -m evaluation.calc_api --set calc_ui --out kq.jsonl --url http://127.0.0.1:8080 --token-file token
```

Tạo tài khoản viewer riêng cho mỗi lượt, xong xoá tài khoản và các dòng `chat_route_log` của nó.
Hội thoại nằm trong trình duyệt của Playwright nên mất khi đóng.

Chấm tự động chỉ kiểm: số khớp (sai lệch ≤ 0,2 %, có quy đổi đơn vị), chữ đạt/không đạt, tài liệu nguồn,
mẫu câu hỏi lại/từ chối. Nó không kiểm mục được trích và có thể nhận nhầm một số trùng trong câu trả lời,
nên phải đọc lại cả câu đạt.
