# Phân tích lần chạy 2026-11-30_1301

Hệ thống: http://100.96.132.63:3000 (container api build 30/11 02:08). Công cụ: `06_ui_playwright/chay_tu_dong.py`, chạy KB1 → KB5 (111 mẫu).
`tong_hop.md` là kết quả chấm máy thô. File này là kết quả **sau khi đối chiếu tay**: tách lỗi hệ thống thật khỏi lỗi của bộ chạy và lỗi đáp án.

## 1. Kết quả chấm máy (thô)

| KB | Đạt | Không đạt |
|---|---|---|
| KB1 Nhận diện (30) | 16 | 14 |
| KB2 Rà soát (20) | 14 | 6 |
| KB3 Phê duyệt (20) | 4 | 16 |
| KB4 Tính toán qua chat (20) | 10 | 10 |
| KB5 Bổ sung (21) | 17 | 4 |

## 2. Điều chỉnh sau đối chiếu

| Mẫu | Chấm máy | Sau đối chiếu | Lý do |
|---|---|---|---|
| KB3 UP01–05, 08, 10–16 | ❌ người duyệt rỗng | ✅ | Bộ chạy đọc khi khung "Chi tiết nguồn và lịch sử" đang thu gọn. API ghi `review.reviewer = admin`, có thời điểm. |
| KB3 UP18 | ❌ lịch sử | ✅ (qua API) | Lịch sử T09/F001: tạo → sửa → duyệt → sửa → duyệt. Bộ chạy không đọc được lịch sử trên giao diện. |
| KB3 UP06, UP07 | ❌ thiếu thông báo | ✅ hành vi, ⚠️ thông báo | Nút Duyệt / Từ chối bị mờ nên đã chặn đúng. Không có câu giải thích ("cần xác nhận", "cần nêu lý do"). |
| KB1 K11, R19 | ❌ LaTeX | ✅ | Chỉ khác ngoặc nhóm `{…}` sau `\sum` và `\left( \right)`; hiển thị như nhau. |
| KB1 TL05, 06, 07, 09, 10 (phần dấu nhân) | ❌ `·` ≠ `\,` | ✅ — **lỗi đáp án** | File gốc chứa `·` (ví dụ `p = ρ·g·h`, `LOD = 3.3·σS`). Hệ thống chép đúng; `README_nguon.md` ghi `\,` là sai. |
| KB5 UB02 | ❌ thông báo rỗng | ✅ hành vi | Không tạo tài liệu `_2`, vẫn 3 bản nháp. Bộ chạy không đọc được thông báo. |
| KB5 UB20 | ❌ còn trên giao diện | ✅ | Danh sách chưa tải lại. Tải lại thì T09 không còn. |

## 3. Lỗi hệ thống thật (xếp theo mức độ)

### Nghiêm trọng

1. **Dấu `%` không escape làm mất nội dung công thức** (ND-03, GD-02).
   - LaTeX lưu là `%GRR = \frac{GRR}{TV} × 100 %`, `CV = … × 100 %`, `R = … × 100 %`.
   - Trong KaTeX, `%` mở đầu chú thích, nên phần sau nó bị bỏ đi.
   - Đã kiểm trên giao diện: **T03/F003 hiển thị trống hoàn toàn**; T02/F001 và T08/F002 mất ký hiệu %.
   - Ảnh hưởng mọi tài liệu có `%` trong công thức OMML.
2. **Chat không dùng công thức đã duyệt cho phần lớn câu hỏi** (TT-01, TT-02, GD-09).
   - UC02, UC03, UC04, UC13, UC16, UC20 nhận câu hướng dẫn chung "mở Tài liệu → Công thức và phê duyệt…", dù công thức đã duyệt.
   - Chỉ công thức của T09 được khớp.
   - UC01, UC08, UC15: LLM tự tính hoặc chép phần "Ví dụ tính" của tài liệu, không qua bộ tính đã duyệt. UC01 còn trích nguồn QTKĐ 1.159 thay vì T09.
3. **Chat đọc sai số liệu có đơn vị khác hoặc số âm** (TT-02, TT-03).
   - UC12 "chiều cao 500 mm" và UC17 "chiều cao -0.5 m" đều trả lời "còn thiếu chiều cao cột chất lỏng (h)".
   - Không ra số sai, nên an toàn. Nhưng không đổi được mm → m, và không báo "ngoài miền".
4. **Gợi ý biểu thức sai** (RS-02).
   - T04: `x_tb + a_2r_tb`, `x_tb - a_2r_tb`, `d_4r_tb`. Tích `A_2 R_tb` bị gộp thành một biến.
   - KB2 không có mẫu T04 nên chấm máy không bắt được; phát hiện khi đối chiếu sổ công thức.

### Lớn

5. **Mục chứa công thức sai với tài liệu không dùng style heading** (ND-04).
   - Toàn bộ 26 công thức của T01–T10 ghi mục "(root)" thay vì "2. Công thức".
   - Các file D/K/R dùng Heading 1 thì đúng.
6. **Hệ phương trình nhiều dòng bị dính dòng** (ND-03).
   - R17: `\left\{ y=a+b·xa=y_{tb}−b·x_{tb} \right.`, mất `\begin{matrix}…\\…`.
7. **Lỗi tệp hỏng hiện tiếng Anh thô và lộ đường dẫn máy chủ** (ND-07).
   - "File is not a zip file".
   - "Failed to open file '/app/TC_DL/DOI_DUOI.pdf' as type pdf."
   - Hàng đợi vẫn chạy bình thường (UB05 đạt).

### Đã biết, MM

8. Công thức không có "=" không có bản nháp (ND-08): K14, T01/F002, T10/F003.
9. RS-03: gợi ý đúng 9/15 trên giao diện (60%). Trên T01–T10 chỉ 5/24 có gợi ý, 3 trong số đó sai (mục 4).

## 4. Kết luận theo tiêu chí BB (sau đối chiếu)

| Chức năng | Kết luận | BB không đạt |
|---|---|---|
| 1. Nhận diện | **CHƯA ĐẠT** | ND-03 (%, eqArr), ND-04 (mục "(root)"), ND-07 (thông báo lỗi) |
| 2. Rà soát | **CHƯA ĐẠT** | RS-02 (gợi ý sai ở T04) |
| 3. Phê duyệt | **ĐẠT** (BB) | — PD-01 → PD-08 đạt về hành vi. Thiếu câu giải thích khi nút bị mờ (UP06, UP07) là góp ý UX. |
| 4. Tính toán | **Bộ tính ĐẠT; chat CHƯA ĐẠT** | Qua "Tính thử" và API: TT-01…07 đạt (UB13–UB19). Qua chat: TT-01, TT-02, TT-03 không đạt. |
| 5. Giao diện | **CHƯA ĐẠT** | GD-02 (KaTeX mất nội dung do `%`) |

Đạt hoàn toàn: ND-02, ND-05, ND-06, RS-01, RS-04 → RS-10, PD-01 → PD-08, TT-04 → TT-07, GD-01, GD-03 → GD-06.

## 5. Việc cần làm với bộ test

- **Sửa đáp án T01–T10** trong `data/omml/README_nguon.md` và `01_nhan_dien/bo_nhan_dien.json`: dùng `·` như file gốc, không dùng `\,`.
- **Bộ chạy:**
  - Mở khung "Chi tiết nguồn và lịch sử" trước khi đọc người duyệt và lịch sử.
  - Đọc thông báo dạng toast.
  - Tải lại danh sách sau khi xoá.
  - Chuẩn hoá thêm ngoặc nhóm khi so LaTeX.
- **Thêm mẫu T04** vào KB2, để RS-02 bắt được gợi ý sai trên giao diện.
- **Quyết định TT-01 đo trên kênh nào:** "Tính thử" (đạt) hay chat (chưa đạt). Đề xuất tách thành hai tiêu chí riêng.
