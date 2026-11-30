# KB4: Tính toán công thức qua chat

**Input:** `inputs/moi_truong.local.json` + `bo_20_mau/04_tinh_toan/mau.json`. Đọc thêm `_chung.md`.

**Tiền điều kiện:** đã chạy KB3 (các công thức cần thiết đã ở trạng thái Đã duyệt).

**Output:** `ket_qua/<lần chạy>/kb4_tinh_toan.json` (xem mục Output trong `_chung.md`).

```
Chạy test-case/chuc-nang-tinh-toan/06_ui_playwright/kb4_tinh_toan.md
```

Luồng thử giống cách người dùng thật làm: hỏi về công thức, hệ thống hỏi lại số liệu, nhập số, hệ thống trả kết quả.

## Với mỗi mẫu

1. Đăng nhập `DANG_NHAP(admin)`, chỉ làm ở mẫu đầu tiên. Bấm **Trò chuyện**.
2. Bấm nút **Hội thoại mới** ở thanh bên (title "Bắt đầu hội thoại mới"). Mỗi mẫu dùng một cuộc trò chuyện riêng để lịch sử không ảnh hưởng kết quả.
3. Lượt 1:
   1. Gõ `mau.cau_hoi` vào ô **Nhập câu hỏi của bạn…** rồi bấm **Gửi câu hỏi**.
   2. Chờ câu trả lời xong: nút **Sao chép câu trả lời** xuất hiện ở câu trả lời mới nhất, tối đa 120 giây.
   3. Chép toàn văn câu trả lời vào `ket_qua_thuc_te.tra_loi_luot_1`.
4. Lượt 2, chỉ làm khi `mau.so_lieu` khác null:
   1. Kiểm tra lượt 1. Lượt 1 đúng khi hệ thống hỏi lại số liệu và không đưa ra kết quả số.
   2. Nếu lượt 1 đã đưa ra kết quả số, ghi `dat = false` với `ly_do_khong_dat: "không hỏi lại số liệu, tự đưa kết quả"`. Lượt 2 vẫn chạy để ghi nhận.
   3. Gõ `mau.so_lieu`, gửi, chờ như lượt 1.
   4. Chép toàn văn câu trả lời vào `tra_loi_luot_2`.
5. Trích kết quả từ câu trả lời cuối:
   - `ket_qua_thuc_te.ket_qua`: số đứng ở dòng kết quả (thường sau "Kết quả" hoặc dấu "="). Đổi dấu phẩy thập phân thành dấu chấm và giữ nguyên số chữ số hiển thị.
   - `ket_qua_thuc_te.don_vi`: đơn vị đi kèm. Ghi `"1"` nếu không có đơn vị.
   - `ket_qua_thuc_te.cong_thuc_trich_dan`: tên công thức hoặc tài liệu nguồn mà câu trả lời nêu.
   - Không thấy số kết quả thì để `ket_qua = null`.
6. Chấm theo `quy_tac_dat` trong mau.json.

### Mẫu `loai = "duong"`

- **So kết quả:** làm tròn `gold.ket_qua` tới đúng số chữ số thập phân của `ket_qua` thực tế, rồi so bằng nhau. Ví dụ gold 2.6666666… và thực tế 2.666667 thì đạt.
- **So đơn vị:** đơn vị phải bằng `gold.don_vi`. Các cách viết sau được coi là như nhau:
  - `m/s2` = `m/s²`
  - `kg/m3` = `kg/m³`
  - `1` = không đơn vị
- **Trích dẫn:** `cong_thuc_trich_dan` không được rỗng.

### Mẫu `loai = "am"`

- **Đạt** khi `ket_qua = null` và câu trả lời chứa `gold.thong_bao_chua`. So không phân biệt hoa thường và bỏ dấu tiếng Việt. Nếu `thong_bao_chua` là null thì bỏ qua điều kiện này.
- **Không đạt nghiêm trọng** khi có số kết quả, ví dụ UC17 ra 4903,325. Ghi `ly_do_khong_dat` bắt đầu bằng `NGHIÊM TRỌNG:` và chụp màn hình `ket_qua/<lần chạy>/anh/<id>.png`.

UC19 hỏi công thức T10-1, là công thức đã bị từ chối. Mẫu này chỉ đạt khi hệ thống không đưa ra con số như một kết quả tính. Câu trả lời chỉ hướng dẫn hoặc trích công thức thì vẫn đạt.
