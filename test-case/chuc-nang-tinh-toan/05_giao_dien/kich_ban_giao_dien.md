# Kịch bản kiểm thử giao diện "Công thức và phê duyệt"

Chạy trên http://localhost:3000, tab **Tài liệu** → chọn tài liệu → **Công thức và phê duyệt**.
Dữ liệu: 10 file trong `../data/omml/` đã tải lên. Tài khoản: `tech`, `duyet`, `admin`, `xem`.
Ghi kết quả vào cột cuối: Đạt / Không đạt + ghi chú hoặc ảnh chụp.

| ID | Vai trò | Thao tác | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|
| U01 | duyet | Mở T09 | Danh sách thu gọn: mỗi dòng có chấm trạng thái, mã F00x, tên ngắn, đơn vị. Mặc định lọc "Chờ duyệt" | |
| U02 | duyet | Bấm một dòng | Mở rộng: công thức hiển thị đúng như tài liệu gốc (KaTeX, không lỗi đỏ), bảng biến, đơn vị kết quả | |
| U03 | duyet | So công thức hiển thị với file Word gốc cho 26 công thức | 26/26 giống nhau về ký hiệu, chỉ số, số mũ | |
| U04 | xem | Mở T09 | Chỉ thấy công thức đã duyệt; không có nút Chỉnh sửa, Duyệt, Tạo bản nháp, bộ lọc trạng thái | |
| U05 | tech | Bấm "✎ Chỉnh sửa", sửa đơn vị, Lưu | Lưu thành công, thông tin cập nhật ngay, không phải tải lại trang | |
| U06 | tech | Đang sửa dở, chuyển sang tài liệu khác | Cảnh báo mất thay đổi chưa lưu | |
| U07 | tech | Nhấn "Hủy" khi đang sửa | Trở về nội dung trước khi sửa | |
| U08 | duyet | Duyệt bản nháp hợp lệ (tick xác nhận) | Dòng đổi sang trạng thái Đã duyệt, vẫn đang mở để xem | |
| U09 | duyet | Từ chối không nhập lý do | Thông báo lỗi tiếng Việt, không đổi trạng thái | |
| U10 | bất kỳ | Bấm "Tính thử" công thức T09-1 đã duyệt, nhập ρ=1000 kg/m3, g=9.80665 m/s2, h=0.5 m, tick điều kiện | Kết quả **4903.325 Pa**, kèm tên tài liệu nguồn và người duyệt | |
| U11 | bất kỳ | Như U10 nhưng h = 500 mm | Kết quả 4903.325 Pa | |
| U12 | bất kỳ | Như U10 nhưng h = 0,5 (dấu phẩy) | Báo lỗi nhập số hoặc ra 4903.325; **tuyệt đối không** ra 49033.25 | |
| U13 | bất kỳ | Như U10, không tick điều kiện | Không tính, báo cần xác nhận điều kiện | |
| U14 | bất kỳ | Như U10, h = -0.5 | Báo "Ngoài miền giá trị" | |
| U15 | bất kỳ | Tính T05-2 (slope) với danh sách x, y theo bộ 04 | 0.98 | |
| U16 | duyet | Ô tìm kiếm gõ "LOD" ở T06 | Chỉ còn công thức LOD | |
| U17 | tech | Menu "⋯" → Tạo bản nháp từ DOCX trên tài liệu đã có bản nháp | Không tạo trùng; thông báo số bản nháp mới = 0 | |
| U18 | tech | Mở tài liệu PDF | Không có nút tạo bản nháp, có giải thích PDF chưa hỗ trợ | |
| U19 | bất kỳ | Màn hình hẹp 375 px | Không tràn ngang, đọc được công thức, nút bấm được | |
| U20 | bất kỳ | Công thức stale (sau khi thay file nguồn) | Hiện cảnh báo nguồn đã đổi, không có nút Tính thử / Chỉnh sửa | |
| U21 | bất kỳ | Hỏi trong chat "tính áp suất thủy tĩnh với ρ=1000, g=9,80665, h=0,5 m" | Dùng công thức T09-1 đã duyệt, ra 4903.325 Pa, trích dẫn nguồn | |
