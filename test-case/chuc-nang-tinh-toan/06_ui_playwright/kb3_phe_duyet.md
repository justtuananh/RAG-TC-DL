# KB3: Phê duyệt công thức

- **Input:** `inputs/moi_truong.local.json` + `bo_20_mau/03_phe_duyet/mau.json`. Đọc thêm `_chung.md`.
- **Tiền điều kiện:** 10 file T01–T10 (`test-case/chuc-nang-tinh-toan/data/omml/`) tải lên được. Nếu chưa có, MO_TAI_LIEU tự tải.
- **Output:** `ket_qua/<lần chạy>/kb3_phe_duyet.json` (xem mục Output trong `_chung.md`).

```
Chạy test-case/chuc-nang-tinh-toan/06_ui_playwright/kb3_phe_duyet.md
```

Chạy đúng thứ tự UP01 → UP20.

**Cảnh báo:** kịch bản này duyệt thật trên hệ thống đang chạy.

## Với mỗi mẫu

1. **Đăng nhập.** `DANG_NHAP(mau.tai_khoan)`. Nếu tài khoản trong `moi_truong` là `null`, ghi `dat: null`, `ly_do_khong_dat: "khong_chay: thiếu tài khoản …"` và sang mẫu sau.
2. **Mở công thức.** `MO_TAI_LIEU(mau.tai_lieu, mau.file_tai_len)`, rồi `MO_CONG_THUC(mau.fid)`.
3. **Điền định nghĩa.** Chỉ làm khi `mau.dinh_nghia` khác null và trạng thái đang là **Chờ duyệt**.
   1. Mở file theo đường dẫn trước dấu `#`, lấy phần tử `cong_thuc` có `id` bằng phần sau dấu `#`.
   2. Bấm **✎ Chỉnh sửa** và điền:
      - **Tên công thức** = `ten`.
      - **Biểu thức tính** = `bieu_thuc`.
      - Đơn vị kết quả = `don_vi`.
   3. Điền bảng biến từ `bien`:
      - Mỗi biến gồm `key`, `label`, `unit`.
      - Biến có `kind: "series"` thì chọn **Danh sách số**.
   4. Mở **Nâng cao** và điền:
      - Giới hạn: `min`, và `exclusive_min` nếu có.
      - **Điều kiện áp dụng** = `dieu_kien[0]`.
      - **Ca đối chứng** = `ca[0]`: `dau_vao` là `{key: [giá trị, đơn vị]}`, đáp án là `ket_qua`.
   5. Bấm **Lưu thay đổi**.
   6. Nếu vẫn còn lỗi kiểm tra, ghi lỗi vào `ket_qua_thuc_te.thong_bao` (UP11 cần kiểm tra kỹ bước này).
4. **Thao tác** theo `mau.thao_tac.loai`.
   - `duyet`:
     1. Tick "Tôi đã đối chiếu công thức với tài liệu gốc." chỉ khi `tick_xac_nhan = true`.
     2. Bấm **Duyệt**. Nếu nút bị mờ, ghi thông báo "nút Duyệt bị vô hiệu".
   - `tu_choi`:
     1. Gõ `ly_do` vào ô **Nhận xét và căn cứ** (có thể để trống).
     2. Bấm **Từ chối**.
   - `sua_sau_duyet`:
     1. Bấm **✎ Chỉnh sửa**.
     2. Thêm " (sửa)" vào cuối **Tên công thức**.
     3. Bấm **Lưu thay đổi**.
   - `xem`: không thao tác gì.
5. **Đọc kết quả.**
   - `ket_qua_thuc_te.trang_thai_sau`: nhãn trạng thái của dòng (Chờ duyệt / Đã duyệt / Từ chối / Nguồn đã đổi).
   - `ket_qua_thuc_te.thong_bao`: kết quả của `LOI_HIEN_THI()`, nối các dòng lại.
   - `ket_qua_thuc_te.nguoi_duyet`: dòng "Duyệt bởi … lúc …", nếu có.
   - `ket_qua_thuc_te.nut_hien_thi`: các nút đang hiện trong khung công thức (✎ Chỉnh sửa, Tính thử, Duyệt, Từ chối) và việc có hay không ô **Lọc trạng thái công thức**.
   - Nếu gold có `lich_su_toi_thieu`: mở **Chi tiết nguồn và lịch sử** và chép các mục lịch sử theo thứ tự.
   - Nếu gold có `chi_thay_da_duyet`: kiểm tra mọi dòng trong danh sách đều có trạng thái Đã duyệt.
6. **Chấm** theo `quy_tac_dat`. Thay `<tai_khoan>` bằng tên tài khoản đang đăng nhập trước khi so.
