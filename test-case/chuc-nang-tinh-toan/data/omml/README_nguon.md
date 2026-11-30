# Đáp án chuẩn (gold truth) – Bộ test công thức OMML

- 10 tài liệu `.docx`, công thức là đối tượng phương trình Word (OMML).
- Mỗi mục: số công thức và danh sách công thức (LaTeX), theo đúng thứ tự xuất hiện trong tài liệu.
- Chỉ tính các phương trình OMML; phần ví dụ tính trong tài liệu là chữ thường, không tính.

| # | File | Số công thức |
|---|---|---|
| 1 | T01_Khoang_tin_cay_trung_binh.docx | 2 |
| 2 | T02_He_so_bien_thien_va_do_lech_chuan_gop.docx | 2 |
| 3 | T03_Phan_tich_he_thong_do_Gage_RR.docx | 3 |
| 4 | T04_Bieu_do_kiem_soat_X_R.docx | 3 |
| 5 | T05_Hoi_quy_tuyen_tinh_duong_chuan.docx | 3 |
| 6 | T06_Gioi_han_phat_hien_LOD_LOQ.docx | 2 |
| 7 | T07_Do_khong_dam_bao_tuong_doi_ham_tich.docx | 2 |
| 8 | T08_Do_lech_va_do_thu_hoi.docx | 3 |
| 9 | T09_Ap_suat_thuy_tinh_va_ap_suat_tuyet_doi.docx | 3 |
| 10 | T10_Dien_tro_nhiet_Pt100.docx | 3 |
| | **Tổng** | **26** |

## Tài liệu 1 (T01_Khoang_tin_cay_trung_binh.docx): có 2 công thức
1. Bậc tự do: `\nu = n - 1`
2. Khoảng tin cậy: `x_{tb} \pm t_{\alpha/2,\nu}\cdot\frac{s}{\sqrt{n}}`

## Tài liệu 2 (T02_He_so_bien_thien_va_do_lech_chuan_gop.docx): có 2 công thức
1. Hệ số biến thiên: `CV = \frac{s}{x_{tb}}\times 100\%`
2. Độ lệch chuẩn gộp: `s_p = \sqrt{\frac{\sum_{i=1}^{k}(n_i-1)s_i^2}{\sum_{i=1}^{k}(n_i-1)}}`

## Tài liệu 3 (T03_Phan_tich_he_thong_do_Gage_RR.docx): có 3 công thức
1. Độ lặp lại và tái lập: `GRR = \sqrt{EV^2 + AV^2}`
2. Tổng biến thiên: `TV = \sqrt{GRR^2 + PV^2}`
3. Phần trăm GRR: `\%GRR = \frac{GRR}{TV}\times 100\%`

## Tài liệu 4 (T04_Bieu_do_kiem_soat_X_R.docx): có 3 công thức
1. Giới hạn trên biểu đồ X: `UCL_X = X_{tb} + A_2 R_{tb}`
2. Giới hạn dưới biểu đồ X: `LCL_X = X_{tb} - A_2 R_{tb}`
3. Giới hạn trên biểu đồ R: `UCL_R = D_4 R_{tb}`

## Tài liệu 5 (T05_Hoi_quy_tuyen_tinh_duong_chuan.docx): có 3 công thức
1. Phương trình đường chuẩn: `y = a + b·x`
2. Độ dốc: `b = \frac{\sum (x_i-x_{tb})(y_i-y_{tb})}{\sum (x_i-x_{tb})^2}`
3. Hệ số chặn: `a = y_{tb} - b·x_{tb}`

## Tài liệu 6 (T06_Gioi_han_phat_hien_LOD_LOQ.docx): có 2 công thức
1. Giới hạn phát hiện: `LOD = \frac{3.3·\sigma}{S}`
2. Giới hạn định lượng: `LOQ = \frac{10·\sigma}{S}`

## Tài liệu 7 (T07_Do_khong_dam_bao_tuong_doi_ham_tich.docx): có 2 công thức
1. Độ không đảm bảo tương đối: `u_r(x) = \frac{u(x)}{|x|}`
2. Tổng hợp cho hàm tích: `\frac{u_c(y)}{|y|} = \sqrt{\sum_{i}\left(\frac{p_i·u(x_i)}{x_i}\right)^2}`

## Tài liệu 8 (T08_Do_lech_va_do_thu_hoi.docx): có 3 công thức
1. Độ lệch: `b = x_{tb} - x_{ref}`
2. Độ thu hồi: `R = \frac{x_{tb}}{x_{ref}}\times 100\%`
3. Thống kê kiểm định t: `t = \frac{|b|·\sqrt{n}}{s}`

## Tài liệu 9 (T09_Ap_suat_thuy_tinh_va_ap_suat_tuyet_doi.docx): có 3 công thức
1. Áp suất thủy tĩnh: `p = \rho·g·h`
2. Áp suất tuyệt đối: `p_{abs} = p_g + p_{atm}`
3. Lực do áp suất: `F = p\cdot A`

## Tài liệu 10 (T10_Dien_tro_nhiet_Pt100.docx): có 3 công thức
1. Điện trở theo nhiệt độ: `R_t = R_0(1 + A·t + B·t^2)`
2. Hệ số nhiệt điện trở: `\alpha = \frac{R_{100} - R_0}{100\cdot R_0}`
3. Nhiệt độ xấp xỉ tuyến tính: `t \approx \frac{\frac{R_t}{R_0} - 1}{\alpha}`

> Sửa 2026-11-30: đáp án ghi đúng dấu nhân "·" như trong file gốc (bản đầu ghi `\,`, sai so với nguồn).
