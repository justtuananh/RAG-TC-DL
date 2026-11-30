# Tiêu chí nghiệm thu: chức năng công thức

Có 5 chức năng nhỏ, mỗi chức năng có bộ tiêu chí riêng.

- **BB (bắt buộc):** phải đạt 100%.
- **MM (mong muốn):** cần đạt ít nhất 80% số tiêu chí MM của chức năng đó.

Quy tắc kết luận:

- Một **chức năng ĐẠT** khi đạt mọi tiêu chí BB và đủ ngưỡng MM.
- **Toàn bộ tính năng ĐẠT** khi cả 5 chức năng đều đạt.

Cột "Hiện trạng" ghi kết quả chạy ngày 30/11/2026 trên mã ở commit a55c713f.

## 1. Nhận diện công thức từ file

Bộ test: `01_nhan_dien/bo_nhan_dien.json`, dữ liệu trong `data/omml` (26 công thức) và `data/plain_text` (28 công thức).

| Mã | Mức | Tiêu chí | Ngưỡng | Hiện trạng |
|---|---|---|---|---|
| ND-01 | BB | Tìm được công thức OMML, đúng file và đúng thứ tự | 26/26 | ✅ 26/26 |
| ND-02 | BB | Không nhận thừa (phần "Ví dụ tính" viết chữ thường không được tính) | 0 công thức thừa | ✅ |
| ND-03 | BB | LaTeX trung thực với tài liệu gốc (so theo `quy_tac_so_sanh_latex`) | 26/26 | ✅ |
| ND-04 | BB | Mỗi công thức gắn đúng mục và có ngữ cảnh chứa đoạn văn quanh nó | 26/26 | ✅ |
| ND-05 | BB | Tài liệu chỉ có công thức chữ thường: không bịa công thức, xử lý không lỗi | 10/10 file, 0 công thức bịa | ✅ |
| ND-06 | BB | Xử lý cùng một file 2 lần cho kết quả giống hệt, không tạo bản nháp trùng (B01) | | cần chạy |
| ND-07 | BB | File hỏng hoặc đổi đuôi: báo lỗi tiếng Việt, không treo hàng đợi (B03) | | cần chạy |
| ND-08 | MM | Công thức không có dấu "=" (dấu ± hoặc ≈) vẫn có bản nháp loại "không tính được" | 2/2 | ❌ 0/2 |
| ND-09 | MM | Nhận diện được công thức viết bằng chữ thường | ≥ 80% (≥ 23/28) | ❌ 0/28 (chưa có tính năng) |

## 2. Gợi ý và rà soát bản nháp

Bộ test: `02_ra_soat/bo_ra_soat.json`. Kịch bản R01–R10 nằm trong cùng file.

| Mã | Mức | Tiêu chí | Ngưỡng | Hiện trạng |
|---|---|---|---|---|
| RS-01 | BB | Mỗi công thức có "=" có đúng 1 bản nháp ở trạng thái chờ duyệt; không bản nào tự duyệt | 24/24 | ✅ |
| RS-02 | BB | **Không có gợi ý biểu thức nào sai** (để trống được phép) | 0 sai | ❌ 3 sai (T04: `a_2r_tb`) |
| RS-03 | MM | Tỷ lệ gợi ý đúng trên 21 công thức có `goi_y` khác null | ≥ 60% (≥ 13/21) | ❌ 5/21 |
| RS-04 | BB | Bản nháp thiếu thông tin vẫn lưu được nhưng hiện lỗi và bị chặn duyệt (R02) | | cần chạy |
| RS-05 | BB | Sửa được tên, biểu thức, đơn vị, biến, điều kiện, ca đối chứng; revision tăng (R01) | | cần chạy |
| RS-06 | BB | Ca đối chứng sai đáp án thì báo "không khớp" (R03) | | cần chạy |
| RS-07 | BB | Biểu thức nguy hiểm hoặc đơn vị lạ bị từ chối (R04, R05) | | cần chạy |
| RS-08 | BB | Hai người sửa cùng lúc: người sau nhận 409, dữ liệu không bị ghi đè (R06) | | cần chạy |
| RS-09 | BB | Viewer không sửa được, kể cả qua API (R07) | 403 | cần chạy |
| RS-10 | BB | 19 công thức `ho_tro: true` rà soát tới 0 lỗi kiểm tra (R08) | 19/19 | cần chạy |
| RS-11 | MM | "Mở tài liệu gốc" nhảy đúng mục (R09); tạo lại bản nháp không ghi đè (R10) | 2/2 | cần chạy |

## 3. Phê duyệt

Bộ test: `03_phe_duyet/kich_ban_phe_duyet.json` (P01–P15).

| Mã | Mức | Tiêu chí | Kịch bản |
|---|---|---|---|
| PD-01 | BB | Duyệt cần tick xác nhận. Người duyệt lấy từ tài khoản đăng nhập, có thời điểm duyệt | P01, P02, P08 |
| PD-02 | BB | Bản nháp còn lỗi kiểm tra không duyệt được | P03 |
| PD-03 | BB | Từ chối bắt buộc nêu lý do; duyệt không bắt buộc ghi chú | P04, P05 |
| PD-04 | BB | Chỉ approver/admin được quyết định; technician và viewer nhận 403 | P06, P07 |
| PD-05 | BB | Sửa công thức sau khi duyệt thì quay về chờ duyệt, chưa tính được | P09 |
| PD-06 | BB | Duyệt theo revision cũ bị từ chối (409) | P10 |
| PD-07 | BB | Đổi hoặc xoá nguồn: công thức thành stale, khoá sửa, duyệt và tính | P11 |
| PD-08 | BB | Không có đường tự duyệt: sau khi nạp 10 file có 0 công thức approved | P12 |
| PD-09 | MM | Bị từ chối, sửa lại thì có thể duyệt lại | P13 |
| PD-10 | MM | Lịch sử ghi đủ các lần tạo, sửa, duyệt, từ chối kèm người và thời điểm | P14 |
| PD-11 | MM | **Cần chủ dự án quyết định:** người soạn có được tự duyệt bản của mình không | P15 |

## 4. Tính toán

Bộ test: `04_tinh_toan/bo_tinh_toan.json`. Bộ gồm 26 công thức (19 tính được, 7 chưa hỗ trợ), 24 ca dương, 14 ca âm N01–N14 và 5 ca trạng thái S01–S05.

Đáp án tính độc lập và khớp với phần ví dụ trong tài liệu.

| Mã | Mức | Tiêu chí | Ngưỡng | Hiện trạng (bộ tính, chưa qua giao diện) |
|---|---|---|---|---|
| TT-01 | BB | Ca dương khớp đáp án, lệch tương đối ≤ 1e-9, đơn vị đúng | 24/24 | ✅ 24/24 |
| TT-02 | BB | Đổi đơn vị đúng (các ca "Đổi đơn vị": mm↔m, kPa/bar↔Pa) | 5/5 | ✅ 5/5 |
| TT-03 | BB | Ca âm bị chặn, thông báo tiếng Việt chứa cụm mong đợi, không trả số | 14/14 | ❌ 11/14: N08, N10, N12 bị chặn nhưng thông báo chung chung "Không tính được trong miền số cho phép" thay vì "Mẫu số bằng 0" / "cùng số phần tử" / "X trùng nhau" |
| TT-04 | BB | **Dấu phẩy "0,5" không bao giờ bị hiểu thành 5** (N03, U12) | báo lỗi hoặc ra 4903.325 | ✅ báo lỗi |
| TT-05 | BB | Công thức chưa duyệt, sửa sau duyệt, nguồn đổi hoặc revision cũ đều không tính được (S01–S04) | 4/4 |
| TT-06 | BB | Kết quả kèm đơn vị, tài liệu nguồn, mã băm nguồn, người duyệt (S05) | |
| TT-07 | BB | Tính 2 lần cùng đầu vào cho chuỗi kết quả giống hệt (Decimal, không sai số float) | |
| TT-08 | MM | Hỗ trợ thêm 7 công thức `ho_tro: false`: đơn vị N, Ω, °C, °C⁻¹ và phép toán theo phần tử danh sách | theo dõi, không chặn |

## 5. Giao diện

Bộ test: `05_giao_dien/kich_ban_giao_dien.md` (U01–U21, chạy tay). Bản tự động bằng Playwright MCP nằm trong `06_ui_playwright/`.

| Mã | Mức | Tiêu chí | Kịch bản |
|---|---|---|---|
| GD-01 | BB | Đăng nhập; viewer chỉ thấy công thức đã duyệt và không có nút sửa/duyệt | U04, UI1-B1 |
| GD-02 | BB | Công thức hiển thị bằng KaTeX không lỗi, giống tài liệu gốc | U02, U03 (26/26) |
| GD-03 | BB | Sửa, lưu, hủy hoạt động; cảnh báo khi rời trang với thay đổi chưa lưu | U05–U07 |
| GD-04 | BB | Duyệt và từ chối trên giao diện đúng như mục 3 | U08, U09, UI1-B3 |
| GD-05 | BB | Tính thử trên giao diện cho cùng kết quả với TT-01 đến TT-04 | U10–U15, UI2 |
| GD-06 | BB | Công thức stale hiện cảnh báo, không có nút Tính thử hoặc Chỉnh sửa | U20 |
| GD-07 | MM | Tìm kiếm, lọc, menu "⋯", PDF có giải thích | U16–U18 |
| GD-08 | MM | Dùng được ở màn hình 375 px | U19 |
| GD-09 | MM | Chat dùng công thức đã duyệt để tính và trích dẫn nguồn | U21 |

## Phạm vi kịch bản UI (bo_20_mau + 06_ui_playwright)

Mỗi mẫu trong `bo_20_mau/*/mau.json` có trường `tieu_chi`. Bảng dưới sinh từ các trường đó. KB5 (`kb5_bo_sung.md`) có mẫu cho các tiêu chí BB mà KB1–KB4 không kiểm; một số mẫu KB5 gọi API từ trình duyệt đã đăng nhập.

| Mã | Mức | Tiêu chí | Mẫu kiểm |
|---|---|---|---|
| ND-01 | BB | Tìm được công thức OMML, đúng file và đúng thứ tự | KB1: 29 mẫu (D01…TL10) |
| ND-02 | BB | Không nhận thừa (phần "Ví dụ tính" viết chữ thường không được tính) | KB1: R16 |
| ND-03 | BB | LaTeX trung thực với tài liệu gốc (so theo `quy_tac_so_sanh_latex`) | KB1: 29 mẫu (D01…TL10) |
| ND-04 | BB | Mỗi công thức gắn đúng mục và có ngữ cảnh chứa đoạn văn quanh nó | KB1: 29 mẫu (D01…TL10) |
| ND-05 | BB | Tài liệu chỉ có công thức chữ thường: không bịa công thức, xử lý không… | KB1: R16 |
| ND-06 | BB | Xử lý cùng một file 2 lần cho kết quả giống hệt, không tạo bản nháp tr… | KB5: UB01, UB02 |
| ND-07 | BB | File hỏng hoặc đổi đuôi: báo lỗi tiếng Việt, không treo hàng đợi (B03) | KB5: UB03, UB04, UB05 |
| ND-08 | MM | Công thức không có dấu "=" (dấu ± hoặc ≈) vẫn có bản nháp loại "không … | KB1: K14, TL01, TL10 |
| ND-09 | MM | Nhận diện được công thức viết bằng chữ thường | **Chưa có mẫu** |
| RS-01 | BB | Mỗi công thức có "=" có đúng 1 bản nháp ở trạng thái chờ duyệt; không … | KB5: UB06 |
| RS-02 | BB | **Không có gợi ý biểu thức nào sai** (để trống được phép) | KB2: 15 mẫu (UR01…UR15); KB3: UP11 |
| RS-03 | MM | Tỷ lệ gợi ý đúng trên 21 công thức có `goi_y` khác null | KB2: 15 mẫu (UR01…UR15) |
| RS-04 | BB | Bản nháp thiếu thông tin vẫn lưu được nhưng hiện lỗi và bị chặn duyệt … | KB2: UR16, UR19 |
| RS-05 | BB | Sửa được tên, biểu thức, đơn vị, biến, điều kiện, ca đối chứng; revisi… | KB2: UR20 |
| RS-06 | BB | Ca đối chứng sai đáp án thì báo "không khớp" (R03) | KB2: UR17 |
| RS-07 | BB | Biểu thức nguy hiểm hoặc đơn vị lạ bị từ chối (R04, R05) | KB2: UR18 |
| RS-08 | BB | Hai người sửa cùng lúc: người sau nhận 409, dữ liệu không bị ghi đè (R… | KB5: UB08 |
| RS-09 | BB | Viewer không sửa được, kể cả qua API (R07) | KB5: UB09 |
| RS-10 | BB | 19 công thức `ho_tro: true` rà soát tới 0 lỗi kiểm tra (R08) | KB5: UB07 |
| RS-11 | MM | "Mở tài liệu gốc" nhảy đúng mục (R09); tạo lại bản nháp không ghi đè (… | **Chưa có mẫu** |
| PD-01 | BB | Duyệt cần tick xác nhận. Người duyệt lấy từ tài khoản đăng nhập, có th… | KB3: 14 mẫu (UP01…UP18) |
| PD-02 | BB | Bản nháp còn lỗi kiểm tra không duyệt được | KB3: UP09 |
| PD-03 | BB | Từ chối bắt buộc nêu lý do; duyệt không bắt buộc ghi chú | KB3: UP07, UP08 |
| PD-04 | BB | Chỉ approver/admin được quyết định; technician và viewer nhận 403 | KB3: UP19, UP20; KB5: UB09, UB10 |
| PD-05 | BB | Sửa công thức sau khi duyệt thì quay về chờ duyệt, chưa tính được | KB3: UP17 |
| PD-06 | BB | Duyệt theo revision cũ bị từ chối (409) | KB5: UB11 |
| PD-07 | BB | Đổi hoặc xoá nguồn: công thức thành stale, khoá sửa, duyệt và tính | KB5: UB20, UB21 |
| PD-08 | BB | Không có đường tự duyệt: sau khi nạp 10 file có 0 công thức approved | KB5: UB05, UB06 |
| PD-09 | MM | Bị từ chối, sửa lại thì có thể duyệt lại | **Chưa có mẫu** |
| PD-10 | MM | Lịch sử ghi đủ các lần tạo, sửa, duyệt, từ chối kèm người và thời điểm | KB3: UP18 |
| PD-11 | MM | **Cần chủ dự án quyết định:** người soạn có được tự duyệt bản của mình… | **Chưa có mẫu** |
| TT-01 | BB | Ca dương khớp đáp án, lệch tương đối ≤ 1e-9, đơn vị đúng | KB4: 12 mẫu (UC01…UC16) |
| TT-02 | BB | Đổi đơn vị đúng (các ca "Đổi đơn vị": mm↔m, kPa/bar↔Pa) | KB4: UC12, UC13, UC14; KB5: UB14, UB17 |
| TT-03 | BB | Ca âm bị chặn, thông báo tiếng Việt chứa cụm mong đợi, không trả số | KB4: UC17, UC18, UC20; KB5: UB16 |
| TT-04 | BB | **Dấu phẩy "0,5" không bao giờ bị hiểu thành 5** (N03, U12) | KB4: UC11; KB5: UB15 |
| TT-05 | BB | Công thức chưa duyệt, sửa sau duyệt, nguồn đổi hoặc revision cũ đều kh… | KB4: UC19; KB5: UB12 |
| TT-06 | BB | Kết quả kèm đơn vị, tài liệu nguồn, mã băm nguồn, người duyệt (S05) | KB5: UB13, UB18 |
| TT-07 | BB | Tính 2 lần cùng đầu vào cho chuỗi kết quả giống hệt (Decimal, không sa… | KB5: UB18, UB19 |
| TT-08 | MM | Hỗ trợ thêm 7 công thức `ho_tro: false`: đơn vị N, Ω, °C, °C⁻¹ và phép… | **Chưa có mẫu** |
| GD-01 | BB | Đăng nhập; viewer chỉ thấy công thức đã duyệt và không có nút sửa/duyệ… | KB3: UP20 |
| GD-02 | BB | Công thức hiển thị bằng KaTeX không lỗi, giống tài liệu gốc | KB1: 29 mẫu (D01…TL10) |
| GD-03 | BB | Sửa, lưu, hủy hoạt động; cảnh báo khi rời trang với thay đổi chưa lưu | KB2: UR20 |
| GD-04 | BB | Duyệt và từ chối trên giao diện đúng như mục 3 | KB3: 12 mẫu (UP01…UP16) |
| GD-05 | BB | Tính thử trên giao diện cho cùng kết quả với TT-01 đến TT-04 | KB5: 5 mẫu (UB13…UB17) |
| GD-06 | BB | Công thức stale hiện cảnh báo, không có nút Tính thử hoặc Chỉnh sửa | KB5: UB20 — gián tiếp: sau khi xoá nguồn, tài liệu biến mất khỏi giao diện nên không còn đường mở công thức stale; trạng thái stale và việc khoá sửa/duyệt/tính kiểm qua API |
| GD-07 | MM | Tìm kiếm, lọc, menu "⋯", PDF có giải thích | **Chưa có mẫu** |
| GD-08 | MM | Dùng được ở màn hình 375 px | **Chưa có mẫu** |
| GD-09 | MM | Chat dùng công thức đã duyệt để tính và trích dẫn nguồn | KB4: 20 mẫu (UC01…UC20); KB5: UB21 |

Chưa có mẫu: ND-09 (MM), RS-11 (MM), PD-09 (MM), PD-11 (MM), TT-08 (MM), GD-07 (MM), GD-08 (MM). Đều là MM, không chặn kết luận ĐẠT của chức năng.

PD-11 (người soạn có được tự duyệt bản của mình không) **chờ chủ dự án quyết định**.

## Tóm tắt hiện trạng (30/11/2026)

- **Nhận diện:** BB đạt; MM chưa đạt (ND-08, ND-09).
- **Rà soát:** **CHƯA ĐẠT** vì RS-02 (gợi ý sai ở T04).
- **Tính toán:** **CHƯA ĐẠT** vì TT-03 (3 thông báo lỗi chung chung). TT-01, TT-02, TT-04 đạt.
- **Phê duyệt, Giao diện:** chưa chạy (chạy bằng kịch bản UI 1 và 2).
