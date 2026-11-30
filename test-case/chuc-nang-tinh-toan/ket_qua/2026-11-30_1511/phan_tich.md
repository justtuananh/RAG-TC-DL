# Phân tích lần chạy 2026-11-30_1511

- **Hệ thống:** http://100.96.132.63:3000, chạy nhánh `fix/cong-thuc-sau-test` (api và frontend build lúc 14:49).
- **Cách chạy:** `chay_danh_gia.sh` gồm 3 bước: dọn kho, chạy KB1 → KB5, dọn kho. Chạy xong đã xoá hết tài liệu và công thức test.

## Kết quả: 114/114 mẫu đạt

| KB | Đạt |
|---|---|
| KB1 Nhận diện | 30/30 |
| KB2 Rà soát | 23/23 (thêm UR21–UR23) |
| KB3 Phê duyệt | 20/20 |
| KB4 Tính toán qua chat | 20/20 |
| KB5 Bổ sung | 21/21 |

- **Tiêu chí BB:** đạt tất cả.
- **Tiêu chí MM đã có mẫu:** ND-08, RS-03, PD-10, GD-09 đạt 100%.
- **Tiêu chí MM chưa có mẫu:** ND-09, RS-11, PD-09, PD-11, TT-08, GD-07, GD-08.

## So với các lượt trước

| Lượt | Code | Đạt |
|---|---|---|
| 2026-11-30_1301 | `a55c713f` (trước khi sửa) | 61/111 (chấm máy; xem `../2026-11-30_1301/phan_tich.md`) |
| 2026-11-30_1427 | `b121837a` | 103/114 |
| 2026-11-30_1449 | `e1703e19` | 113/114 (UB06 chấm theo đáp án cũ, mâu thuẫn ND-08) |
| 2026-11-30_1511 | `e1703e19` | **114/114** |

## Lỗi hệ thống đã sửa (nhánh `fix/cong-thuc-sau-test`)

| Lỗi | Tiêu chí | Commit |
|---|---|---|
| `%` không escape, KaTeX bỏ nội dung (T03/F003 trống) | ND-03, GD-02 | b121837a |
| Hệ phương trình `m:eqArr` bị dính dòng (R17) | ND-03 | b121837a |
| Mục "(root)" với tài liệu không dùng style heading | ND-04 | b121837a |
| Gợi ý sai `a_2r_tb`; thiếu gợi ý cho `·`, π, \|x\|, chữ Hy Lạp | RS-02, RS-03 | b121837a |
| Chat không dùng công thức đã duyệt: không đơn vị, số âm, đổi đơn vị, chỉ nêu tên, lượt bổ sung số liệu | TT-01–03, GD-09 | b121837a |
| Tệp hỏng báo lỗi tiếng Anh, lộ đường dẫn máy chủ | ND-07 | b121837a |
| Nút Duyệt / Từ chối mờ mà không giải thích; toast không có `role` | PD-02, PD-03 | b121837a |
| Công thức không có "=" không có bản nháp | ND-08 | 59e210d3 |
| Công thức bị từ chối không ghi người, thời điểm, lý do | GD-04 | f5ff71de |
| Lịch sử hiện mã tiếng Anh (`approve`, `draft_updated`) | PD-10 | cb02b72d |
| Đơn vị "1" làm "−0,8 1" hiển thị thành "−0,81" | TT-01 | e1703e19 |

## Sửa trong bộ test (không phải lỗi hệ thống)

- **Đáp án T05/T06/T07/T08/T09/T10:** đổi `\,` thành `·` cho đúng file gốc.
- **Đáp án T10-3:** đổi sang dạng phân số như file gốc.
- **UB06:** đếm cả công thức không có "=" (theo ND-08).
- **Bộ chạy:**
  - Mở khung "Chi tiết nguồn" mà không bấm đảo.
  - Đọc toast và danh sách "Điều kiện để quyết định".
  - Tải lại trang sau khi xoá.
  - So LaTeX bỏ qua ngoặc nhóm.
  - So biểu thức bỏ qua điểm thử ngoài miền.
  - Dò số cấm không khớp nhầm "0".
- **Mẫu mới:** UR21–UR23 (tích viết liền T04, ký hiệu hàm u(x) T07).

## Còn lại

- 7 tiêu chí MM chưa có mẫu (xem trên).
- PD-11 chờ chủ sản phẩm quyết định.
- `run_eval` (retrieval) chưa chạy lại. Thay đổi không chạm vào chunker và retriever; mục của công thức chỉ đổi trong sổ công thức và `extraction_report`.
