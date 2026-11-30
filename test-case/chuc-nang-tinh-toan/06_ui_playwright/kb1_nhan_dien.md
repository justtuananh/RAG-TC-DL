# KB1: Nhận diện công thức từ file

**Input:** `inputs/moi_truong.local.json` + `bo_20_mau/01_nhan_dien/mau.json`. Đọc thêm `_chung.md` trước khi chạy.
**Vai trò:** `admin`.
**Bộ mẫu:** 30 tài liệu, mỗi mẫu gồm tên tài liệu và danh sách công thức phải nhận (tên, LaTeX, mục). 20 file tổng hợp D01–R20 và 10 tài liệu mẫu TL01–TL10 (file `data/omml/T01…T10`, 26 công thức). Bảng dễ đọc: `bo_20_mau/01_nhan_dien/DANH_SACH_CONG_THUC.md`.
**Output:** `ket_qua/<lần chạy>/kb1_nhan_dien.json` (xem mục Output trong `_chung.md`).

Lệnh chạy:

```
Chạy test-case/chuc-nang-tinh-toan/06_ui_playwright/kb1_nhan_dien.md
```

## Với mỗi mẫu

1. `DANG_NHAP(admin)`. Chỉ làm ở mẫu đầu tiên.
2. `MO_TAI_LIEU(mau.ten_tai_lieu, mau.file_tai_len)`.
   - Nếu tải lên lỗi, ghi thông báo vào `ket_qua_thuc_te.thong_bao`, đặt `dat = false`, rồi chuyển sang mẫu sau.
3. Đặt **Lọc trạng thái công thức** = "Tất cả". Đọc mọi dòng trong **Danh sách công thức**, lấy các mã `F00x`.
   - Ghi `ket_qua_thuc_te.so_cong_thuc` = số dòng.
   - Nếu danh sách trống, đọc thông báo hiển thị vào `ket_qua_thuc_te.thong_bao`.
4. Với mỗi dòng, theo thứ tự mã:
   1. `MO_CONG_THUC(fid)`.
   2. `latex = DOC_LATEX()`.
   3. Mở **Chi tiết nguồn và lịch sử** để đọc mục chứa (đường dẫn mục).
   4. Thêm `{fid, latex, muc}` vào `ket_qua_thuc_te.cong_thuc`.
5. Chấm theo `quy_tac_dat` trong mau.json:
   - So số lượng.
   - Với từng `gold.cong_thuc[i]`, tìm công thức thực tế cùng `fid`:
     - LaTeX tương đương sau chuẩn hoá.
     - `muc` thực tế kết thúc bằng `gold.muc`.
   - Đạt cả ba (đúng số lượng, LaTeX tương đương, mục khớp) thì `dat = true`. Nếu không, `dat = false` và `ly_do_khong_dat` ghi rõ điểm lệch, ví dụ: `F001 latex: thực tế "…" ≠ gold "…"`.

## Lưu ý khi chấm

Giao diện chỉ liệt kê công thức **có dấu "="** (bản nháp). Gold vẫn tính cả công thức không có "=" (mẫu K14, TL01 và các mẫu có `co_dau_bang: false`), nên các mẫu này KHÔNG ĐẠT là đúng hiện trạng. Ghi thêm trong `ly_do_khong_dat` số công thức có "=" đã nhận đúng / `gold.so_ban_nhap_mong_doi` (tiêu chí ND-08). Không sửa gold.
