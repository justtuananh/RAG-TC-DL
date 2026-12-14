# Bảng tri thức đã duyệt trước RAG (bản thử, QTKĐ 1.061)

> **Bước 3 (2026-12-14)** thay các phần sau của bản thử: khớp quy trình / thông số theo 5 quy tắc trong `query/kb_answer.py` (bỏ `kb.extra_aliases`, ngưỡng điểm; bge-m3 chỉ ghi nhật ký), có phiên bản + lịch sử dòng, trang duyệt, nhãn và «Báo sai». Số đo: `docs/experiments/2026-12-14-kb-gate.md`.

Nguồn: «Giải pháp tùy biến AI-ME: trả lời theo bảng tri thức đã duyệt» (10/12/2026) và Sheet mẫu QTKĐ 1.061.

## Mục tiêu
Câu hỏi thường gặp trả lời bằng câu mẫu đã duyệt, không qua mô hình sinh: đúng 100 % sheet «Câu hỏi kiểm thử»,
cùng câu hỏi luôn cùng câu trả lời, không giảm kết quả bộ 116 câu. Câu không chắc chắn đi RAG như cũ.

## Cách làm đã chọn (C) và các cách khác
- A. Thử ngoài app: nhanh nhưng phải viết lại. B. Làm đủ như tài liệu (PostgreSQL, trang duyệt, nhãn giao diện): vài tuần.
- **C (chọn)**: `query/kb_answer.py` trong luồng chat thật, kho là PostgreSQL (bảng `kb_source`, `kb_fact`, `kb_lookup`,
  `kb_alias`, `kb_test`, migration 019, `query/kb_store.py`). Sheet → JSON (`scripts/kb_from_xlsx.py`) → PostgreSQL
  (`scripts/kb_import.py`, thay toàn bộ dòng của quy trình). Chưa có trang duyệt hay nhãn màu trên giao diện;
  trạng thái duyệt lấy từ cột Sheet hoặc `kb_store.set_status`. `kb.source: files` đọc thẳng JSON (test, máy không có CSDL).
- Chat đọc lại kho sau `kb.reload_seconds` (60 s): dòng vừa duyệt có hiệu lực không cần khởi động lại. Kho lỗi: bảng
  rỗng, mọi câu đi RAG.

## Thiết kế
- Vị trí: ngay sau bộ câu hỏi - đáp án, trước mọi nhánh tính toán / mục cấu trúc / RAG; nhận câu người dùng gõ.
- Quy trình: cách gọi trong Sheet + `kb.extra_aliases` ("van" trơn; "áp suất chỉnh đặt" chỉ có trong 1.061 nên chỉ dùng
  để nhận quy trình). Có số hiệu quy trình khác, hoặc không nhận ra quy trình: không dùng bảng.
- Thông số: cách hỏi nguyên văn (cụm dài trước, không chồng nhau) → điều kiện đặc trưng (DN ⇒ bảng tra) → bge-m3 trên câu
  đã bỏ tên quy trình và điều kiện, giữ dấu (điểm ≥ 0,78, cách ứng viên thứ hai ≥ 0,03).
  Nhiều thông số khác nhau: RAG, trừ khi đều là thành phần của một dòng tổng hợp. Dòng chưa dùng được vẫn giữ cách hỏi
  của nó: câu khớp dòng đó đi RAG, không lấy dòng bên cạnh trả lời thay.
- Điều kiện: DN (cả "từ a đến b"), Pcđ (bar/MPa/kPa, lớn hơn / nhỏ hơn), đường kính trong, chất lỏng không chịu nén,
  van không điều chỉnh được độ chênh áp. Bảng tra thiếu điều kiện: hỏi lại; ngoài bảng: báo ngoài phạm vi.
  Thông số cần tính trên Pcđ của câu hỏi (1061-11, 1061-18): để biểu mẫu công thức.
- Trình bày: nhãn («Tra bảng đã duyệt» / «Tra bảng (bản nháp, chưa duyệt)»), «Hiểu câu hỏi: quy trình · thông số ·
  điều kiện», câu mẫu, «Nguồn [n]: mục, ô bảng: «nguyên văn»».
- Kiểm tra lúc nạp: nguyên văn phải có trong Markdown; mọi số của câu mẫu phải có trong nguyên văn (dòng tổng hợp:
  nguyên văn cả quy trình; dòng trong nhóm: nguyên văn cả nhóm); bảng tra không hở, không chồng. Dòng không qua: không dùng.
  Markdown đổi so với giá trị băm lúc nạp: mọi dòng về chờ duyệt.
- Chỉ dòng «Đã duyệt» được dùng; `KB_ALLOW_DRAFT=true` (chỉ môi trường thử) cho dùng cả dòng nháp.

## Ngoài phạm vi bản thử
Phiên bản + nhật ký thay đổi từng dòng, trang duyệt, nhãn màu / nút «Báo sai» / nút chọn nhanh ở giao diện,
lấy quy trình từ lượt hỏi trước, `seed`/`top_k` cho luồng RAG.
