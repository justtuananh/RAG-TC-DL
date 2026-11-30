# KB2: Gợi ý và rà soát bản nháp

- **Input:** `inputs/moi_truong.local.json` + `bo_20_mau/02_ra_soat/mau.json`. Đọc thêm `_chung.md`.
- **Vai trò:** `admin` (hoặc `technician` nếu có).
- **Tiền điều kiện:** đã chạy KB1.
- **Output:** `ket_qua/<lần chạy>/kb2_ra_soat.json` (xem mục Output trong `_chung.md`).

```
Chạy test-case/chuc-nang-tinh-toan/06_ui_playwright/kb2_ra_soat.md
```

## Mẫu `loai = "goi_y"` (UR01–UR15): chỉ đọc, không sửa

1. `MO_TAI_LIEU(mau.tai_lieu, mau.file_tai_len)`.
2. `MO_CONG_THUC(mau.fid)`.
3. Đọc biểu thức tính hệ thống gợi ý:
   - **Không bấm Lưu.**
   - Bấm **✎ Chỉnh sửa**, đọc giá trị ô **Biểu thức tính** và cột key của bảng biến.
   - Bấm **Hủy**.
   - Ghi vào `ket_qua_thuc_te.bieu_thuc` và `ket_qua_thuc_te.bien`.
   - Đọc các cảnh báo vào `ket_qua_thuc_te.canh_bao`.
4. Chấm:
   - Nếu `bieu_thuc` rỗng: `danh_gia = "trong"`.
   - Nếu không rỗng, so với `gold.bieu_thuc` bằng `browser_evaluate`. Dán đoạn JS dưới đây, thay `A`, `B`, `VARS`:

     ```js
     () => { const A="<thực tế>", B="<gold>", V=<VARS>; const env=s=>s.replace(/\*\*/g,'^');
       const f=e=>new Function(...V,'sqrt','abs','return '+e.replace(/\^/g,'**'));
       for(let k=0;k<5;k++){const x=V.map(()=>0.5+Math.random()*5);
         const a=f(A)(...x,Math.sqrt,Math.abs), b=f(B)(...x,Math.sqrt,Math.abs);
         if(!(Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(b)))) return false;} return true; }
     ```

     - `VARS` là `gold.bien` (JSON).
     - Nếu tập biến thực tế khác `gold.bien`, hoặc hàm trả `false`: `danh_gia = "sai"`.
     - Nếu hàm trả `true`: `danh_gia = "dung"`.
     - Nếu `gold.bieu_thuc = null` mà hệ thống vẫn gợi ý biểu thức: `danh_gia = "sai"`.
   - `dat` theo `quy_tac_dat.goi_y`: đạt khi `danh_gia = "dung"`, hoặc khi `danh_gia = "trong"` và `gold.duoc_de_trong`.
   - Gặp `danh_gia = "sai"` thì ghi `ly_do_khong_dat` bắt đầu bằng `NGHIÊM TRỌNG:`.

## Mẫu `loai = "sua"` (UR16–UR20): sửa bản nháp F001 của D02

1. `MO_TAI_LIEU("D02", ...)` → `MO_CONG_THUC("F001")`.
2. Bấm **✎ Chỉnh sửa**, điền theo `mau.dinh_nghia`:
   1. **Tên công thức** = `ten`.
   2. **Biểu thức tính** = `bieu_thuc` (xoá nội dung cũ trước khi gõ).
   3. Đơn vị kết quả = `don_vi`. Nếu `don_vi` rỗng, chọn "Chọn đơn vị" (để trống).
   4. Bảng biến:
      - Biến phải đúng các `key` trong `bien`. Thêm biến còn thiếu, xoá biến thừa bằng nút **Xóa biến**.
      - Điền nhãn (`label`) và chọn đơn vị (`unit`) cho từng biến.
   5. Mở **Nâng cao**, điền:
      - `min` vào **Giới hạn giá trị biến**.
      - `dieu_kien[0]` vào **Điều kiện áp dụng**.
      - **Ca đối chứng**: đầu vào theo `ca_doi_chung.dau_vao` (giá trị và đơn vị), đáp án theo `ca_doi_chung.ket_qua`.
3. Bấm **Lưu thay đổi**.
   - Ghi `ket_qua_thuc_te.luu_duoc`: `true` nếu form đóng hoặc báo đã lưu, `false` nếu báo lỗi lưu.
   - Ghi `ket_qua_thuc_te.loi = LOI_HIEN_THI()`.
4. Xem khung quyết định. Nếu nút **Duyệt** bật được sau khi tick xác nhận, ghi `nut_duyet_bat = true`.
   - **Không bấm Duyệt.**
   - Bỏ tick xác nhận sau khi kiểm tra.
5. Chấm theo `quy_tac_dat.sua`.

UR20 để lại bản nháp D02/F001 ở trạng thái hợp lệ. Đây là chủ ý: các mẫu chạy theo thứ tự id.
