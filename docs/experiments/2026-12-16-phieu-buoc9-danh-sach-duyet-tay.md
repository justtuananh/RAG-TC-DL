# Danh sách công thức đề nghị owner duyệt tay (bước 9)

Sinh tự động từ bản sao sổ công thức `/tmp/registry-buoc9-final.sqlite3` ngày 2026-12-16.
**Không công thức nào được tự duyệt trong lượt này**; mọi bản ghi đang chờ duyệt vẫn giữ nguyên trạng thái.

- Tổng bản nháp: **618** · chờ duyệt: 618 · có biểu thức: 186 · đạt kiểm máy M1–M6: **77**.

## Cách owner duyệt trên giao diện

1. Mở `http://<máy chủ>:3000`, đăng nhập bằng tài khoản quản trị.
2. Vào **Tài liệu** → chọn tài liệu → tab **Công thức và phê duyệt**. Có thể dán đoạn `#cong-thuc/<document_id>/<id>` sau địa chỉ để mở thẳng một công thức.
3. Lọc **Chờ duyệt**, mở công thức, bấm **Chỉnh sửa** và hoàn thiện đủ 5 bước: (1) công thức đúng nguồn, (2) cách tính + đơn vị kết quả, (3) đại lượng có ý nghĩa và đơn vị, (4) điều kiện áp dụng, (5) một ca kiểm tra số liệu + đáp án. Bấm **Lưu thay đổi**.
4. Đối chiếu **Mở tài liệu gốc**, ghi nhận xét/căn cứ, tick **Tôi đã đối chiếu công thức với tài liệu gốc** và bấm **Duyệt** (nút bị khoá nếu còn thiếu bước). Công thức không cần tính thì bấm ✕ / **Bỏ qua**; công thức chỉ là ký hiệu (không có dấu `=`) có thể bỏ qua hàng loạt ở menu ⋯.
5. Chỉ công thức đã duyệt mới được dùng để tính trong chat; công thức chỉ đạt kiểm máy vẫn mang nhãn chưa duyệt và chỉ vào danh mục khi cờ `calc.phieu.unreviewed_formulas` bật. Người duyệt được ghi bằng tài khoản đăng nhập; sửa công thức đã duyệt sẽ thu hồi phê duyệt để duyệt lại.

## Tổng hợp theo tài liệu

| Tài liệu | Bản nháp | Có biểu thức | Đạt kiểm máy |
|---|---:|---:|---:|
| `QTKD_1.071_2022_FINAL` | 35 | 10 | 10 |
| `QTHC_1.024_2021` | 69 | 24 | 7 |
| `QTKD_1.159_2021_ND_FINAL` | 210 | 20 | 4 |
| `QTKĐ_1.106_2018` | 64 | 6 | 4 |
| `QTKĐ_1.158_2021` | 8 | 4 | 4 |
| `QTKĐ_1.197_2024` | 12 | 4 | 4 |
| `QTKĐ_1.213_2025` | 11 | 4 | 4 |
| `2023._QTKD_1.190_2023_DPI_610_ND_24.01.24` | 50 | 34 | 3 |
| `QTKĐ_1.005_2013` | 14 | 5 | 3 |
| `QTKĐ_1.017_2014` | 3 | 3 | 3 |
| `QTKĐ_1.018_2014` | 16 | 7 | 3 |
| `QTKĐ_1.021_2014` | 6 | 5 | 3 |
| `QTKĐ_1.092_2017` | 12 | 4 | 3 |
| `QTKĐ_1.140_2020` | 5 | 3 | 3 |
| `QTKĐ_1.205_2024` | 7 | 3 | 3 |
| `QTKD_1.160_2021_ND_FINAL` | 49 | 24 | 2 |
| `QTKĐ_1.044_2015` | 5 | 3 | 2 |
| `QTKĐ_1.062_2016` | 4 | 4 | 2 |
| `QTKĐ_1.107_2018` | 4 | 2 | 2 |
| `QTKĐ_1.133_2020` | 2 | 2 | 2 |
| `QTKĐ_1.139_2020` | 10 | 2 | 2 |
| `QTKD_1.061_2021_ND_V2` | 6 | 3 | 1 |
| `QTKĐ_1.037_2021` | 4 | 2 | 1 |
| `QTKĐ_1.085_2017` | 3 | 2 | 1 |
| `QTKĐ_1.141_2020` | 2 | 1 | 1 |
| `QTKD_1.062_2021_ND` | 3 | 3 | 0 |
| `QTKD_1.063_2021_BPL` | 4 | 2 | 0 |

## 1. Ứng viên nên duyệt tay trước (đạt kiểm máy M1–M6)

Đây là các công thức đã có biểu thức, biến, ý nghĩa và đơn vị đọc được từ tài liệu, qua kiểm máy. Đạt kiểm máy không thay thế việc đối chiếu nguồn và không bắt được dấu/công thức gõ sai ngay trong tài liệu.

### `2023._QTKD_1.190_2023_DPI_610_ND_24.01.24` (3 công thức)

#### F001 · Bù áp suất do chênh cao cột chất lỏng — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/a8ac0135ac78ed8027796bf714b13a4b`
- Công thức trích nguyên văn: `\Delta P_{0}=ρ×g×h (1)`
- Biểu thức tính: `rho*g*h` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `g` [m/s2] Giá trị gia tốc tại nơi kiểm định; `h` [m] Chênh lệch chiều cao giữa hai điểm mốc cơ sở của DPI 610 và chuẩn; `rho` [kg/m3] Khối lượng riêng của môi trường truyền áp suất
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Độ lệch được xác định theo công thức (4)
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/a74bb56a69f328096a5a4712314975a0`
- Công thức trích nguyên văn: `ρ=\frac{\sum_{i=1}^{n}{P_{k,i}}}{n}-P_{C} (4)`
- Biểu thức tính: `mean(p_k)-p_c` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `p_c` [Pa] Giá trị áp suất đọc được trên AKC; `p_k` [Pa] Giá trị áp suất đọc được trên DPI 610 tại loạt đo thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F005 · Sai số gồm độ lệch và độ không đảm bảo mở rộng — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/f400fe76b8680c66be115e70b7c6eed4`
- Công thức trích nguyên văn: `\Delta P=\left\| ρ \right\|+U (5)`
- Biểu thức tính: `abs(rho)+u` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `rho` [Pa] Độ lệch; `u` [Pa] Độ không đảm bảo đo mở rộng (k = 2, P = 95 %)
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTHC_1.024_2021` (7 công thức)

#### F001 · F001 — Giá trị nhiệt độ trung bình của nhiệt kế chuẩn, được xác định bằng giá trị nhiệt độ trung bình của đầu đo nhiệt độ chuẩn ở vị trí tâm hình học của tủ vi khí hậu
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/e7ec2a475b35b05bdb7bb9daf5e49a19`
- Công thức trích nguyên văn: `\overline{t}_{c}=\frac{1}{n}\sum_{j=1}^{n}{t_{cj}}`
- Biểu thức tính: `mean(t_c)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c` [°C] Giá trị nhiệt độ của nhiệt kế chuẩn tại vị trí tâm hình học của tủ vi khí hậu ở lần đọc thứ j
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Giá trị nhiệt độ trung bình của tủ vi khí hậu tại mỗi điểm nhiệt độ kiểm tra
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/e750d5a0ff7359586cd5b47083070e46`
- Công thức trích nguyên văn: `\overline{t}_{k}=\frac{1}{n}\sum_{j=1}^{n}{t_{kj}}`
- Biểu thức tính: `mean(t_k)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_k` [°C] Giá trị nhiệt độ của tủ vi khí hậu ở lần đọc thứ j
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F007 · F007 — Số hiệu chính của tủ vi khí hậu tại mỗi điểm nhiệt độ kiểm tra
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/c40e0d6088b179fce4b5ec28f81310d2`
- Công thức trích nguyên văn: `Δt= \overline{t}_{c}+ δt_{c}-\overline{t}_{k}`
- Biểu thức tính: `t_c_tb+delta_t_c-t_k_tb` · đơn vị kết quả: `°C`
- Định nghĩa biến: `delta_t_c` [°C] Số hiệu chính của đầu đo nhiệt độ chuẩn ở vị trí tâm hình học của tủ vi khí hậu, theo giấy chứng nhận hiệu chuẩn; `t_c_tb` [°C] Giá trị nhiệt độ trung bình của nhiệt kế chuẩn, được xác định bằng giá trị nhiệt độ trung bình của đầu đo nhiệt độ chuẩn ở vị trí tâm hình học của tủ vi khí hậu; `t_k_tb` [°C] Giá trị nhiệt độ trung bình của tủ vi khí hậu tại mỗi điểm nhiệt độ kiểm tra
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F020 · F020 — Giá trị độ ẩm trung bình của đầu đo độ ẩm chuẩn đặt tại vị trí tâm hình học của tủ vi khí hậu
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/e42c3484efe8bc9384e20e40ed61fc23`
- Công thức trích nguyên văn: `\overline{φ}_{c}=\frac{1}{n}\sum_{j=1}^{n}{φ_{cj}}`
- Biểu thức tính: `mean(phi_c)` · đơn vị kết quả: `%RH`
- Định nghĩa biến: `phi_c` [%RH] Giá trị độ ẩm của đầu đo độ ẩm chuẩn ở vị trí tâm hình học của tủ vi khí hậu ở lần đọc thứ j
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F023 · F023 — Giá trị độ ẩm trung bình của tủ vi khí hậu
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/68d655738c41238df0b6b50a93570c1b`
- Công thức trích nguyên văn: `\overline{φ}_{k}=\frac{1}{n}\sum_{j=1}^{n}{φ_{kj}}`
- Biểu thức tính: `mean(phi_k)` · đơn vị kết quả: `%RH`
- Định nghĩa biến: `phi_k` [%RH] Giá trị độ ẩm của tủ vi khí hậu ở lần đọc thứ j
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F048 · F048 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/601cd11291b417428fa63347e14d3dcc`
- Công thức trích nguyên văn: `u_{k2}= \frac{δt_{od}}{\sqrt{3}}`
- Biểu thức tính: `(delta_t_od)/(sqrt(3))` · đơn vị kết quả: `°C`
- Định nghĩa biến: `delta_t_od` [°C] Độ ổn định nhiệt độ của tủ vi khí hậu tại mỗi điểm nhiệt độ kiểm tra
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F049 · F049 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/611297bbb4933e93d405899f16cb66a6`
- Công thức trích nguyên văn: `u_{k3}= \frac{δt_{dd}}{\sqrt{3}}`
- Biểu thức tính: `(delta_t_dd)/(sqrt(3))` · đơn vị kết quả: `°C`
- Định nghĩa biến: `delta_t_dd` [°C] Độ đồng đều nhiệt độ của tủ vi khí hậu tại mỗi điểm nhiệt độ kiểm tra
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKD_1.061_2021_ND_V2` (1 công thức)

#### F001 · Sai số áp suất chỉnh đặt van an toàn
- Mở trên giao diện: `#cong-thuc/QTKD_1.061_2021_ND_V2/eba5b23131226b500f7e841aa494c3be`
- Công thức trích nguyên văn: `\Delta P_{cd} = P_{m} - P_{cd}`
- Biểu thức tính: `p_m-p_cd` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `p_cd` [Pa] Áp suất chỉnh đặt; `p_m` [Pa] Áp suất mở van
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKD_1.071_2022_FINAL` (10 công thức)

#### F001 · F001 — Thời gian quay tự do ở nhiệt độ tiêu chuẩn
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/1a277b2119ffce0d74536b407161599f`
- Công thức trích nguyên văn: `τ=τ_{t}\frac{η_{t}}{η}`
- Biểu thức tính: `tau_t*(eta_t)/(eta)` · đơn vị kết quả: `s`
- Định nghĩa biến: `eta` [Pa.s] Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn; `eta_t` [Pa.s] Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ t; `tau_t` [s] Thời gian quay tự do ở nhiệt độ t
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F002 · Hiệu chỉnh thời gian quay tự do pít tông H3000
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/3e756cf326c55fa2c47ddc07faa4942d`
- Công thức trích nguyên văn: `\tau = \tau_{t} \times \frac{\eta_{t}}{\eta}`
- Biểu thức tính: `tau_t*(eta_t)/(eta)` · đơn vị kết quả: `s`
- Định nghĩa biến: `eta` [Pa.s] Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn; `eta_t` [Pa.s] Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ t; `tau_t` [s] Thời gian quay tự do ở nhiệt độ t
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F007 · F007 — Trường hợp chênh lệch nhiệt độ pít tông so với nhiệt độ tiêu chuẩn lớn hơn 2 °C thì tốc độ hạ của pít tông tính như sau
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/e3ca94f33d75cff0a6be01e21eaf9a86`
- Công thức trích nguyên văn: `V=V_{t}\frac{η_{t}}{η}`
- Biểu thức tính: `v_t*(eta_t)/(eta)` · đơn vị kết quả: `mm/min`
- Định nghĩa biến: `eta` [Pa.s] Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn; `eta_t` [Pa.s] Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ t; `v_t` [mm/min] Tốc độ hạ của pít tông ở nhiệt độ t
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F008 · Hiệu chỉnh tốc độ hạ pít tông H3000
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/62580bd9d9ebbeffcd1fddb0bfbb7d3d`
- Công thức trích nguyên văn: `V = V_{t} \times \frac{\eta_{t}}{\eta}`
- Biểu thức tính: `v_t*(eta_t)/(eta)` · đơn vị kết quả: `mm/min`
- Định nghĩa biến: `eta` [Pa.s] Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn; `eta_t` [Pa.s] Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ t; `v_t` [mm/min] Tốc độ hạ của pít tông ở nhiệt độ t
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F013 · F013 — Sai số đo
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/8eeee80d2a6717853d1b7f2856a39cc8`
- Công thức trích nguyên văn: `\Delta = \frac{\Delta_{1} + \Delta_{2}}{2}`
- Biểu thức tính: `(delta_1+delta_2)/(2)` · đơn vị kết quả: `bar`
- Định nghĩa biến: `delta_1` [bar] Lần lượt là sai số đo của lần đo thứ nhất và thứ hai; `delta_2` [bar] Lần lượt là sai số đo của lần đo thứ nhất và thứ hai
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F014 · F014 — Lần lượt là sai số đo của lần đo thứ nhất và thứ hai
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/ccb65bc75ff60b9b764e556de4be7070`
- Công thức trích nguyên văn: `\Delta_{1} = P - P_{c1}`
- Biểu thức tính: `p-p_c1` · đơn vị kết quả: `bar`
- Định nghĩa biến: `p` [bar] Giá trị áp suất danh nghĩa tạo bởi H3000 tương ứng với giá trị gia tốc trọng trường tại nơi đo; `p_c1` [bar] Lần lượt là giá trị chỉ thị trên AKC tại lần đo thứ nhất và thứ hai
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F015 · F015 — Lần lượt là sai số đo của lần đo thứ nhất và thứ hai
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/af3da23fe5917c641aebbb5d44f28e34`
- Công thức trích nguyên văn: `\Delta_{2} = P - P_{c2}`
- Biểu thức tính: `p-p_c2` · đơn vị kết quả: `bar`
- Định nghĩa biến: `p` [bar] Giá trị áp suất danh nghĩa tạo bởi H3000 tương ứng với giá trị gia tốc trọng trường tại nơi đo; `p_c2` [bar] Lần lượt là giá trị chỉ thị trên AKC tại lần đo thứ nhất và thứ hai
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F024 · F024 — Giá trị áp suất danh nghĩa tạo bởi H3000 tương ứng với giá trị gia tốc trọng trường tại nơi đo
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/d00c375023e030aebebdd6415137f9fc`
- Công thức trích nguyên văn: `P = P_{0}`
- Biểu thức tính: `p_0` · đơn vị kết quả: `bar`
- Định nghĩa biến: `p_0` [bar] Giá trị tổng áp suất khắc độ trên đĩa cân gốc và các quả cân tại điểm kiểm tra
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F027 · Hiệu chỉnh áp suất theo gia tốc trọng trường H3000
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/53bf488042b7765f37cd6b24f26d513f`
- Công thức trích nguyên văn: `P = P_{0} \times \frac{g_{d}}{g_{0}}`
- Biểu thức tính: `p_0*(g_d)/(g_0)` · đơn vị kết quả: `bar`
- Định nghĩa biến: `g_0` [m/s2] Gia tốc trọng trường được sử dụng để khắc độ quả cân áp suất; `g_d` [m/s2] Gia tốc trọng trường tại nơi đo; `p_0` [bar] Giá trị tổng áp suất khắc độ trên đĩa cân gốc và các quả cân tại điểm kiểm tra
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F033 · F033 — Sai số tương đối
- Mở trên giao diện: `#cong-thuc/QTKD_1.071_2022_FINAL/9f39ff8518ba2523f0f1f6452d3630df`
- Công thức trích nguyên văn: `\delta = \frac{\Delta}{P} \times 100`
- Biểu thức tính: `(delta)/(p)*100` · đơn vị kết quả: `%`
- Định nghĩa biến: `delta` [bar] Sai số đo; `p` [bar] Giá trị áp suất danh nghĩa tạo bởi H3000 tương ứng với giá trị gia tốc trọng trường tại nơi đo
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKD_1.159_2021_ND_FINAL` (4 công thức)

#### F001 · F001 — Thời gian quay tự do ở nhiệt độ tiêu chuẩn
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/c9444c53b06fb25bc31e67ad971e5e98`
- Công thức trích nguyên văn: `\tau = \tau_{t}\frac{\eta_{t}}{\eta}`
- Biểu thức tính: `tau_t*(eta_t)/(eta)` · đơn vị kết quả: `s`
- Định nghĩa biến: `eta` [cSt] Độ nhớt động của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn; `eta_t` [cSt] Độ nhớt động của môi trường truyền áp suất ở nhiệt độ t; `tau_t` [s] Thời gian quay tự do ở nhiệt độ t
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F006 · F006 — Tốc độ hạ của píttông ở nhiệt độ tiêu chuẩn
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/146f1fc372a53fd437222ff1dd3f4a61`
- Công thức trích nguyên văn: `V = V_{t}\frac{\eta_{t}}{\eta}`
- Biểu thức tính: `v_t*(eta_t)/(eta)` · đơn vị kết quả: `mm/min`
- Định nghĩa biến: `eta` [cSt] Độ nhớt động của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn; `eta_t` [cSt] Độ nhớt động của môi trường truyền áp suất ở nhiệt độ t; `v_t` [mm/min] Tốc độ hạ của píttông ở nhiệt độ t
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F031 · Áp suất tuyệt đối tại đáy pít tông — QTKĐ 1.159
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/665501716719a851aff249e3d2993ad7`
- Công thức trích nguyên văn: `P_{abs} = P_{s,i} + \mu`
- Biểu thức tính: `p_s_i+mu` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `mu` [Pa] Áp suất dư trong buồng chân không tuyệt đối; `p_s_i` [Pa] Áp suất chuẩn trong chế độ đo áp suất tương đối tại điểm kiểm tra thứ i ứng với điểm mốc cơ sở áp suất của áp kế píttông chuẩn
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F047 · F047 — Đặt
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/6ab34338cd02179cd37532fe3b4b5de0`
- Công thức trích nguyên văn: `X_{i} = P_{s,i}`
- Biểu thức tính: `p_s_i` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `p_s_i` [Pa] Áp suất chuẩn trong chế độ đo áp suất tương đối tại điểm kiểm tra thứ i ứng với điểm mốc cơ sở áp suất của áp kế píttông chuẩn
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKD_1.160_2021_ND_FINAL` (2 công thức)

#### F001 · Bù áp suất do chênh cao cột chất lỏng — QTKĐ 1.160
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/4cef2516cae3c2a3e03ec7d072162aca`
- Công thức trích nguyên văn: `\Delta P_{0}=ρ×g×h (1)`
- Biểu thức tính: `rho*g*h` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `g` [m/s2] Giá trị gia tốc tại nơi kiểm định; `h` [m] Chênh lệch chiều cao giữa hai điểm mốc cơ sở của AKKĐ và chuẩn; `rho` [kg/m3] Khối lượng riêng của môi trường truyền áp suất
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Sai số của áp kế ΔP được xác định theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/c3030b092f615b99045a3e0c9fb38516`
- Công thức trích nguyên văn: `\Delta P=\left\| \frac{\sum_{i=1}^{n}{P_{k,i}}}{n}-P_{C} \right\|+U_{c} (4)`
- Biểu thức tính: `abs(mean(p_k)-p_c)+u_c` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `p_c` [Pa] Giá trị áp suất đọc được trên chuẩn; `p_k` [Pa] Giá trị áp suất đọc được trên áp kế cần kiểm định tại loạt đo thứ i; `u_c` [Pa] Độ không đảm bảo đo mở rộng (được đánh giá theo hướng dẫn tại Phụ lục D)
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.005_2013` (3 công thức)

#### F001 · F001 — Giá trị trung bình số đọc nhiệt độ trên nhiệt ẩm kế cần kiểm
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.005_2013/393b3070508038d9a6288500422ba6a1`
- Công thức trích nguyên văn: `\overline{t}_{k} = \frac{\sum_{i = 1}^{5}t_{i}}{5}`
- Biểu thức tính: `mean(t)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t` [°C] Số đọc của lần đo thứ i (i = 1 ÷ 5)
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F006 · F006 — Giá trị trung bình số đọc độ ẩm trên nhiệt ẩm kế cần kiểm
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.005_2013/a53a02e04f91cda7d96ede4f3ff5f57b`
- Công thức trích nguyên văn: `\overline{H}_{k} = \frac{\sum_{i = 1}^{5}H_{i}}{5}`
- Biểu thức tính: `mean(h)` · đơn vị kết quả: `%RH`
- Định nghĩa biến: `h` [%RH] Số đọc của lần đo thứ i (i = 1 ÷ 5)
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F009 · F009 — Sai số độ ẩm tại mỗi điểm kiểm tra
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.005_2013/236b3c95ae3dbfbf15931f1ddc680b29`
- Công thức trích nguyên văn: `\Delta_{H} = \overline{H_{k}} - H_{ref}`
- Biểu thức tính: `h_k_tb-h_ref` · đơn vị kết quả: `%RH`
- Định nghĩa biến: `h_k_tb` [%RH] Giá trị trung bình số đọc độ ẩm trên nhiệt ẩm kế cần kiểm; `h_ref` [%RH] Giá trị độ ẩm thiết lập trên chuẩn nhiệt độ - độ ẩm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.017_2014` (3 công thức)

#### F001 · F001 — Sai số đo nhiệt độ tại mỗi điểm kiểm tra được xác định như sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.017_2014/a30ae3cfc410404cfb2aba8b6414a138`
- Công thức trích nguyên văn: `\Delta t_{tg}=t_{ktg}-t_{c}`
- Biểu thức tính: `t_ktg-t_c` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c` [°C] Giá trị nhiệt độ thiết lập trên chuẩn; `t_ktg` [°C] Giá trị số đọc trên thiết bị cần kiểm theo chiều tăng và giảm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F002 · F002 — 5 Tiến hành kiểm định > 5.3 Kiểm tra đo lường
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.017_2014/acc1bb621d6e236e15e228dbc623819d`
- Công thức trích nguyên văn: `\Delta t_{g}=t_{kg}-t_{c}`
- Biểu thức tính: `t_kg-t_c` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c` [°C] Giá trị nhiệt độ thiết lập trên chuẩn; `t_kg` [°C] Giá trị số đọc trên thiết bị cần kiểm theo chiều tăng và giảm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F003 · F003 — 5 Tiến hành kiểm định > 5.3 Kiểm tra đo lường
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.017_2014/37a8af311c51f47bf4d5ed3c01cfd426`
- Công thức trích nguyên văn: `\Delta t_{hs}=t_{kg}-t_{ktg}`
- Biểu thức tính: `t_kg-t_ktg` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_kg` [°C] Giá trị số đọc trên thiết bị cần kiểm theo chiều tăng và giảm; `t_ktg` [°C] Giá trị số đọc trên thiết bị cần kiểm theo chiều tăng và giảm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.018_2014` (3 công thức)

#### F004 · F004 — Xác định giá trị trung bình số đọc nhiệt độ chuẩn theo biểu thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.018_2014/307c8220f87e0d17b04d653177950a77`
- Công thức trích nguyên văn: `\overline{t_{c}}= \frac{\sum_{i=5}^{n}{t_{ci}}}{n}`
- Biểu thức tính: `mean(t_c)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c` [°C] Số đọc nhiệt độ của chuẩn tại lần đo thứ i (i= $\overline{1,n}$ )
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F006 · F006 — Xác định giá trị trung bình số đọc nhiệt độ hoặc điện trở của nhiệt kế cần kiểm theo biểu thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.018_2014/6591488b17bc46d2a46709ec4c49550f`
- Công thức trích nguyên văn: `\overline{t_{k}}= \frac{\sum_{i=5}^{n}{t_{ki}}}{n}`
- Biểu thức tính: `mean(t_k)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_k` [°C] Số đọc nhiệt độ của nhiệt kế cần kiểm tại lần đo thứ i (i= $\overline{1,n}$ )
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F010 · F010 — Sai số đo nhiệt độ tại mỗi điểm kiểm tra được xác định như sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.018_2014/782337ed5421b25185834a9fa2785259`
- Công thức trích nguyên văn: `\Delta t=\overline{t_{k}}-\overline{t_{c}}`
- Biểu thức tính: `t_k_tb-t_c_tb` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c_tb` [°C] Giá trị trung bình số đọc nhiệt độ chuẩn; `t_k_tb` [°C] Giá trị trung bình số đọc nhiệt độ hoặc điện trở của nhiệt kế cần kiểm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.021_2014` (3 công thức)

#### F003 · F003 — Xác định giá trị trung bình số đọc nhiệt độ chuẩn theo biểu thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.021_2014/8a27a87514ce0c1c335510e6c998e091`
- Công thức trích nguyên văn: `\overline{t_{c}}= \frac{\sum_{i=5}^{n}{t_{ci}}}{n}`
- Biểu thức tính: `mean(t_c)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c` [°C] Số đọc nhiệt độ của chuẩn tại lần đo thứ i (i = )
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Giá trị trung bình số đọc nhiệt độ (trường hợp dùng bộ chỉ thị nhiệt độ hiện số chuẩn) hoặc sức nhiệt điện động của nhiệt kế cần kiểm
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.021_2014/192014fe661742c8f80bd32d0a07129a`
- Công thức trích nguyên văn: `\overline{t_{k}}= \frac{\sum_{i=5}^{n}{t_{ki}}}{n}`
- Biểu thức tính: `mean(t_k)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_k` [°C] Số đọc nhiệt độ của nhiệt kế cần kiểm tại lần đo thứ i (i = )
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F006 · F006 — Sai số đo nhiệt độ tại mỗi điểm kiểm tra được xác định như sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.021_2014/1a3132485f235f31e186a994223e660c`
- Công thức trích nguyên văn: `\Delta t=\overline{t_{k}}-\overline{t_{c}}`
- Biểu thức tính: `t_k_tb-t_c_tb` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c_tb` [°C] Giá trị trung bình số đọc nhiệt độ chuẩn; `t_k_tb` [°C] Giá trị trung bình số đọc nhiệt độ (trường hợp dùng bộ chỉ thị nhiệt độ hiện số chuẩn) hoặc sức nhiệt điện động của nhiệt kế cần kiểm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.037_2021` (1 công thức)

#### F004 · F004 — Độ giảm áp suất được xác định theo biểu thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.037_2021/add7585c963b603170506587f9b258d1`
- Công thức trích nguyên văn: `ϑ=P_{c}-P_{kt}`
- Biểu thức tính: `p_c-p_kt` · đơn vị kết quả: `bar`
- Định nghĩa biến: `p_c` [bar] Giá trị áp suất đọc trên áp kế chuẩn; `p_kt` [bar] Giá trị áp suất kiểm tra
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.044_2015` (2 công thức)

#### F002 · F002 — Tốc độ quay trung bình của takhomet cần kiểm xác định theo biểu thức
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.044_2015/3b0538598fee0ab83f5e9530ceaf2e24`
- Công thức trích nguyên văn: `\overline{v_{k}}=\frac{\sum_{i=1}^{n}{v_{i}}}{n}`
- Biểu thức tính: `mean(v)` · đơn vị kết quả: `r/min`
- Định nghĩa biến: `v` [r/min] Giá trị tốc độ vòng quay trên kiểm lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Sai số đo tốc độ được xác định như sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.044_2015/f0c88c705aacb8e43765cb5604e5f065`
- Công thức trích nguyên văn: `\Delta=\overline{v_{k}}-v_{c}`
- Biểu thức tính: `v_k_tb-v_c` · đơn vị kết quả: `r/min`
- Định nghĩa biến: `v_c` [r/min] Giá trị tốc độ chuẩn; `v_k_tb` [r/min] Tốc độ quay trung bình của takhomet cần kiểm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.062_2016` (2 công thức)

#### F002 · F002 — Ghi kết quả vào biên bản ở phụ lục A và tính sai số chỉ thị thể tích EFD tại lưu lượng lớn nhất theo công thức
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.062_2016/a7e4fbb75df3a942efc2395d74b2ea85`
- Công thức trích nguyên văn: `E_{FD}=100×(V_{FD}-V_{REF})/V_{REF}`
- Biểu thức tính: `100*(v_fd-v_ref)/v_ref` · đơn vị kết quả: `%`
- Định nghĩa biến: `v_fd` [L] Thể tích hiển thị tại cột đo xăng dầu; `v_ref` [L] Thể tích đọc trên bình chuẩn
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Tính sai số E của lần cấp phát này theo công thức
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.062_2016/3230a6290d1a56c24c9baf53b35ad99b`
- Công thức trích nguyên văn: `E=V_{FD}-V_{REF}`
- Biểu thức tính: `v_fd-v_ref` · đơn vị kết quả: `L`
- Định nghĩa biến: `v_fd` [L] Thể tích hiển thị tại cột đo xăng dầu; `v_ref` [L] Thể tích đọc trên bình chuẩn
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.085_2017` (1 công thức)

#### F002 · F002 — Sai số của phương tiện đo tại vạch dấu kiểm tra khi kiểm định bằng phương pháp dung tích được tính theo công thức
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.085_2017/7841708307f6f305bfc5d8b3b07ccfc3`
- Công thức trích nguyên văn: `\Delta = V_{n}-V`
- Biểu thức tính: `v_n-v` · đơn vị kết quả: `cm3`
- Định nghĩa biến: `v` [cm3] Dung tích thực quy ước của phương tiện đo tại vạch dấu kiểm tra; `v_n` [cm3] Dung tích danh định của phương tiện đo tại vạch dấu kiểm tra
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.092_2017` (3 công thức)

#### F001 · F001 — Giá trị trung bình số đọc nhiệt độ của nhiệt kế chuẩn
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.092_2017/2cb6c492455b704f18d9335d0fbeac26`
- Công thức trích nguyên văn: `\overline{t}_{c} = \frac{\sum_{i = 1}^{n}t_{ci}}{n}`
- Biểu thức tính: `mean(t_c)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c` [°C] Số đọc của lần đo thứ i của nhiệt kế chuẩn (i= $\overline{1,n}$ )
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F005 · F005 — Sai lệch bình phương trung bình nhiệt độ tái lập được xác định theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.092_2017/42581ea879ca9fd3875b04154c3a6d20`
- Công thức trích nguyên văn: `S\left( \Delta \right)= \sqrt{\frac{\sum_{i=1}^{n}{\Delta_{i}^{2}}}{n-1 }}`
- Biểu thức tính: `rss(delta)/sqrt(n-1)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `delta` [°C] Sai lệch giữa giá trị nhiệt độ đo lần thứ i và giá trị trung bình; `n` [1] Số lần đọc
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F007 · F007 — 5 Tiến hành kiểm định > 5.3 Kiểm tra đo lường
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.092_2017/d945506327a264898598fbf245b87740`
- Công thức trích nguyên văn: `\Delta = \left( t_{ci}- \overline{t_{c}} \right)`
- Biểu thức tính: `(t_ci-t_c_tb)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c_tb` [°C] Giá trị trung bình số đọc nhiệt độ của nhiệt kế chuẩn; `t_ci` [°C] Số đọc của lần đo thứ i của nhiệt kế chuẩn (i= $\overline{1,n}$ )
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.106_2018` (4 công thức)

#### F006 · F006 — Giá trị trung bình số đọc nhiệt độ của nhiệt kế chuẩn được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.106_2018/a2d7b106eaf47a1b255f9ae49a423652`
- Công thức trích nguyên văn: `\overline{t}_{c}= \frac{\sum_{i=1}^{3}{t_{ci}}}{3}`
- Biểu thức tính: `mean(t_c)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c` [°C] Số đọc của lần đo thứ i của nhiệt kế chuẩn ( $ i=\overline{1,3} $ )
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F011 · F011 — Giá trị trung bình số đọc nhiệt độ của nhiệt kế cần kiểm định được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.106_2018/c82ec8ae5a346afb5834de569de75af8`
- Công thức trích nguyên văn: `\overline{t}_{k}= \frac{\sum_{i=1}^{3}{t_{ki}}}{3}`
- Biểu thức tính: `mean(t_k)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_k` [°C] Số đọc của lần đo thứ i của nhiệt kế cần kiểm định ( $ i=\overline{1,3} $ )
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F016 · F016 — Tính số hiệu chính phần cột chất lỏng lộ ra ngoài theo công thức
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.106_2018/f5207e5060ddf5f01fb13fda5914a2e1`
- Công thức trích nguyên văn: `\Delta t_{k}=k_{bk}m\left( \overline{t}_{1}-\overline{t}_{2} \right)`
- Biểu thức tính: `k_bk*m*(t_1_tb-t_2_tb)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `k_bk` [1/°C] Hệ số dãn nở biểu kiến của chất lỏng so với thủy tinh; `m` [°C] Số độ chia tương ứng với chiều dài phần cột chất lỏng lộ ra ngoài bao gồm cả phần ước tính nằm trên mức nhúng quy định; `t_1_tb` [°C] Nhiệt độ trung bình của cột chất lỏng lộ ra ngoài ghi trên thân nhiệt kế; `t_2_tb` [°C] Nhiệt độ trung bình của của cột chất lỏng lộ ra ngoài đo được bằng nhiệt kế phụ trong quá trình kiểm định
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F021 · F021 — Sai số tại các điểm nhiệt độ kiểm tra
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.106_2018/b772ac010600c4bf2450f4625656a789`
- Công thức trích nguyên văn: `\Delta t = (\overline{t_{k}} + \Delta t_{k}) - (\overline{t_{c}} + \Delta t_{c})`
- Biểu thức tính: `(t_k_tb+delta_t_k)-(t_c_tb+delta_t_c)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `delta_t_c` [°C] Số hiệu chính số đọc của chuẩn cho trong giấy chứng nhận hiệu chuẩn của chuẩn; `delta_t_k` [°C] Số hiệu chính; `t_c_tb` [°C] Giá trị trung bình số đọc nhiệt độ của nhiệt kế chuẩn; `t_k_tb` [°C] Giá trị trung bình số đọc nhiệt độ của nhiệt kế cần kiểm định
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.107_2018` (2 công thức)

#### F001 · F001 — Sai số của mỗi phép đo được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.107_2018/f798c15aa0b33fd5808e7dea840c8a6a`
- Công thức trích nguyên văn: `\Delta=C_{PT\text{Đ}}-C_{ch}`
- Biểu thức tính: `c_ptd-c_ch` · đơn vị kết quả: `pH`
- Định nghĩa biến: `c_ch` [pH] Giá trị pH được chứng nhận của dung dịch chuẩn; `c_ptd` [pH] Giá trị đọc của phương tiện đo
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Giá trị đo trung bình theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.107_2018/c420dcd8292c533d649f30b27f2d7aa1`
- Công thức trích nguyên văn: `\overline{Y}=\frac{\sum_{i=1}^{N}{Y_{i}}}{N}`
- Biểu thức tính: `mean(y)` · đơn vị kết quả: `pH`
- Định nghĩa biến: `y` [pH] Giá trị đo thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.133_2020` (2 công thức)

#### F001 · F001 — Sai số tại điểm nhiệt độ kiểm tra theo chiều tăng hoặc giảm được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.133_2020/8d841b4292405e66206094e0b815c1d1`
- Công thức trích nguyên văn: `\Delta_{tg/g}=t_{k, tg/g}-(t_{ch}+δ_{ch})`
- Biểu thức tính: `t_k_tgg-(t_ch+delta_ch)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `delta_ch` [°C] Số hiệu chính của chuẩn nếu có; `t_ch` [°C] Giá trị nhiệt độ đọc trên chuẩn; `t_k_tgg` [°C] Giá trị nhiệt độ đọc trên nhiệt kế cần kiểm theo chiều tăng hoặc giảm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F002 · F002 — Độ hồi sai tại điểm nhiệt độ kiểm tra được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.133_2020/ebc5036f88961eadb3f6635edb39ecd5`
- Công thức trích nguyên văn: `\Delta_{hs}=t_{k, g}-t_{k,tg}`
- Biểu thức tính: `t_k_g-t_k_tg` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_k_g` [°C] Giá trị nhiệt độ đọc trên nhiệt kế cần kiểm theo chiều giảm; `t_k_tg` [°C] Giá trị nhiệt độ đọc trên nhiệt kế cần kiểm theo chiều tăng
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.139_2020` (2 công thức)

#### F002 · F002 — Áp suất thủy tĩnh
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.139_2020/891178088774684a057f581b03d11ab5`
- Công thức trích nguyên văn: `\Delta P_{CL} = \rho \times g \times h`
- Biểu thức tính: `rho*g*h` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `g` [m/s2] Gia tốc trọng trường tại nơi kiểm định; `h` [m] Chênh lệch chiều cao cột chất lỏng; `rho` [kg/m3] Khối lượng riêng của chất lỏng
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F010 · F010 — Độ hồi sai của áp kế
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.139_2020/cae3dd76e0842f4dc7b4e4170092bc31`
- Công thức trích nguyên văn: `\Delta P_{hs} = P_{g} - P_{t}`
- Biểu thức tính: `p_g-p_t` · đơn vị kết quả: `kPa`
- Định nghĩa biến: `p_g` [kPa] Giá trị áp suất đọc được trên áp kế cần kiểm định theo chiều giảm; `p_t` [kPa] Giá trị áp suất đọc được trên áp kế cần kiểm định theo chiều tăng
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.140_2020` (3 công thức)

#### F001 · F001 — Sai số cơ bản của áp kế đo chênh áp theo chiều tăng
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.140_2020/22309d8fe1dfd5220a7f5e3a0de126fb`
- Công thức trích nguyên văn: `\Delta P_{t} = P_{t} - P_{c}`
- Biểu thức tính: `p_t-p_c` · đơn vị kết quả: `mbar`
- Định nghĩa biến: `p_c` [mbar] Giá trị áp suất đọc trên chuẩn; `p_t` [mbar] Giá trị áp suất đọc được trên áp kế đo chênh áp cần kiểm định theo chiều tăng
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F002 · F002 — Sai số cơ bản của áp kế đo chênh áp theo chiều giảm
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.140_2020/d8b9114960747f80399f4c88f02d3824`
- Công thức trích nguyên văn: `\Delta P_{g} = P_{g} - P_{c}`
- Biểu thức tính: `p_g-p_c` · đơn vị kết quả: `mbar`
- Định nghĩa biến: `p_c` [mbar] Giá trị áp suất đọc trên chuẩn; `p_g` [mbar] Giá trị áp suất đọc được trên áp kế đo chênh áp cần kiểm định theo chiều giảm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F005 · F005 — Độ hồi sai của áp kế đo chênh áp cần kiểm định
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.140_2020/6f69fe2c7974a1b3dcdea41cd5c5c0a0`
- Công thức trích nguyên văn: `\Delta P_{hs} = P_{g} - P_{t}`
- Biểu thức tính: `p_g-p_t` · đơn vị kết quả: `mbar`
- Định nghĩa biến: `p_g` [mbar] Giá trị áp suất đọc được trên áp kế đo chênh áp cần kiểm định theo chiều giảm; `p_t` [mbar] Giá trị áp suất đọc được trên áp kế đo chênh áp cần kiểm định theo chiều tăng
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.141_2020` (1 công thức)

#### F002 · F002 — Xác định sai số tại mỗi điểm lưu lượng kiểm định được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.141_2020/5face8a8b16a60e519adf3c1c8f1f5d2`
- Công thức trích nguyên văn: `δ=\frac{L_{bk}-(L_{ch}+∂)}{L_{ch}}×100 (1)`
- Biểu thức tính: `(l_bk-(l_ch+partial))/(l_ch)*100` · đơn vị kết quả: `%`
- Định nghĩa biến: `l_bk` [L/min] Lưu lượng đo của thiết bị ΠКУ-M; `l_ch` [L/min] Lưu lượng đo được trên chuẩn; `partial` [L/min] Số hiệu chính của chuẩn tại điểm kiểm tra (nếu có)
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.158_2021` (4 công thức)

#### F001 · F001 — Giá trị nhiệt độ chuẩn trung bình theo chiều tăng hoặc giảm
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.158_2021/9e48a75225ce6da63c2a59df10a25b1f`
- Công thức trích nguyên văn: `\overline{t_{ch(tg/g)}} = \frac{\sum_{i = 1}^{n}t_{ch(tg/g),i}}{n}`
- Biểu thức tính: `mean(t_chtgg)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_chtgg` [°C] Giá trị nhiệt độ đọc trên chuẩn theo chiều tăng hoặc giảm tại lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F003 · F003 — Giá trị nhiệt độ trung bình đọc trên ĐNĐHS theo chiều tăng hoặc giảm
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.158_2021/b44b2f54d9552c26aafe78be4541b716`
- Công thức trích nguyên văn: `\overline{t_{k(tg/g)}} = \frac{\sum_{i = 1}^{n}t_{k(tg/g),i}}{n}`
- Biểu thức tính: `mean(t_ktgg)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_ktgg` [°C] Giá trị nhiệt độ đọc trên ĐNĐHS theo chiều tăng hoặc giảm tại lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F005 · F005 — Sai số tại điểm nhiệt độ kiểm tra theo chiều tăng hoặc giảm
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.158_2021/8e448486fe4cd406b74a0b820dad80cd`
- Công thức trích nguyên văn: `\Delta_{tg/g} = \overline{t_{k(tg/g)}} - (\overline{t_{ch(tg/g)}} + \delta_{ch})`
- Biểu thức tính: `t_ktgg_tb-(t_chtgg_tb+delta_ch)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `delta_ch` [°C] Số hiệu chính của chuẩn (nếu có); `t_chtgg_tb` [°C] Giá trị nhiệt độ chuẩn trung bình theo chiều tăng hoặc giảm; `t_ktgg_tb` [°C] Giá trị nhiệt độ trung bình đọc trên ĐNĐHS theo chiều tăng hoặc giảm
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F006 · F006 — Độ hồi sai tại điểm nhiệt độ kiểm tra
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.158_2021/f24559e0016f3b2f71ddb130fe95d65f`
- Công thức trích nguyên văn: `\Delta_{hs} = \overline{t_{k(g)}} - \overline{t_{k(tg)}}`
- Biểu thức tính: `t_kg_tb-t_ktg_tb` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_kg_tb` [°C] Giá trị nhiệt độ đọc trên nhiệt kế cần kiểm theo chiều giảm; `t_ktg_tb` [°C] Giá trị nhiệt độ đọc trên nhiệt kế cần kiểm theo chiều tăng
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.197_2024` (4 công thức)

#### F001 · F001 — Giá trị nhiệt độ trung bình của các lần đọc trên nhiệt kế chuẩn được tính theo công thức (1)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.197_2024/d2f27b8827bb231bb756836e83249f13`
- Công thức trích nguyên văn: `\overline{T}_{c}=\frac{1}{n}\sum_{i=1}^{n}{T_{ci}}`
- Biểu thức tính: `mean(t_c)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c` [°C] Giá trị nhiệt độ đọc trên nhiệt kế chuẩn ở lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Giá trị nhiệt độ trung bình của các lần đọc trên Lò nhiệt độ TCH-1200 được tính theo công thức (2)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.197_2024/d95455e059c514768c66f5d253e46810`
- Công thức trích nguyên văn: `\overline{T}_{k}=\frac{1}{n}\sum_{i=1}^{n}{T_{ki}}`
- Biểu thức tính: `mean(t_k)` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_k` [°C] Giá trị nhiệt độ đọc trên lò nhiệt độ TCH-1200 ở lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F007 · F007 — Xác định sai số tại mỗi điểm kiểm tra được tính theo công thức (3)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.197_2024/63afa2218cd604162c73caff009192b7`
- Công thức trích nguyên văn: `\Delta T=\overline{T}_{k}-\overline{T}_{c}`
- Biểu thức tính: `t_k_tb-t_c_tb` · đơn vị kết quả: `°C`
- Định nghĩa biến: `t_c_tb` [°C] Giá trị nhiệt độ trung bình đọc trên nhiệt kế chuẩn; `t_k_tb` [°C] Giá trị nhiệt độ trung bình đọc trên lò nhiệt độ THC-1200
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F012 · F012 — Độ ổn định nhiệt độ tại mỗi điểm kiểm tra được xác định theo công thức (5)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.197_2024/150d4148d3f8b20ea5c5d2134148b738`
- Công thức trích nguyên văn: `δ=2×S_{c}`
- Biểu thức tính: `2*s_c` · đơn vị kết quả: `°C`
- Định nghĩa biến: `s_c` [°C] Độ lệch chuẩn của số đọc giá trị nhiệt độ trên nhiệt kế chuẩn tại điểm kiểm tra
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.205_2024` (3 công thức)

#### F001 · F001 — Giá trị lưu lượng trung bình của các lần đọc trên hệ thống chuẩn lưu lượng được tính theo công thức (1)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.205_2024/c8bbb764ad506b5c401b5c0ad0ff79f6`
- Công thức trích nguyên văn: `\overline{f}_{c}=\frac{1}{n}\sum_{i=1}^{n}{f_{ci}}`
- Biểu thức tính: `mean(f_c)` · đơn vị kết quả: `L/h`
- Định nghĩa biến: `f_c` [L/h] Giá trị lưu lượng đọc trên hệ thống chuẩn lưu lượng ở lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Giá trị lưu lượng trung bình của các lần đọc trên Thiết bị FC9531 được tính theo công thức (2)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.205_2024/e0e35443b0f619f30dcfa7ed4a914026`
- Công thức trích nguyên văn: `\overline{f}_{k}=\frac{1}{n}\sum_{i=1}^{n}{f_{ki}}`
- Biểu thức tính: `mean(f_k)` · đơn vị kết quả: `L/h`
- Định nghĩa biến: `f_k` [L/h] Giá trị lưu lượng đọc trên Thiết bị FC9531 ở lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F007 · F007 — Xác định sai số tại mỗi điểm kiểm tra được tính theo công thức (3)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.205_2024/f4679c0e1a732db5bde2f9c4d305bb10`
- Công thức trích nguyên văn: `\Delta=\overline{f}_{k}-\overline{f}_{c}`
- Biểu thức tính: `f_k_tb-f_c_tb` · đơn vị kết quả: `L/h`
- Định nghĩa biến: `f_c_tb` [L/h] Giá trị nhiệt độ trung bình đọc trên hệ thống chuẩn lưu lượng; `f_k_tb` [L/h] Giá trị lưu lượng trung bình đọc trên Thiết bị FC9531
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

### `QTKĐ_1.213_2025` (4 công thức)

#### F001 · F001 — Giá trị lưu lượng trung bình của các lần đọc trên thiết bị chuẩn lưu lượng được tính theo công thức (1)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.213_2025/ee1249d309cc1be4af8b66b22e08f481`
- Công thức trích nguyên văn: `\overline{f}_{c}=\frac{1}{n}\sum_{i=1}^{n}{f_{ci}}`
- Biểu thức tính: `mean(f_c)` · đơn vị kết quả: `L/min`
- Định nghĩa biến: `f_c` [L/min] Giá trị lưu lượng đọc trên thiết bị chuẩn lưu lượng ở lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F004 · F004 — Giá trị lưu lượng trung bình của các lần đọc trên Lưu lượng kế chất lỏng được tính theo công thức (2)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.213_2025/02acd4f03158206b941543a4a0895ca9`
- Công thức trích nguyên văn: `\overline{f}_{k}=\frac{1}{n}\sum_{i=1}^{n}{f_{ki}}`
- Biểu thức tính: `mean(f_k)` · đơn vị kết quả: `L/min`
- Định nghĩa biến: `f_k` [L/min] Giá trị lưu lượng đọc trên Lưu lượng kế chất lỏng ở lần đọc thứ i
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F007 · F007 — Xác định sai số đo lưu lượng tại mỗi điểm kiểm tra được tính theo công thức (3)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.213_2025/491e1d1ed547d122d29219e3357fee4f`
- Công thức trích nguyên văn: `\Delta=\overline{f}_{k}-\overline{f}_{c}`
- Biểu thức tính: `f_k_tb-f_c_tb` · đơn vị kết quả: `L/min`
- Định nghĩa biến: `f_c_tb` [L/min] Giá trị lưu lượng trung bình đọc trên thiết bị chuẩn lưu lượng; `f_k_tb` [L/min] Giá trị lưu lượng trung bình đọc trên Lưu lượng kế chất lỏng
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

#### F009 · F009 — Sai số đo lưu lượng tương đối tại mỗi điểm kiểm tra được tính theo công thức (4)
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.213_2025/efb967a516ea2056f929a1d72c5cab73`
- Công thức trích nguyên văn: `δ=\frac{\Delta}{\overline{f}_{c}} ×100`
- Biểu thức tính: `(delta)/(f_c_tb)*100` · đơn vị kết quả: `%`
- Định nghĩa biến: `delta` [L/min] Sai số đo lưu lượng tuyệt đối tại điểm kiểm tra; `f_c_tb` [L/min] Giá trị lưu lượng trung bình đọc trên thiết bị chuẩn lưu lượng
- Trạng thái kiểm máy: **đạt** — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.

## 2. Có biểu thức nhưng chưa đạt kiểm máy — chưa đủ căn cứ để đề nghị duyệt

Các trường hợp dưới đây không được đề nghị duyệt tự động. Owner chỉ nên sửa tay và duyệt nếu tìm thấy căn cứ rõ trong tài liệu gốc; KHÔNG nới luật M1–M6 (hằng số 60/500/0,01, đơn vị thiếu/sai, danh sách chặn).

### `2023._QTKD_1.190_2023_DPI_610_ND_24.01.24`

#### F003 · F003 — A là khối lượng riêng của không khí được tính theo công thức (3)
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/352670ae22294378c3186dca9a0cdb73`
- Công thức trích nguyên văn: `ρ_{a}=\frac{3,484 4×P_{at}-H×\left( 0,002 52×t-0,020 582 \right)}{1 000×\left( t+273,15 \right)} (3)`
- Biểu thức tính: `(3.4844*p_at-h*(0.00252*t-0.020582))/(1000*(t+273.15))` · đơn vị kết quả: `—`
- Định nghĩa biến: `h` [%] Độ ẩm tương đối của môi trường không khí; `p_at` [Pa] Áp suất khí quyển; `t` [°C] Nhiệt độ môi trường không khí
- Trạng thái kiểm máy: **trượt** — M3: đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.; M6: Trong danh sách chặn (nghi sai): Cả số hạng ẩm cũng bị chia 1000 (tử 3,484 4·Pat tính theo Pa): hiệu chính ẩm gần như mất, ρa lệch khoảng 0,5 %. Gợi ý tự động còn đọc "3,484 4" thành 3,484 × 4: nếu duyệt phải gõ tay 3.4844.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F006 · Chỉ thị dự đoán theo quan hệ tuyến tính — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/43406b322b60c8b8f20fbdf4c2b8f571`
- Công thức trích nguyên văn: `Y=a+b×X`
- Biểu thức tính: `a+b*x` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `a` [Pa] Hệ số chặn a; `b` [1] Hệ số góc b; `x` [Pa] Áp suất chuẩn X
- Trạng thái kiểm máy: **trượt** — M3: a: nhãn không lấy từ tài liệu; a: đơn vị không lấy từ tài liệu; b: nhãn không lấy từ tài liệu; b: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F007 · Trung bình các giá trị áp suất chuẩn — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/b45af260493987bc05101a8239046fb1`
- Công thức trích nguyên văn: `\overline{x}=\frac{\sum{x_{i}}}{n}`
- Biểu thức tính: `mean(readings)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `readings` [Pa] Các giá trị X_i
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: readings: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F008 · Trung bình chỉ thị áp kế kiểm — QTKĐ 1.190
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/812cde64c6cf44b1471262c0b858d0ca`
- Công thức trích nguyên văn: `\overline{y}=\frac{\sum{y_{i}}}{n}`
- Biểu thức tính: `mean(readings)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `readings` [Pa] Các giá trị Y_i
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: readings: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F009 · Hệ số góc hồi quy bình phương tối thiểu — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/8c5630e93f9c1ce6cd9d5b51a6d90a18`
- Công thức trích nguyên văn: `b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}}`
- Biểu thức tính: `slope(xs,ys)` · đơn vị kết quả: `1`
- Định nghĩa biến: `xs` [Pa] Các áp suất chuẩn X_i; `ys` [Pa] Các chỉ thị Y_i tương ứng
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: xs: đơn vị không lấy từ tài liệu; ys: nhãn không lấy từ tài liệu; ys: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F010 · Hệ số chặn hồi quy — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/4445e3b9710d3747b9c273d9c192bbb4`
- Công thức trích nguyên văn: `a=\overline{y}-b×\overline{x}`
- Biểu thức tính: `y_mean-b*x_mean` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `y_mean` [Pa] Trung bình Y; `b` [1] Hệ số góc b; `x_mean` [Pa] Trung bình X
- Trạng thái kiểm máy: **trượt** — M3: y_mean: nhãn không lấy từ tài liệu; y_mean: đơn vị không lấy từ tài liệu; b: nhãn không lấy từ tài liệu; b: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F016 · Độ không đảm bảo của áp suất chuẩn u_ch1 — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/0c2c6ef8fbdaf78b38e23ce8aac7c1ad`
- Công thức trích nguyên văn: `u_{ch1}=\frac{U_{ch1}}{k}`
- Biểu thức tính: `u/k` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `u` [Pa] U_ch1 từ chứng nhận; `k` [1] Hệ số phủ k theo chứng nhận
- Trạng thái kiểm máy: **trượt** — M3: u: đơn vị không lấy từ tài liệu; k: nhãn không lấy từ tài liệu; k: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F017 · Độ không đảm bảo phương tiện đo khí quyển u_amb — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/013775572d7c4ced12326ccae7b1018a`
- Công thức trích nguyên văn: `u_{amb}=\frac{U_{amb}}{k}`
- Biểu thức tính: `u/k` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `u` [Pa] U_amb từ chứng nhận; `k` [1] Hệ số phủ k theo chứng nhận
- Trạng thái kiểm máy: **trượt** — M3: u: đơn vị không lấy từ tài liệu; k: nhãn không lấy từ tài liệu; k: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F018 · Độ không đảm bảo do độ ổn định chuẩn — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/1b20226faeaefe07d5b9ba64ad559652`
- Công thức trích nguyên văn: `u_{stability}=\frac{driffvalue}{\sqrt{3}}`
- Biểu thức tính: `drift/sqrt(3)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `drift` [Pa] Độ trôi driffvalue từ thực nghiệm
- Trạng thái kiểm máy: **trượt** — M3: drift: nhãn không lấy từ tài liệu; drift: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F019 · Độ không đảm bảo liên hợp của tổ hợp chuẩn — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/200775b59ebc66c25126caf4023f0676`
- Công thức trích nguyên văn: `u_{ch}=\sqrt{u_{ch1}^{2}+u_{amb}^{2}+u_{stability}^{2}}`
- Biểu thức tính: `sqrt(u_ch1**2+u_amb**2+u_stability**2)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `u_ch1` [Pa] u_ch1; `u_amb` [Pa] u_amb; `u_stability` [Pa] u_stability
- Trạng thái kiểm máy: **trượt** — M3: u_ch1: đơn vị không lấy từ tài liệu; u_amb: đơn vị không lấy từ tài liệu; u_stability: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F020 · F020 — Được lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/183f3b7f59e369c5e0b574268cb0b713`
- Công thức trích nguyên văn: `u_{1}=a+b×p`
- Biểu thức tính: `a+b*p` · đơn vị kết quả: `—`
- Định nghĩa biến: `a` [Thiếu đơn vị] Khối lượng riêng của không khí được tính theo công thức (3):; `b` [Thiếu đơn vị] Giá trị của hệ số a, b được tìm bằng phương pháp bình phương cực tiểu; `p` [1/°C] Hệ số dãn nở nhiệt của pít tông chuẩn
- Trạng thái kiểm máy: **trượt** — M3: a: đơn vị "" ngoài bảng quy đổi; b: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F022 · Thành phần độ không đảm bảo do diện tích hiệu dụng u2 — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/03a815cdb6b5998bccd50b7ceda382d2`
- Công thức trích nguyên văn: `u_{2}=\frac{p}{A_{0,c}}×\frac{U_{A_{0,c}}}{k}`
- Biểu thức tính: `p/area*ua/k` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `p` [Pa] Áp suất p; `area` [m2] Diện tích hiệu dụng A_0,c; `ua` [m2] U_A0,c; `k` [1] Hệ số phủ k theo chứng nhận
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: p: đơn vị không lấy từ tài liệu; area: đơn vị không lấy từ tài liệu; ua: đơn vị không lấy từ tài liệu; k: nhãn không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F024 · Thành phần có dấu do hệ số giãn nở áp suất u3 — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/1fd853b2ccf3af4d1c5945f8839ec97c`
- Công thức trích nguyên văn: `u_{3}=-p^{2}×\frac{U_{λ_{c}}}{k}`
- Biểu thức tính: `-p**2*ulambda/k` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `p` [Pa] Áp suất p; `ulambda` [1/Pa] U_lambda,c; `k` [1] Hệ số phủ k theo chứng nhận
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: p: đơn vị không lấy từ tài liệu; ulambda: nhãn không lấy từ tài liệu; ulambda: đơn vị không lấy từ tài liệu; k: nhãn không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F026 · Thành phần độ không đảm bảo do khối lượng u4 — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/662dbd610983a57bd3e3a4a99e508b98`
- Công thức trích nguyên văn: `u_{4}=\frac{p}{M_{c}}×\frac{U_{M_{c}}}{k}`
- Biểu thức tính: `p/mass*um/k` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `p` [Pa] Áp suất p; `mass` [kg] Khối lượng M_c; `um` [kg] U_Mc; `k` [1] Hệ số phủ k theo chứng nhận
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: p: đơn vị không lấy từ tài liệu; mass: đơn vị không lấy từ tài liệu; um: nhãn không lấy từ tài liệu; um: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F027 · F027 — Nhiệt độ pít tông/xylanh được đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng 1 °C và độ không đảm bảo đo có thể được lấy bằng Ut = 2 °C
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/9c107e65422117230f77e9e5d9412b05`
- Công thức trích nguyên văn: `u_{5}=p×\left( α_{p,c}+α_{c,c} \right)×\frac{U_{t}}{\sqrt{2}}`
- Biểu thức tính: `p*(alpha_p_c+alpha_c_c)*(u_t)/(sqrt(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `alpha_c_c` [Thiếu đơn vị] Thiếu ý nghĩa; `alpha_p_c` [Thiếu đơn vị] Thiếu ý nghĩa; `p` [1/°C] Hệ số dãn nở nhiệt của pít tông chuẩn; `u_t` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: alpha_c_c: nhãn không lấy từ tài liệu; alpha_c_c: đơn vị "" ngoài bảng quy đổi; alpha_p_c: nhãn không lấy từ tài liệu; alpha_p_c: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F028 · F028 — Độ không đảm bảo đo của hệ số dãn nở nhiệt của pít tông/xylanh có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C, tính theo công thức
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/a4ab0aaa746545a459e3471336db4825`
- Công thức trích nguyên văn: `u_{6}=p_{c}×\left( α_{p,c}+α_{c,c} \right)×\frac{\Delta}{2}`
- Biểu thức tính: `p_c*(alpha_p_c+alpha_c_c)*(delta)/(2)` · đơn vị kết quả: `—`
- Định nghĩa biến: `alpha_c_c` [Thiếu đơn vị] Thiếu ý nghĩa; `alpha_p_c` [Thiếu đơn vị] Thiếu ý nghĩa; `delta` [Thiếu đơn vị] Thiếu ý nghĩa; `p_c` [1/°C] Hệ số dãn nở nhiệt của pít tông chuẩn
- Trạng thái kiểm máy: **trượt** — M3: alpha_c_c: nhãn không lấy từ tài liệu; alpha_c_c: đơn vị "" ngoài bảng quy đổi; alpha_p_c: nhãn không lấy từ tài liệu; alpha_p_c: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F029 · F029 — Độ không đảm bảo đo mở rộng (k = 2, P = 95 %)
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/d588c3268ad45ce95fb5a4ef860eea13`
- Công thức trích nguyên văn: `u_{7}=\frac{p_{c}}{g}×\frac{U_{g}}{3}`
- Biểu thức tính: `(p_c)/(g)*(u_g)/(3)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `g` [m/s2] [0,000 005 9 × sin2(2θ)]} – 0,000 003 086 × h0 |  |; `p_c` [1/°C] Hệ số dãn nở nhiệt của pít tông chuẩn; `u_g` [Thiếu đơn vị] Ug = 1.10-5 g
- Trạng thái kiểm máy: **trượt** — M3: u_g: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F031 · Thành phần độ không đảm bảo do chênh cao u9 — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/5084966348f4b6f346d6b71a725a1d39`
- Công thức trích nguyên văn: `u_{9}=ρ_{f}×g×\frac{U_{\Delta h}}{k}`
- Biểu thức tính: `rho*g*uh/k` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `rho` [kg/m3] Khối lượng riêng chất lỏng; `g` [m/s2] Gia tốc trọng trường; `uh` [m] U_delta_h; `k` [1] Hệ số phủ k theo chứng nhận
- Trạng thái kiểm máy: **trượt** — M3: g: nhãn không lấy từ tài liệu; uh: đơn vị không lấy từ tài liệu; k: nhãn không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F033 · Tổng hợp mười thành phần chuẩn pít tông — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/0cd2d5ed5381552c48292b3ad4851e4d`
- Công thức trích nguyên văn: `u_{c}=\sqrt{u_{1}^{2}+u_{2}^{2}+…+u_{10}^{2}}`
- Biểu thức tính: `rss(components)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `components` [Pa] u1 đến u10 theo thứ tự; giữ nguyên dấu
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: components: nhãn không lấy từ tài liệu; components: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F034 · Độ phân giải theo phân bố tam giác — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/854d1d921002b089762aaa6b161af24c`
- Công thức trích nguyên văn: `u_{r}=\frac{r}{\sqrt{6}}`
- Biểu thức tính: `r/sqrt(6)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `r` [Pa] Độ phân giải r theo loại chỉ thị
- Trạng thái kiểm máy: **trượt** — M3: r: nhãn không lấy từ tài liệu; r: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F035 · Độ phân giải theo phân bố chữ nhật — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/7d89530f725b53c674b60d64e80149b1`
- Công thức trích nguyên văn: `u_{r}=\frac{r}{\sqrt{3}}`
- Biểu thức tính: `r/sqrt(3)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `r` [Pa] Độ phân giải r theo loại chỉ thị
- Trạng thái kiểm máy: **trượt** — M3: r: nhãn không lấy từ tài liệu; r: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F036 · Độ lệch điểm không qua ba chu kỳ — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/f547b448d76775a13db20f88bc2f6dce`
- Công thức trích nguyên văn: `f_{0}=max\left\{ \left\| x_{2,0}-x_{1,0} \right\|,\left\| x_{4,0}-x_{3,0} \right\|,\left\| x_{6,0}-x_{5,0} \right\| \right\}`
- Biểu thức tính: `max(abs(x2-x1),abs(x4-x3),abs(x6-x5))` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `x1` [Pa] Chỉ thị tại điểm 0 của loạt M1; `x2` [Pa] Chỉ thị tại điểm 0 của loạt M2; `x3` [Pa] Chỉ thị tại điểm 0 của loạt M3; `x4` [Pa] Chỉ thị tại điểm 0 của loạt M4; `x5` [Pa] Chỉ thị tại điểm 0 của loạt M5; `x6` [Pa] Chỉ thị tại điểm 0 của loạt M6
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: x1: nhãn không lấy từ tài liệu; x1: đơn vị không lấy từ tài liệu; x2: nhãn không lấy từ tài liệu; x2: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F037 · Độ không đảm bảo do độ lệch điểm không u_f0 — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/13154ca42d723600a72717bf2ed7309e`
- Công thức trích nguyên văn: `u_{f0}=\frac{f_{0}}{2\sqrt{3}}`
- Biểu thức tính: `f0/(2*sqrt(3))` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `f0` [Pa] Độ lệch điểm không f0 đã xác định từ M1 đến M6
- Trạng thái kiểm máy: **trượt** — M3: f0: nhãn không lấy từ tài liệu; f0: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F038 · Độ lặp lại chiều tăng — QTKĐ 1.190
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/d2ae2d8cf5f379a6c098f25fe2835139`
- Công thức trích nguyên văn: `b^{'}_{up,j}=\left\| \left( x_{3,j}-x_{3,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\|`
- Biểu thức tính: `abs((x3_j-x3_0)-(x1_j-x1_0))` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `x3_j` [Pa] Chỉ thị loạt M3 tại điểm j; `x3_0` [Pa] Chỉ thị loạt M3 tại điểm 0; `x1_j` [Pa] Chỉ thị loạt M1 tại điểm j; `x1_0` [Pa] Chỉ thị loạt M1 tại điểm 0
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: x3_j: nhãn không lấy từ tài liệu; x3_j: đơn vị không lấy từ tài liệu; x3_0: nhãn không lấy từ tài liệu; x3_0: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F039 · Độ lặp lại chiều giảm — QTKĐ 1.190
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/c16814b6f8c12ae0476d56dd295680df`
- Công thức trích nguyên văn: `b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\|`
- Biểu thức tính: `abs((x4_j-x4_0)-(x2_j-x2_0))` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `x4_j` [Pa] Chỉ thị loạt M4 tại điểm j; `x4_0` [Pa] Chỉ thị loạt M4 tại điểm 0; `x2_j` [Pa] Chỉ thị loạt M2 tại điểm j; `x2_0` [Pa] Chỉ thị loạt M2 tại điểm 0
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: x4_j: nhãn không lấy từ tài liệu; x4_j: đơn vị không lấy từ tài liệu; x4_0: nhãn không lấy từ tài liệu; x4_0: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F042 · Độ tái lặp lại chiều tăng — QTKĐ 1.190
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/3d9a8c2224d470e2d1e174286a3ed591`
- Công thức trích nguyên văn: `b_{up,j}=\left\| \left( x_{5,j}-x_{5,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\|`
- Biểu thức tính: `abs((x5_j-x5_0)-(x1_j-x1_0))` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `x5_j` [Pa] Chỉ thị loạt M5 tại điểm j; `x5_0` [Pa] Chỉ thị loạt M5 tại điểm 0; `x1_j` [Pa] Chỉ thị loạt M1 tại điểm j; `x1_0` [Pa] Chỉ thị loạt M1 tại điểm 0
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: x5_j: nhãn không lấy từ tài liệu; x5_j: đơn vị không lấy từ tài liệu; x5_0: nhãn không lấy từ tài liệu; x5_0: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F043 · Độ tái lặp lại chiều giảm — QTKĐ 1.190
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/9800d832396dc12db5f9b978a099d9a3`
- Công thức trích nguyên văn: `b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\|`
- Biểu thức tính: `abs((x6_j-x6_0)-(x2_j-x2_0))` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `x6_j` [Pa] Chỉ thị loạt M6 tại điểm j; `x6_0` [Pa] Chỉ thị loạt M6 tại điểm 0; `x2_j` [Pa] Chỉ thị loạt M2 tại điểm j; `x2_0` [Pa] Chỉ thị loạt M2 tại điểm 0
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: x6_j: nhãn không lấy từ tài liệu; x6_j: đơn vị không lấy từ tài liệu; x6_0: nhãn không lấy từ tài liệu; x6_0: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F045 · F045 — Công thức tính độ không đảm bảo đo ub như sau
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/51cea59259c4c3dc47599b296376fa1c`
- Công thức trích nguyên văn: `u_{b}=\frac{b_{mean,j}}{2\sqrt{3}}`
- Biểu thức tính: `(b_mean_j)/(2*sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `b_mean_j` [Thiếu đơn vị] Độ không đảm bảo đo do độ tái lặp lại được xác định như sau
- Trạng thái kiểm máy: **trượt** — M3: b_mean_j: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F047 · F047 — Công thức tính độ không đảm bảo đo uh như sau
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/881fe202ba3392cd5278caafc8e6abd8`
- Công thức trích nguyên văn: `u_{h}=\frac{h_{mean,j}}{2\sqrt{3}}`
- Biểu thức tính: `(h_mean_j)/(2*sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `h_mean_j` [Thiếu đơn vị] Độ không đảm bảo đo do độ hồi sai được xác định như sau
- Trạng thái kiểm máy: **trượt** — M3: h_mean_j: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F049 · F049 — Đánh giá độ không đảm bảo đo
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/23637bd33d23e06d48ae5ce6b1edfd40`
- Công thức trích nguyên văn: `u_{c}=\sqrt{u_{a}^{2}+u_{c}^{2}+u_{bk}^{2}}`
- Biểu thức tính: `sqrt(u_a**(2)+u_c**(2)+u_bk**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_a` [Thiếu đơn vị] Thiếu ý nghĩa; `u_bk` [Thiếu đơn vị] Thiếu ý nghĩa; `u_c` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: u_a: nhãn không lấy từ tài liệu; u_a: đơn vị "" ngoài bảng quy đổi; u_bk: nhãn không lấy từ tài liệu; u_bk: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.; M6: Trong danh sách chặn (nghi sai): uc xuất hiện ở cả hai vế: trong căn phải là uch (độ không đảm bảo của chuẩn).
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F050 · Độ không đảm bảo đo mở rộng U_c — QTKĐ 1.190 / DPI 610
- Mở trên giao diện: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/f902aa5edd8d9565542623816f8c2556`
- Công thức trích nguyên văn: `U_{c}=k×u_{c}`
- Biểu thức tính: `k*uc` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `k` [1] Hệ số phủ k theo chứng nhận; `uc` [Pa] Độ không đảm bảo liên hợp đã được xác định
- Trạng thái kiểm máy: **trượt** — M3: k: nhãn không lấy từ tài liệu; k: đơn vị không lấy từ tài liệu; uc: nhãn không lấy từ tài liệu; uc: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTHC_1.024_2021`

#### F026 · F026 — 5 Tiến hành hiệu chuẩn > 5.3 Kiểm tra đo lường
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/30b1b6f1bae98521abfa86001408faf0`
- Công thức trích nguyên văn: `Δφ= \overline{φ}_{c}+ δφ_{c}-\overline{φ}_{k}`
- Biểu thức tính: `phi_c_tb+delta*phi_c-phi_k_tb` · đơn vị kết quả: `—`
- Định nghĩa biến: `delta` [Thiếu đơn vị] Thiếu ý nghĩa; `phi_c` [%RH] Giá trị độ ẩm trung bình của ẩm kế chuẩn đặt tại vị trí tâm hình học của tủ vi khí hậu; `phi_c_tb` [%RH] Giá trị độ ẩm trung bình của ẩm kế chuẩn đặt tại vị trí tâm hình học của tủ vi khí hậu; `phi_k_tb` [%RH] Giá trị độ ẩm trung bình của tủ vi khí hậu
- Trạng thái kiểm máy: **trượt** — M3: delta: nhãn không lấy từ tài liệu; delta: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F040 · F040 — Độ không đảm bảo chuẩn loại A của đầu đo nhiệt độ chuẩn thứ i, được tính như sau:
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/d6b9c07f5d90aa35eb9f2416f931dd6c`
- Công thức trích nguyên văn: `u_{ch1i}= \sqrt{\frac{S_{i}^{2}}{n}}`
- Biểu thức tính: `sqrt((s_i**(2))/(n))` · đơn vị kết quả: `—`
- Định nghĩa biến: `n` [1] Số lần đọc tại mỗi điểm kiểm tra; `s_i` [Thiếu đơn vị] Độ lệch chuẩn của đầu đo nhiệt độ chuẩn thứ i, tính cho n lần đọc, theo công thức:
- Trạng thái kiểm máy: **trượt** — M3: s_i: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F043 · F043 — Độ không đảm bảo đo của tổ hợp chuẩn, gồm thiết bị chỉ thị đo với các đầu đo nhiệt độ chuẩn, uch2
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/fc5efdd01a23978129c65899290cefa1`
- Công thức trích nguyên văn: `u_{ch2}= \frac{U}{2}`
- Biểu thức tính: `(u)/(2)` · đơn vị kết quả: `—`
- Định nghĩa biến: `u` [Thiếu đơn vị] Độ không đảm bảo đo mở rộng của tổ hợp chuẩn (lấy giá trị của tổ hợp chuẩn có giá trị lớn nhất)
- Trạng thái kiểm máy: **trượt** — M3: u: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F044 · F044 — Độ không đảm bảo đo chuẩn tổng hợp của tổ hợp chuẩn
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/2bb9c0b4a9333c5fe3c1cc594c6a1da6`
- Công thức trích nguyên văn: `u_{ch}= \sqrt{u_{ch1}^{2}+ u_{ch2}^{2}}`
- Biểu thức tính: `sqrt(u_ch1**(2)+u_ch2**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_ch1` [Thiếu đơn vị] Độ không đảm bảo chuẩn loại A của chỉ thị các đầu đo nhiệt độ chuẩn, uch1; `u_ch2` [Thiếu đơn vị] Độ không đảm bảo đo của tổ hợp chuẩn, gồm thiết bị chỉ thị đo với các đầu đo nhiệt độ chuẩn, uch2
- Trạng thái kiểm máy: **trượt** — M3: u_ch1: đơn vị "" ngoài bảng quy đổi; u_ch2: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F050 · F050 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/914b9ddac53bb499de3a9c4a7a4973c8`
- Công thức trích nguyên văn: `u_{k4}= \frac{d}{2\sqrt{3}}`
- Biểu thức tính: `(d)/(2*sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `d` [Thiếu đơn vị] Độ phân giải chỉ thị của tủ vi khí hậu
- Trạng thái kiểm máy: **trượt** — M3: d: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F051 · F051 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/22565839b518c8169c1c57a9cac53dea`
- Công thức trích nguyên văn: `u_{k}= \sqrt{u_{k1}^{2}+ u_{k2}^{2}+ u_{k3}^{2}+ u_{k4}^{2}}`
- Biểu thức tính: `sqrt(u_k1**(2)+u_k2**(2)+u_k3**(2)+u_k4**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_k1` [Thiếu đơn vị] Thiếu ý nghĩa; `u_k2` [Thiếu đơn vị] Thiếu ý nghĩa; `u_k3` [Thiếu đơn vị] Thiếu ý nghĩa; `u_k4` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: u_k1: nhãn không lấy từ tài liệu; u_k1: đơn vị "" ngoài bảng quy đổi; u_k2: nhãn không lấy từ tài liệu; u_k2: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F052 · F052 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/da789f1a4ca1d6b3006599377b964bfa`
- Công thức trích nguyên văn: `u_{c}= \sqrt{u_{ch}^{2}+ u_{k}^{2}}`
- Biểu thức tính: `sqrt(u_ch**(2)+u_k**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_ch` [Thiếu đơn vị] Độ không đảm bảo đo chuẩn tổng hợp của tổ hợp chuẩn; `u_k` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: u_ch: đơn vị "" ngoài bảng quy đổi; u_k: nhãn không lấy từ tài liệu; u_k: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F053 · F053 — Độ không đảm bảo đo mở rộng của tổ hợp chuẩn (lấy giá trị của tổ hợp chuẩn có giá trị lớn nhất)
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/e319676f05efd00df9143d3768aedd93`
- Công thức trích nguyên văn: `U=2u_{c}`
- Biểu thức tính: `2*u_c` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_c` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: u_c: nhãn không lấy từ tài liệu; u_c: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F056 · F056 — Độ không đảm bảo chuẩn loại A của đầu đo nhiệt độ chuẩn thứ i, được tính như sau:
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/a8b4f94d1d7e794ab5bae1a2908f0551`
- Công thức trích nguyên văn: `u_{ch1i}= \sqrt{\frac{S_{i}^{2}}{n}}`
- Biểu thức tính: `sqrt((s_i**(2))/(n))` · đơn vị kết quả: `—`
- Định nghĩa biến: `n` [1] Số lần đọc tại mỗi điểm kiểm tra; `s_i` [Thiếu đơn vị] Độ lệch chuẩn của đầu đo nhiệt độ chuẩn thứ i, tính cho n lần đọc, theo công thức:
- Trạng thái kiểm máy: **trượt** — M3: s_i: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F059 · F059 — Độ không đảm bảo đo của tổ hợp chuẩn, gồm thiết bị chỉ thị đo với các đầu đo nhiệt độ chuẩn, uch2
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/24587c1778c454569c3703159acae634`
- Công thức trích nguyên văn: `u_{ch2}= \frac{U}{2}`
- Biểu thức tính: `(u)/(2)` · đơn vị kết quả: `—`
- Định nghĩa biến: `u` [Thiếu đơn vị] Độ không đảm bảo đo mở rộng của tổ hợp chuẩn (lấy giá trị của tổ hợp chuẩn có giá trị lớn nhất)
- Trạng thái kiểm máy: **trượt** — M3: u: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F060 · F060 — Độ không đảm bảo đo chuẩn tổng hợp của tổ hợp chuẩn
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/a6a03b4ea3ddab9eb86da66735b5b0dc`
- Công thức trích nguyên văn: `u_{ch}= \sqrt{u_{ch1}^{2}+ u_{ch2}^{2}}`
- Biểu thức tính: `sqrt(u_ch1**(2)+u_ch2**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_ch1` [Thiếu đơn vị] Độ không đảm bảo chuẩn loại A của chỉ thị các đầu đo nhiệt độ chuẩn, uch1; `u_ch2` [Thiếu đơn vị] Độ không đảm bảo đo của tổ hợp chuẩn, gồm thiết bị chỉ thị đo với các đầu đo nhiệt độ chuẩn, uch2
- Trạng thái kiểm máy: **trượt** — M3: u_ch1: đơn vị "" ngoài bảng quy đổi; u_ch2: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F064 · F064 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/3abc9aca600b26148988b4e4b4b31090`
- Công thức trích nguyên văn: `u_{k2}= \frac{δφ_{od}}{\sqrt{3}}`
- Biểu thức tính: `(delta*phi_od)/(sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `delta` [Thiếu đơn vị] Thiếu ý nghĩa; `phi_od` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: delta: nhãn không lấy từ tài liệu; delta: đơn vị "" ngoài bảng quy đổi; phi_od: nhãn không lấy từ tài liệu; phi_od: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F065 · F065 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/46c9b8bb81709da8f44e50bfaee9e48c`
- Công thức trích nguyên văn: `u_{k3}= \frac{δφ_{dd}}{\sqrt{3}}`
- Biểu thức tính: `(delta*phi_dd)/(sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `delta` [Thiếu đơn vị] Thiếu ý nghĩa; `phi_dd` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: delta: nhãn không lấy từ tài liệu; delta: đơn vị "" ngoài bảng quy đổi; phi_dd: nhãn không lấy từ tài liệu; phi_dd: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F066 · F066 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/b810564365538861739ae4e610692dfa`
- Công thức trích nguyên văn: `u_{k4}= \frac{d}{2\sqrt{3}}`
- Biểu thức tính: `(d)/(2*sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `d` [Thiếu đơn vị] Độ phân giải chỉ thị của tủ vi khí hậu
- Trạng thái kiểm máy: **trượt** — M3: d: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F067 · F067 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/069d5702594c2ce8454ea9644bda1069`
- Công thức trích nguyên văn: `u_{k}= \sqrt{u_{k1}^{2}+ u_{k2}^{2}+ u_{k3}^{2}+ u_{k4}^{2}}`
- Biểu thức tính: `sqrt(u_k1**(2)+u_k2**(2)+u_k3**(2)+u_k4**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_k1` [Thiếu đơn vị] Thiếu ý nghĩa; `u_k2` [Thiếu đơn vị] Thiếu ý nghĩa; `u_k3` [Thiếu đơn vị] Thiếu ý nghĩa; `u_k4` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: u_k1: nhãn không lấy từ tài liệu; u_k1: đơn vị "" ngoài bảng quy đổi; u_k2: nhãn không lấy từ tài liệu; u_k2: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F068 · F068 — C.1 Độ không đảm bảo đo khi đo nhiệt độ
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/d258536453a773667ee3a4c5fcab6f97`
- Công thức trích nguyên văn: `u_{c}= \sqrt{u_{ch}^{2}+ u_{k}^{2}}`
- Biểu thức tính: `sqrt(u_ch**(2)+u_k**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_ch` [Thiếu đơn vị] Độ không đảm bảo đo chuẩn tổng hợp của tổ hợp chuẩn; `u_k` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: u_ch: đơn vị "" ngoài bảng quy đổi; u_k: nhãn không lấy từ tài liệu; u_k: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F069 · F069 — Độ không đảm bảo đo mở rộng của tổ hợp chuẩn (lấy giá trị của tổ hợp chuẩn có giá trị lớn nhất)
- Mở trên giao diện: `#cong-thuc/QTHC_1.024_2021/7eec18510aa239d09798557fc52cf81a`
- Công thức trích nguyên văn: `U=2u_{c}`
- Biểu thức tính: `2*u_c` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_c` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: u_c: nhãn không lấy từ tài liệu; u_c: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKD_1.061_2021_ND_V2`

#### P001 · Áp suất thử độ kín và chịu tải van — QTKĐ 1.061
- Mở trên giao diện: `#cong-thuc/QTKD_1.061_2021_ND_V2/0867c395530ac6cb2061276d70550a09`
- Công thức trích nguyên văn: `P_{test}=1.5P_{max}`
- Biểu thức tính: `1.5*pmax` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `pmax` [Pa] Áp suất lớn nhất theo thiết kế
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M3: pmax: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### P002 · Độ lớn sai số áp suất chỉnh đặt cho phép — QTKĐ 1.061
- Mở trên giao diện: `#cong-thuc/QTKD_1.061_2021_ND_V2/fd4529edc01134bc7a840db0d151824b`
- Công thức trích nguyên văn: `E_{max}=\max(0.03P_{cd},15000\,\mathrm{Pa})`
- Biểu thức tính: `max(0.03*pcd,15000)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `pcd` [Pa] Áp suất chỉnh đặt
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M4: hằng số 0.03 có thể mang đơn vị ẩn, không kiểm được
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKD_1.062_2021_ND`

#### P001 · Mức áp suất bơm phụ một phần mười — QTKĐ 1.062
- Mở trên giao diện: `#cong-thuc/QTKD_1.062_2021_ND/35d0914b90d4531d8b70c865d3625e3a`
- Công thức trích nguyên văn: `P_{aux}=P_{max}/10`
- Biểu thức tính: `pmax/10` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `pmax` [Pa] Giới hạn áp suất làm việc tối đa
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M3: pmax: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### P002 · Giới hạn áp suất kiểm tra van bảo vệ bơm phụ — QTKĐ 1.062
- Mở trên giao diện: `#cong-thuc/QTKD_1.062_2021_ND/2c18b6c57cfa2efbc380e6920eac8869`
- Công thức trích nguyên văn: `P_{limit}=0.2P_{max}`
- Biểu thức tính: `0.2*pmax` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `pmax` [Pa] Giới hạn áp suất làm việc tối đa
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M3: pmax: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### P003 · Giới hạn độ tụt áp sau năm phút — QTKĐ 1.062
- Mở trên giao diện: `#cong-thuc/QTKD_1.062_2021_ND/be527ace689ee5980e61acc77fd14d12`
- Công thức trích nguyên văn: `\Delta P_{limit}=0.05P_{max}`
- Biểu thức tính: `0.05*pmax` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `pmax` [Pa] Độ lớn giới hạn áp suất làm việc tối đa
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M3: pmax: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKD_1.063_2021_BPL`

#### F001 · Dung tích làm việc bình phân ly
- Mở trên giao diện: `#cong-thuc/QTKD_1.063_2021_BPL/59a5959e64907aec2f284c7fe4b33c9d`
- Công thức trích nguyên văn: `V_{pl}=500- V_{\text{đ}}`
- Biểu thức tính: `500-v_d` · đơn vị kết quả: `mL`
- Định nghĩa biến: `v_d` [mL] Thể tích của lượng nước còn lại trong ống đong
- Trạng thái kiểm máy: **trượt** — M4: hằng số 500 có thể mang đơn vị ẩn, không kiểm được
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### P001 · Giới hạn độ tụt áp bình phân ly sau năm phút — QTKĐ 1.063
- Mở trên giao diện: `#cong-thuc/QTKD_1.063_2021_BPL/2feeeb3ef9d9b3cf5d29d501c065b54d`
- Công thức trích nguyên văn: `\Delta P_{limit}=0.05P_{max}`
- Biểu thức tính: `0.05*pmax` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `pmax` [Pa] Giới hạn áp suất làm việc tối đa
- Trạng thái kiểm máy: **trượt** — M1: LaTeX nguyên văn không còn trong Markdown hiện tại.; M3: pmax: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKD_1.159_2021_ND_FINAL`

#### F011 · F011 — Khối lượng danh nghĩa của đĩa cân gốc, píttông, các quả cân
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/254d6fbddfd683f6110f1d0b9ef09779`
- Công thức trích nguyên văn: `M = P \times A_{0} \times \frac{g_{0}}{g} \times (1 + \frac{\rho_{a}}{\rho_{Mt}})`
- Biểu thức tính: `p*a_0*(g_0)/(g)*(1+(rho_a)/(rho_mt))` · đơn vị kết quả: `—`
- Định nghĩa biến: `a_0` [Pa] Diện tích hiệu dụng của pittông được xác định tại 6.3.2; `g` [m/s2] Gia tốc trọng trường nơi thực hiện kiểm định; `g_0` [m/s2] Gia tốc trọng trường khắc độ quả cân do nhà sản xuất cung cấp; `p` [Pa] Áp suất chuẩn; `rho_a` [Thiếu đơn vị] Khối lượng riêng không khí nơi đo, kg/cm3; `rho_mt` [Thiếu đơn vị] Khối lượng riêng vật liệu chế tạo đĩa cân gốc, píttông, các quả cân, kg/cm3
- Trạng thái kiểm máy: **trượt** — M3: rho_a: đơn vị "" ngoài bảng quy đổi; rho_mt: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.; M6: Trong danh sách chặn (nghi sai): Tài liệu viết P×A0×(g0/g)×(…): vế phải ra lực (N), không ra kg (thiếu chia cho gia tốc); tài liệu còn ghi đơn vị A0 là Pa và khối lượng riêng là kg/cm3. Ca đo D31/H17 tính đúng theo chữ tài liệu (ra khoảng 100 "kg" thay vì khoảng 10 kg). KHÔNG duyệt trước khi người đo lường xác nhận.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F014 · F014 — Sai số khối lượng tương đối giữa khối lượng thực tế và khối lượng danh nghĩa của cân gốc, píttông, các quả cân như sau
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/97f9b8012be8d9eb31a04a878bc0a446`
- Công thức trích nguyên văn: `\Delta_{Mi} = \frac{\|M_{i} - M\|}{M}`
- Biểu thức tính: `(abs(m_i-m))/(m)` · đơn vị kết quả: `—`
- Định nghĩa biến: `m` [Thiếu đơn vị] Khối lượng danh nghĩa của đĩa cân gốc, píttông, các quả cân; `m_i` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: m: đơn vị "" ngoài bảng quy đổi; m_i: nhãn không lấy từ tài liệu; m_i: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F027 · F027 — Khối lượng riêng không khí nơi đo, kg/cm3
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/0d10180d8cc4370d3b517c568ab0572b`
- Công thức trích nguyên văn: `\rho_{a} = \frac{3,4848P_{a} - 0,009 \times H \times e^{0,061 \times t}}{t + 273,15}`
- Biểu thức tính: `(3.4848*p_a-0.009*h*e**(0.061*t))/(t+273.15)` · đơn vị kết quả: `—`
- Định nghĩa biến: `e` [Thiếu đơn vị] Thiếu ý nghĩa; `h` [%] Độ ẩm tương đối không khí; `p_a` [hPa] Áp suất không khí; `t` [°C] Nhiệt độ không khí
- Trạng thái kiểm máy: **trượt** — M3: e: nhãn không lấy từ tài liệu; e: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.; M6: Trong danh sách chặn (nghi sai): Với Pa tính bằng hPa như tài liệu ghi, hệ số đúng là 0,34848 chứ không phải 3,4848: tính theo tài liệu ra khoảng 12 kg/m3 thay vì 1,2 kg/m3.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F048 · F048 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.2 Xác định diện tích hiệu dụng
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/06700ff3cc1a6683f668c79c0d4a6b9b`
- Công thức trích nguyên văn: `Y_{i} = A_{0t,i}`
- Biểu thức tính: `a_0t_i` · đơn vị kết quả: `—`
- Định nghĩa biến: `a_0t_i` [Thiếu đơn vị] Diện tích hiệu dụng của píttông của AKKĐ tại điểm kiểm tra thứ i được tính từ công thức sau:
- Trạng thái kiểm máy: **trượt** — M3: a_0t_i: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F054 · F054 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.2 Xác định diện tích hiệu dụng
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/1b349fa3e3cb406f2acd3955e0366c13`
- Công thức trích nguyên văn: `A_{0t} = a`
- Biểu thức tính: `a` · đơn vị kết quả: `—`
- Định nghĩa biến: `a` [Thiếu đơn vị] Các tham số
- Trạng thái kiểm máy: **trượt** — M3: a: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F055 · F055 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.2 Xác định diện tích hiệu dụng
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/c452981a1c9c7e4e210c3fca1313f0d5`
- Công thức trích nguyên văn: `\lambda = \frac{b}{A_{0t}}`
- Biểu thức tính: `(b)/(a_0t)` · đơn vị kết quả: `—`
- Định nghĩa biến: `a_0t` [Thiếu đơn vị] Thiếu ý nghĩa; `b` [Thiếu đơn vị] Các tham số
- Trạng thái kiểm máy: **trượt** — M3: a_0t: nhãn không lấy từ tài liệu; a_0t: đơn vị "" ngoài bảng quy đổi; b: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F057 · F057 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.3 Xác định độ chính xác
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/2381674d3c2eae26d57db6202d357b58`
- Công thức trích nguyên văn: `u_{A}(p) = \frac{u_{A}}{A_{0t}} \times p`
- Biểu thức tính: `(u_a)/(a_0t)*p` · đơn vị kết quả: `—`
- Định nghĩa biến: `a_0t` [Thiếu đơn vị] Thiếu ý nghĩa; `p` [Thiếu đơn vị] |; `u_a` [Thiếu đơn vị] ĐKĐBĐ kiểu A của diện tích hiệu dụng được tính bằng
- Trạng thái kiểm máy: **trượt** — M3: a_0t: nhãn không lấy từ tài liệu; a_0t: đơn vị "" ngoài bảng quy đổi; p: nhãn không lấy từ tài liệu; p: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F064 · F064 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.3 Xác định độ chính xác
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/7db25581db3379b36eebf2fc7cb0c7ba`
- Công thức trích nguyên văn: `u_{A}(p) = \frac{u_{A,i}}{A_{0t}} \times p`
- Biểu thức tính: `(u_a_i)/(a_0t)*p` · đơn vị kết quả: `—`
- Định nghĩa biến: `a_0t` [Thiếu đơn vị] Thiếu ý nghĩa; `p` [Thiếu đơn vị] |; `u_a_i` [Thiếu đơn vị] Độ không đảm bảo kiểu A của diện tích hiệu dụng được tính bằng
- Trạng thái kiểm máy: **trượt** — M3: a_0t: nhãn không lấy từ tài liệu; a_0t: đơn vị "" ngoài bảng quy đổi; p: nhãn không lấy từ tài liệu; p: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F078 · F078 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.3 Xác định độ chính xác
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/5eed9bc2df408e775d8c5e3d9ff82f21`
- Công thức trích nguyên văn: `u_{6}(p) = p_{s} \times U(\alpha_{p,s} - \alpha_{c,s}) \times \frac{\Delta t}{2}`
- Biểu thức tính: `p_s*u*(alpha_p_s-alpha_c_s)*(delta_t)/(2)` · đơn vị kết quả: `—`
- Định nghĩa biến: `alpha_c_s` [1/°C] Hệ số giãn nở nhiệt của píttông chuẩn, xylanh chuẩn; `alpha_p_s` [1/°C] Hệ số giãn nở nhiệt của píttông chuẩn, xylanh chuẩn; `delta_t` [Thiếu đơn vị] Thiếu ý nghĩa; `p_s` [Thiếu đơn vị] Thiếu ý nghĩa; `u` [Thiếu đơn vị] 6.3.3.2.4 ĐKĐBĐ mở rộng
- Trạng thái kiểm máy: **trượt** — M3: delta_t: nhãn không lấy từ tài liệu; delta_t: đơn vị "" ngoài bảng quy đổi; p_s: nhãn không lấy từ tài liệu; p_s: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F087 · F087 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.3 Xác định độ chính xác
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/b87cf054cb20fdc0dbb06140da1ffed3`
- Công thức trích nguyên văn: `u_{9}(p) = \rho_{f} \times g \times \frac{U(\Delta h)}{k}`
- Biểu thức tính: `rho_f*g*((u*(delta*h))/(k))` · đơn vị kết quả: `—`
- Định nghĩa biến: `delta` [Thiếu đơn vị] Thiếu ý nghĩa; `g` [Thiếu đơn vị] Thiếu ý nghĩa; `h` [Thiếu đơn vị] Thiếu ý nghĩa; `k` [Thiếu đơn vị] Thiếu ý nghĩa; `rho_f` [Thiếu đơn vị] Thiếu ý nghĩa; `u` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: delta: nhãn không lấy từ tài liệu; delta: đơn vị "" ngoài bảng quy đổi; g: nhãn không lấy từ tài liệu; g: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F089 · F089 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.3 Xác định độ chính xác
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/6174c84c5edfa2142993ad61a444004a`
- Công thức trích nguyên văn: `F' = F \times cos\theta`
- Biểu thức tính: `f*cos*theta` · đơn vị kết quả: `—`
- Định nghĩa biến: `cos` [Thiếu đơn vị] Thiếu ý nghĩa; `f` [Thiếu đơn vị] Thiếu ý nghĩa; `theta` [Thiếu đơn vị] Vĩ độ nơi đo, o
- Trạng thái kiểm máy: **trượt** — M3: cos: nhãn không lấy từ tài liệu; cos: đơn vị "" ngoài bảng quy đổi; f: nhãn không lấy từ tài liệu; f: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F092 · F092 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.3 Xác định độ chính xác
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/e1c76969cc84467b9cc3652eb1b2b193`
- Công thức trích nguyên văn: `U(\theta) = 5,82 \times 10^{ - 4}rad`
- Biểu thức tính: `5.82*10**(-4)*rad` · đơn vị kết quả: `—`
- Định nghĩa biến: `rad` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: rad: nhãn không lấy từ tài liệu; rad: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F114 · F114 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.3 Xác định độ chính xác
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/19b577ebc6fe09b57472685caee8a662`
- Công thức trích nguyên văn: `u_{19}(p) = p \times U(\alpha_{p,t} + \alpha_{c,t}) \times \frac{\Delta t}{\sqrt{2}}`
- Biểu thức tính: `p*u*(alpha_p_t+alpha_c_t)*(delta_t)/(sqrt(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `alpha_c_t` [1/°C] Hệ số giãn nở nhiệt của píttông và xylanh của AKKĐ; `alpha_p_t` [1/°C] Hệ số giãn nở nhiệt của píttông và xylanh của AKKĐ; `delta_t` [Thiếu đơn vị] Thiếu ý nghĩa; `p` [Thiếu đơn vị] |; `u` [Thiếu đơn vị] 6.3.3.2.4 ĐKĐBĐ mở rộng
- Trạng thái kiểm máy: **trượt** — M3: delta_t: nhãn không lấy từ tài liệu; delta_t: đơn vị "" ngoài bảng quy đổi; p: nhãn không lấy từ tài liệu; p: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.; M6: Trong danh sách chặn (nghi sai): Chia Δt cho √2, trong khi F078 (cùng loại, phía chuẩn) chia 2: xác nhận hệ số.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F128 · F128 — 6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường > 6.3.3 Xác định độ chính xác
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/864466891a21cd74ac887f7283779b0e`
- Công thức trích nguyên văn: `u_{c}(p) = \sqrt{u_{A}^{2}(p) + u_{s}^{2}(p) + u_{t}^{2}(p)}`
- Biểu thức tính: `sqrt(u_a**(2)*(p)+u_s**(2)*(p)+u_t**(2)*(p))` · đơn vị kết quả: `—`
- Định nghĩa biến: `p` [Thiếu đơn vị] |; `u_a` [Thiếu đơn vị] ĐKĐBĐ kiểu A của diện tích hiệu dụng được tính bằng; `u_s` [Thiếu đơn vị] Thiếu ý nghĩa; `u_t` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: p: nhãn không lấy từ tài liệu; p: đơn vị "" ngoài bảng quy đổi; u_a: đơn vị "" ngoài bảng quy đổi; u_s: nhãn không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F129 · F129 — 6.3.3.2.4 ĐKĐBĐ mở rộng
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/4d59413f65e1763537d006760307f5ee`
- Công thức trích nguyên văn: `U = k \times u_{c}(p)`
- Biểu thức tính: `k*u_c*(p)` · đơn vị kết quả: `—`
- Định nghĩa biến: `k` [Thiếu đơn vị] Thiếu ý nghĩa; `p` [Thiếu đơn vị] |; `u_c` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: k: nhãn không lấy từ tài liệu; k: đơn vị "" ngoài bảng quy đổi; p: nhãn không lấy từ tài liệu; p: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F130 · F130 — 6.3.3.3 Sai số áp suất tính theo gia tốc trọng trường tại nơi đo (g) so với áp suất danh nghĩa (gs)
- Mở trên giao diện: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/d5e91ba263ecdd8cdd808dd035195da7`
- Công thức trích nguyên văn: `\Delta p = \frac{M}{A_{0t}} \times (g_{s} - g)`
- Biểu thức tính: `(m)/(a_0t)*(g_s-g)` · đơn vị kết quả: `—`
- Định nghĩa biến: `a_0t` [Thiếu đơn vị] Thiếu ý nghĩa; `g` [m/s2] Gia tốc trọng trường nơi thực hiện kiểm định; `g_s` [Thiếu đơn vị] Thiếu ý nghĩa; `m` [Thiếu đơn vị] Khối lượng danh nghĩa của đĩa cân gốc, píttông, các quả cân
- Trạng thái kiểm máy: **trượt** — M3: a_0t: nhãn không lấy từ tài liệu; a_0t: đơn vị "" ngoài bảng quy đổi; g_s: nhãn không lấy từ tài liệu; g_s: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKD_1.160_2021_ND_FINAL`

#### F003 · F003 — A là khối lượng riêng của không khí được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/57b908a0a1baa02500fc243f7073f781`
- Công thức trích nguyên văn: `ρ_{a}=\frac{3,484 4×P_{at}-H×\left( 0,002 52×t-0,020 582 \right)}{1 000×\left( t+273,15 \right)} (3)`
- Biểu thức tính: `(3.4844*p_at-h*(0.00252*t-0.020582))/(1000*(t+273.15))` · đơn vị kết quả: `—`
- Định nghĩa biến: `h` [%] Độ ẩm tương đối của môi trường không khí; `p_at` [Pa] Áp suất khí quyển; `t` [°C] Nhiệt độ môi trường không khí
- Trạng thái kiểm máy: **trượt** — M3: đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.; M6: Trong danh sách chặn (nghi sai): Cả số hạng ẩm cũng bị chia 1000 (tử 3,484 4·Pat tính theo Pa): hiệu chính ẩm gần như mất, ρa lệch khoảng 0,5 %. Gợi ý tự động còn đọc "3,484 4" thành 3,484 × 4: nếu duyệt phải gõ tay 3.4844.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F005 · Chỉ thị dự đoán theo quan hệ tuyến tính — QTKĐ 1.160
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/34e96e57ed52897a4072554d41a83352`
- Công thức trích nguyên văn: `Y=a+b×X`
- Biểu thức tính: `a+b*x` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `a` [Pa] Hệ số chặn a; `b` [1] Hệ số góc b; `x` [Pa] Áp suất chuẩn X
- Trạng thái kiểm máy: **trượt** — M3: a: nhãn không lấy từ tài liệu; a: đơn vị không lấy từ tài liệu; b: nhãn không lấy từ tài liệu; b: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F006 · Trung bình các giá trị áp suất chuẩn — QTKĐ 1.160
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/eeded91bdedf5512d8fa651b041d6111`
- Công thức trích nguyên văn: `\overline{x}=\frac{\sum{x_{i}}}{n}`
- Biểu thức tính: `mean(readings)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `readings` [Pa] Các giá trị X_i
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: readings: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F007 · Trung bình chỉ thị áp kế kiểm — QTKĐ 1.160
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/1948fa9a75d4d7626b566f0d54cba2d8`
- Công thức trích nguyên văn: `\overline{y}=\frac{\sum{y_{i}}}{n}`
- Biểu thức tính: `mean(readings)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `readings` [Pa] Các giá trị Y_i
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: readings: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F008 · Hệ số góc hồi quy bình phương tối thiểu — QTKĐ 1.160
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/404ea1db3ea2fa5ad22334b967b68e79`
- Công thức trích nguyên văn: `b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}}`
- Biểu thức tính: `slope(xs,ys)` · đơn vị kết quả: `1`
- Định nghĩa biến: `xs` [Pa] Các áp suất chuẩn X_i; `ys` [Pa] Các chỉ thị Y_i tương ứng
- Trạng thái kiểm máy: **trượt** — M2: Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).; M3: xs: đơn vị không lấy từ tài liệu; ys: nhãn không lấy từ tài liệu; ys: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F009 · Hệ số chặn hồi quy — QTKĐ 1.160
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/bad2479ed1150451f5533080cb33188b`
- Công thức trích nguyên văn: `a=\overline{y}-b×\overline{x}`
- Biểu thức tính: `y_mean-b*x_mean` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `y_mean` [Pa] Trung bình Y; `b` [1] Hệ số góc b; `x_mean` [Pa] Trung bình X
- Trạng thái kiểm máy: **trượt** — M3: y_mean: nhãn không lấy từ tài liệu; y_mean: đơn vị không lấy từ tài liệu; b: nhãn không lấy từ tài liệu; b: đơn vị không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F015 · F015 — Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1, tính theo công thức
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/64c21a75f59222db16e3e449ac64c1ce`
- Công thức trích nguyên văn: `u_{ch1}=\frac{U_{ch1}}{k}`
- Biểu thức tính: `(u_ch1)/(k)` · đơn vị kết quả: `—`
- Định nghĩa biến: `k` [Thiếu đơn vị] Thiếu ý nghĩa; `u_ch1` [Thiếu đơn vị] Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1
- Trạng thái kiểm máy: **trượt** — M3: k: nhãn không lấy từ tài liệu; k: đơn vị "" ngoài bảng quy đổi; u_ch1: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F016 · F016 — Đánh giá độ không đảm bảo đo
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/fc59c150547d968e3800855b2ba15a99`
- Công thức trích nguyên văn: `u_{amb}=\frac{U_{amb}}{k}`
- Biểu thức tính: `(u_amb)/(k)` · đơn vị kết quả: `—`
- Định nghĩa biến: `k` [Thiếu đơn vị] Thiếu ý nghĩa; `u_amb` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: k: nhãn không lấy từ tài liệu; k: đơn vị "" ngoài bảng quy đổi; u_amb: nhãn không lấy từ tài liệu; u_amb: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F017 · F017 — Thành phần này lấy từ thực nghiệm để có được độ tái lặp lại của chuẩn
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/e4208cdf22e8719b703ebfc403955489`
- Công thức trích nguyên văn: `u_{stability}=\frac{driffvalue}{\sqrt{3}}`
- Biểu thức tính: `(driffvalue)/(sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `driffvalue` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: driffvalue: nhãn không lấy từ tài liệu; driffvalue: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F018 · F018 — Đánh giá độ không đảm bảo đo
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/4843a34e9aae01c71a4a0b650d52f09d`
- Công thức trích nguyên văn: `u_{ch}=\sqrt{u_{ch1}^{2}+u_{amb}^{2}+u_{stability}^{2}}`
- Biểu thức tính: `sqrt(u_ch1**(2)+u_amb**(2)+u_stability**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_amb` [Thiếu đơn vị] Thiếu ý nghĩa; `u_ch1` [Thiếu đơn vị] Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1; `u_stability` [Thiếu đơn vị] Thành phần này lấy từ thực nghiệm để có được độ tái lặp lại của chuẩn
- Trạng thái kiểm máy: **trượt** — M3: u_amb: nhãn không lấy từ tài liệu; u_amb: đơn vị "" ngoài bảng quy đổi; u_ch1: đơn vị "" ngoài bảng quy đổi; u_stability: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F019 · F019 — Được lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/f1b757fd404abe9fb513e257d5fab749`
- Công thức trích nguyên văn: `u_{1}=a+b×p`
- Biểu thức tính: `a+b*p` · đơn vị kết quả: `—`
- Định nghĩa biến: `a` [Thiếu đơn vị] Khối lượng riêng của không khí được tính theo công thức sau:; `b` [Thiếu đơn vị] Giá trị của hệ số a, b được tìm bằng phương pháp bình phương cực tiểu; `p` [1/°C] Hệ số dãn nở nhiệt của píttông chuẩn
- Trạng thái kiểm máy: **trượt** — M3: a: đơn vị "" ngoài bảng quy đổi; b: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F026 · F026 — Nhiệt độ píttông/xylanh được đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng 1 °C và độ không đảm bảo đo có thể được lấy bằng Ut = 2 °C
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/3bf33a52f919687766785b5d1d919474`
- Công thức trích nguyên văn: `u_{5}=p×\left( α_{p,c}+α_{c,c} \right)×\frac{U_{t}}{\sqrt{2}}`
- Biểu thức tính: `p*(alpha_p_c+alpha_c_c)*(u_t)/(sqrt(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `alpha_c_c` [Thiếu đơn vị] Thiếu ý nghĩa; `alpha_p_c` [Thiếu đơn vị] Thiếu ý nghĩa; `p` [1/°C] Hệ số dãn nở nhiệt của píttông chuẩn; `u_t` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: alpha_c_c: nhãn không lấy từ tài liệu; alpha_c_c: đơn vị "" ngoài bảng quy đổi; alpha_p_c: nhãn không lấy từ tài liệu; alpha_p_c: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F027 · F027 — Độ không đảm bảo đo của hệ số dãn nở nhiệt của píttông/xylanh có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C, tính theo công thức
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/225b78a08752f72423af543c0fd3c1b8`
- Công thức trích nguyên văn: `u_{6}=p_{c}×\left( α_{p,c}+α_{c,c} \right)×\frac{\Delta}{2}`
- Biểu thức tính: `p_c*(alpha_p_c+alpha_c_c)*(delta)/(2)` · đơn vị kết quả: `—`
- Định nghĩa biến: `alpha_c_c` [Thiếu đơn vị] Thiếu ý nghĩa; `alpha_p_c` [Thiếu đơn vị] Thiếu ý nghĩa; `delta` [Thiếu đơn vị] Thiếu ý nghĩa; `p_c` [1/°C] Hệ số dãn nở nhiệt của píttông chuẩn
- Trạng thái kiểm máy: **trượt** — M3: alpha_c_c: nhãn không lấy từ tài liệu; alpha_c_c: đơn vị "" ngoài bảng quy đổi; alpha_p_c: nhãn không lấy từ tài liệu; alpha_p_c: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F028 · F028 — Đánh giá độ không đảm bảo đo
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/c90ce6034d26ed5e38e8de81a9955c31`
- Công thức trích nguyên văn: `u_{7}=\frac{p_{c}}{g}×\frac{U_{g}}{3}`
- Biểu thức tính: `(p_c)/(g)*(u_g)/(3)` · đơn vị kết quả: `—`
- Định nghĩa biến: `g` [m/s2] [0,000 005 9 × sin2(2θ)]} – 0,000 003 086 × h0 |  |; `p_c` [1/°C] Hệ số dãn nở nhiệt của píttông chuẩn; `u_g` [Thiếu đơn vị] Ug = 1.10-5 g
- Trạng thái kiểm máy: **trượt** — M3: u_g: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F030 · F030 — Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng tối đa bằng Uh = 2 mm, tính theo công thức
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/97dd0396d5403d848df2ad8e29acd420`
- Công thức trích nguyên văn: `u_{9}=ρ_{f}×g×\frac{U_{\Delta h}}{k}`
- Biểu thức tính: `rho_f*g*(u_deltah)/(k)` · đơn vị kết quả: `—`
- Định nghĩa biến: `g` [m/s2] Giá trị gia tốc tại nơi kiểm định; `k` [Thiếu đơn vị] Thiếu ý nghĩa; `rho_f` [Thiếu đơn vị] Thiếu ý nghĩa; `u_deltah` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: k: nhãn không lấy từ tài liệu; k: đơn vị "" ngoài bảng quy đổi; rho_f: nhãn không lấy từ tài liệu; rho_f: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F033 · Độ phân giải theo phân bố tam giác — QTKĐ 1.160
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/0d6bba08af00742febde6b54e62e611c`
- Công thức trích nguyên văn: `u_{r}=\frac{r}{\sqrt{6}}`
- Biểu thức tính: `r/sqrt(6)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `r` [Pa] Độ phân giải r
- Trạng thái kiểm máy: **trượt** — M3: r: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F034 · Độ phân giải theo phân bố chữ nhật — QTKĐ 1.160
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/07f534a55ef45e28c8701199fca3ba14`
- Công thức trích nguyên văn: `u_{r}=\frac{r}{\sqrt{3}}`
- Biểu thức tính: `r/sqrt(3)` · đơn vị kết quả: `Pa`
- Định nghĩa biến: `r` [Pa] Độ phân giải r
- Trạng thái kiểm máy: **trượt** — M3: r: đơn vị không lấy từ tài liệu; đơn vị kết quả không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F036 · F036 — Công thức tính độ không đảm bảo đo uf0 như sau
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/dd73e391864cc873cb238411a3c28e27`
- Công thức trích nguyên văn: `u_{f0}=\frac{f_{0}}{2\sqrt{3}}`
- Biểu thức tính: `(f_0)/(2*sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `f_0` [Thiếu đơn vị] Độ lệch “0” cần được xác định với mỗi chu kỳ đo bao gồm cả chu trình đo khi tăng và giảm áp suất. Các giá trị độ lệch “0” được tính như sau
- Trạng thái kiểm máy: **trượt** — M3: f_0: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F044 · F044 — Công thức tính độ không đảm bảo đo ub như sau
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/0a65e90d6137c6dd145977a44a87bc5f`
- Công thức trích nguyên văn: `u_{b}=\frac{b_{mean,j}}{2\sqrt{3}}`
- Biểu thức tính: `(b_mean_j)/(2*sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `b_mean_j` [Thiếu đơn vị] Độ không đảm bảo đo do độ tái lặp lại được xác định như sau
- Trạng thái kiểm máy: **trượt** — M3: b_mean_j: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F046 · F046 — Công thức tính độ không đảm bảo đo uh như sau
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/e54e47186bee575fd5ddf4f0cf245fc3`
- Công thức trích nguyên văn: `u_{h}=\frac{h_{mean,j}}{2\sqrt{3}}`
- Biểu thức tính: `(h_mean_j)/(2*sqrt(3))` · đơn vị kết quả: `—`
- Định nghĩa biến: `h_mean_j` [Thiếu đơn vị] Độ không đảm bảo đo do độ hồi sai được xác định như sau
- Trạng thái kiểm máy: **trượt** — M3: h_mean_j: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F048 · F048 — Độ không đảm bảo đo mở rộng (được đánh giá theo hướng dẫn tại Phụ lục D)
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/3474711b6ef12b8c3fbcc4d20f6bc655`
- Công thức trích nguyên văn: `u_{c}=\sqrt{u_{a}^{2}+u_{c}^{2}+u_{bk}^{2}}`
- Biểu thức tính: `sqrt(u_a**(2)+u_c**(2)+u_bk**(2))` · đơn vị kết quả: `—`
- Định nghĩa biến: `u_a` [Thiếu đơn vị] Thiếu ý nghĩa; `u_bk` [Thiếu đơn vị] Thiếu ý nghĩa; `u_c` [Thiếu đơn vị] Độ không đảm bảo đo mở rộng (được đánh giá theo hướng dẫn tại Phụ lục D)
- Trạng thái kiểm máy: **trượt** — M3: u_a: nhãn không lấy từ tài liệu; u_a: đơn vị "" ngoài bảng quy đổi; u_bk: nhãn không lấy từ tài liệu; u_bk: đơn vị "" ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.; M6: Trong danh sách chặn (nghi sai): uc xuất hiện ở cả hai vế: trong căn phải là uch (độ không đảm bảo của chuẩn).
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F049 · F049 — Độ không đảm bảo đo mở rộng (được đánh giá theo hướng dẫn tại Phụ lục D)
- Mở trên giao diện: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/c34bb9dd4c18636a506d3d22c488a1a5`
- Công thức trích nguyên văn: `U_{c}=k×u_{c}`
- Biểu thức tính: `k*u_c` · đơn vị kết quả: `—`
- Định nghĩa biến: `k` [Thiếu đơn vị] Thiếu ý nghĩa; `u_c` [Thiếu đơn vị] Độ không đảm bảo đo mở rộng (được đánh giá theo hướng dẫn tại Phụ lục D)
- Trạng thái kiểm máy: **trượt** — M3: k: nhãn không lấy từ tài liệu; k: đơn vị "" ngoài bảng quy đổi; u_c: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.005_2013`

#### F002 · F002 — Xác định giá trị trung bình số đọc nhiệt độ trên nhiệt ẩm kế cần kiểm định
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.005_2013/122ec7e8326246353533a5e1042d449f`
- Công thức trích nguyên văn: `\overline{x_{c}}= \frac{\sum_{i=1}^{n}{x_{i}}}{n}`
- Biểu thức tính: `mean(x)` · đơn vị kết quả: `—`
- Định nghĩa biến: `x` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: x: nhãn không lấy từ tài liệu; x: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F007 · F007 — Xác định giá trị trung bình số đọc nhiệt độ trên nhiệt ẩm kế cần kiểm định
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.005_2013/8e371362aff99fadfe72c76630c88140`
- Công thức trích nguyên văn: `\overline{x_{c}}= \frac{\sum_{i=1}^{n}{x_{i}}}{n}`
- Biểu thức tính: `mean(x)` · đơn vị kết quả: `—`
- Định nghĩa biến: `x` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: x: nhãn không lấy từ tài liệu; x: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.018_2014`

#### F003 · F003 — Xác định giá trị trung bình số đọc nhiệt độ chuẩn theo biểu thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.018_2014/111ea606ebe2af457ebc95b5b014ca48`
- Công thức trích nguyên văn: `\overline{x_{c}}= \frac{\sum_{i=1}^{n}{x_{i}}}{n}`
- Biểu thức tính: `mean(x)` · đơn vị kết quả: `—`
- Định nghĩa biến: `x` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: x: nhãn không lấy từ tài liệu; x: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F007 · F007 — Xác định giá trị trung bình số đọc nhiệt độ hoặc điện trở của nhiệt kế cần kiểm theo biểu thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.018_2014/5f16e23d233552030d6bbc513474bc0f`
- Công thức trích nguyên văn: `\overline{R_{k}}= \frac{\sum_{i=5}^{n}{R_{ki}}}{n}`
- Biểu thức tính: `mean(r_k)` · đơn vị kết quả: `—`
- Định nghĩa biến: `r_k` [Thiếu đơn vị] Số đọc điện trở của nhiệt kế cần kiểm tại lần đo thứ i (i= $\overline{1,n}$ )
- Trạng thái kiểm máy: **trượt** — M3: r_k: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F011 · F011 — Tính điện trở chuẩn ứng với nhiệt độ thể hiện trên chuẩn
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.018_2014/a65b2461f4f697f1e8575149ded663d7`
- Công thức trích nguyên văn: `R_{c}=R_{0}\left( 1+A×t+B×t^{2}-C×t^{3}(t-100) \right)`
- Biểu thức tính: `r_0*(1+a*t+b*t**(2)-c*t**(3)*(t-100))` · đơn vị kết quả: `—`
- Định nghĩa biến: `a` [Thiếu đơn vị] Các hệ số chuẩn với:; `b` [Thiếu đơn vị] Các hệ số chuẩn với:; `c` [Thiếu đơn vị] Các hệ số chuẩn với:; `r_0` [Thiếu đơn vị] Thiếu ý nghĩa; `t` [°C] Giá trị nhiệt độ đo được trên nhiệt kế chuẩn
- Trạng thái kiểm máy: **trượt** — M3: a: đơn vị "" ngoài bảng quy đổi; b: đơn vị "" ngoài bảng quy đổi; c: đơn vị "" ngoài bảng quy đổi; r_0: nhãn không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F012 · F012 — Xác định sai số đo điện trở tại điểm kiểm tra theo biểu thức
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.018_2014/814fca7dd8263cab42aca4029333d819`
- Công thức trích nguyên văn: `\Delta R=\overline{R_{k}}-R_{C}`
- Biểu thức tính: `r_k_tb-r_c` · đơn vị kết quả: `—`
- Định nghĩa biến: `r_c` [Thiếu đơn vị] Giá trị điện trở chuẩn xác định theo IEC 751; `r_k_tb` [Thiếu đơn vị] Giá trị trung bình số đọc nhiệt độ hoặc điện trở của nhiệt kế cần kiểm
- Trạng thái kiểm máy: **trượt** — M3: r_c: đơn vị "" ngoài bảng quy đổi; r_k_tb: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.021_2014`

#### F002 · F002 — Xác định giá trị trung bình số đọc nhiệt độ chuẩn theo biểu thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.021_2014/136767572f391e5ee89d0fa9540d03ac`
- Công thức trích nguyên văn: `\overline{x_{c}}= \frac{\sum_{i=1}^{n}{x_{i}}}{n}`
- Biểu thức tính: `mean(x)` · đơn vị kết quả: `—`
- Định nghĩa biến: `x` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: x: nhãn không lấy từ tài liệu; x: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F005 · F005 — Sức nhiệt điện động của cặp nhiệt ở t °C khi giữ nhiệt độ đầu tự do tại
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.021_2014/ccd819468865b3060f9f978757db7822`
- Công thức trích nguyên văn: `\overline{E_{bk}}= \frac{\sum_{i=5}^{n}{E_{bki}}}{n}`
- Biểu thức tính: `mean(e_bk)` · đơn vị kết quả: `—`
- Định nghĩa biến: `e_bk` [Thiếu đơn vị] Số đọc sức nhiệt điện động của nhiệt kế cần kiểm tại lần đo thứ i (i = )
- Trạng thái kiểm máy: **trượt** — M3: e_bk: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.037_2021`

#### F001 · F001 — Xác định định dung tích làm việc của bình phân ly theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.037_2021/769ce0e9bb5de32f41798574abc2bb59`
- Công thức trích nguyên văn: `V_{pl}=500- V_{\text{đ}}`
- Biểu thức tính: `500-v_d` · đơn vị kết quả: `mL`
- Định nghĩa biến: `v_d` [mL] Thể tích của lượng nước còn lại trong ống đong
- Trạng thái kiểm máy: **trượt** — M4: hằng số 500 có thể mang đơn vị ẩn, không kiểm được
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.044_2015`

#### F001 · F001 — Lần lượt thiết lập tần số trên máy phát tần số chuẩn theo các điểm tốc độ cần kiểm tra. Tần số được xác định dựa trên tốc độ cần kiểm tra
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.044_2015/47c933df94371ee5e25443ffb3d43cc6`
- Công thức trích nguyên văn: `f=\frac{v_{c}}{60} , Hz`
- Biểu thức tính: `(v_c)/(60)` · đơn vị kết quả: `Hz`
- Định nghĩa biến: `v_c` [r/min] Tốc độ
- Trạng thái kiểm máy: **trượt** — M4: hằng số 60 có thể mang đơn vị ẩn, không kiểm được
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.062_2016`

#### F001 · F001 — Tính lưu lượng bằng tỷ số giữa lượng chất lỏng tính theo số chỉ của cột đo xăng dầu và thời gian chảy theo công thức
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.062_2016/b13c7cd72a6151b5e140ae479ea75e81`
- Công thức trích nguyên văn: `Q=(V_{FD}×60)/`
- Biểu thức tính: `(v_fd*60)/t` · đơn vị kết quả: `L/min`
- Định nghĩa biến: `t` [s] Thời gian cấp phát; `v_fd` [L] Thể tích hiển thị tại cột đo xăng dầu
- Trạng thái kiểm máy: **trượt** — M4: hằng số 60 có thể mang đơn vị ẩn, không kiểm được
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F003 · F003 — Độ lệch thể tích quy định nhỏ nhất
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.062_2016/3e92273a635aca97b0222ae6d3bf6f93`
- Công thức trích nguyên văn: `E_{min}=0,01×V_{min}`
- Biểu thức tính: `0.01*v_min` · đơn vị kết quả: `L`
- Định nghĩa biến: `v_min` [L] Lượng cấp phát tối thiểu
- Trạng thái kiểm máy: **trượt** — M4: hệ số thang lệch 100 lần so với đơn vị kết quả "L" (đơn vị biến, hệ số 100 của %, hoặc hệ số đổi đơn vị)
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.085_2017`

#### F003 · F003 — Sai số của khoảng giữa hai vạch dấu kiểm tra được tính theo công thức
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.085_2017/f5e4906331e4550cc4830333a3331d88`
- Công thức trích nguyên văn: `\Delta_{ij}=\left( V_{ni}- V_{nj} \right)-(V_{i}- V_{j})`
- Biểu thức tính: `(v_ni-v_nj)-(v_i-v_j)` · đơn vị kết quả: `cm3`
- Định nghĩa biến: `v_i` [cm3] Dung tích thực quy ước của phương tiện đo tại vạch dấu “i” và “j” tương ứng; `v_j` [cm3] Thiếu ý nghĩa; `v_ni` [cm3] Dung tích danh định của phương tiện đo tại vạch dấu “i” và “j” tương ứng; `v_nj` [cm3] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: v_j: nhãn không lấy từ tài liệu; v_nj: nhãn không lấy từ tài liệu; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.092_2017`

#### F002 · F002 — Giá trị trung bình số đọc nhiệt độ của nhiệt kế chuẩn được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.092_2017/98d18738ff03113866d8940397854309`
- Công thức trích nguyên văn: `\overline{x_{c}}= \frac{\sum_{i=1}^{n}{x_{i}}}{n}`
- Biểu thức tính: `mean(x)` · đơn vị kết quả: `—`
- Định nghĩa biến: `x` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: x: nhãn không lấy từ tài liệu; x: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

### `QTKĐ_1.106_2018`

#### F007 · F007 — Giá trị trung bình số đọc nhiệt độ của nhiệt kế chuẩn được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.106_2018/ce986aa8bce9870eceeede8b834497d0`
- Công thức trích nguyên văn: `\overline{x_{c}}= \frac{\sum_{i=1}^{n}{x_{i}}}{n}`
- Biểu thức tính: `mean(x)` · đơn vị kết quả: `—`
- Định nghĩa biến: `x` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: x: nhãn không lấy từ tài liệu; x: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

#### F012 · F012 — Giá trị trung bình số đọc nhiệt độ của nhiệt kế chuẩn được tính theo công thức sau
- Mở trên giao diện: `#cong-thuc/QTKĐ_1.106_2018/54de36902364c0d06c4f3f1c7b3fb12d`
- Công thức trích nguyên văn: `\overline{x_{c}}= \frac{\sum_{i=1}^{n}{x_{i}}}{n}`
- Biểu thức tính: `mean(x)` · đơn vị kết quả: `—`
- Định nghĩa biến: `x` [Thiếu đơn vị] Thiếu ý nghĩa
- Trạng thái kiểm máy: **trượt** — M3: x: nhãn không lấy từ tài liệu; x: đơn vị "" ngoài bảng quy đổi; đơn vị kết quả "" thiếu hoặc ngoài bảng quy đổi; M4: Chưa kiểm được vì M3 trượt.
- Trạng thái duyệt: `pending_review` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)
- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn thấy căn cứ rõ ràng, không nới luật M1–M6.

## 3. Bản nháp không có biểu thức (ký hiệu / chưa chuyển được)

Các bản nháp này không nên duyệt để tính: phần lớn chỉ là ký hiệu rời (không có dấu `=`) hoặc biểu thức chưa chuyển được. Quản trị có thể bỏ qua hàng loạt bằng menu ⋯ → **Bỏ qua các công thức chỉ là ký hiệu**.

| Tài liệu | Chưa có biểu thức | Không có dấu `=` | Chưa chạy kiểm máy |
|---|---:|---:|---:|
| `2023._QTKD_1.190_2023_DPI_610_ND_24.01.24` | 16 | 3 | 0 |
| `QTHC_1.024_2021` | 45 | 29 | 0 |
| `QTKD_1.061_2021_ND_V2` | 3 | 3 | 0 |
| `QTKD_1.063_2021_BPL` | 2 | 2 | 0 |
| `QTKD_1.071_2022_FINAL` | 25 | 23 | 0 |
| `QTKD_1.159_2021_ND_FINAL` | 190 | 143 | 0 |
| `QTKD_1.160_2021_ND_FINAL` | 25 | 3 | 0 |
| `QTKĐ_1.005_2013` | 9 | 9 | 0 |
| `QTKĐ_1.018_2014` | 9 | 9 | 0 |
| `QTKĐ_1.021_2014` | 1 | 0 | 0 |
| `QTKĐ_1.037_2021` | 2 | 2 | 0 |
| `QTKĐ_1.044_2015` | 2 | 2 | 0 |
| `QTKĐ_1.085_2017` | 1 | 0 | 0 |
| `QTKĐ_1.092_2017` | 8 | 8 | 0 |
| `QTKĐ_1.106_2018` | 58 | 54 | 0 |
| `QTKĐ_1.107_2018` | 2 | 1 | 0 |
| `QTKĐ_1.139_2020` | 8 | 5 | 0 |
| `QTKĐ_1.140_2020` | 2 | 2 | 0 |
| `QTKĐ_1.141_2020` | 1 | 1 | 0 |
| `QTKĐ_1.158_2021` | 4 | 4 | 0 |
| `QTKĐ_1.197_2024` | 8 | 7 | 0 |
| `QTKĐ_1.205_2024` | 4 | 4 | 0 |
| `QTKĐ_1.213_2025` | 7 | 7 | 0 |

## 4. Trường hợp chưa đủ căn cứ đáng lưu ý

- Tài liệu ghi đơn vị mơ hồ/sai (ví dụ `kg/cm3`, `kPa/MPa` không kèm dải đo cụ thể): analyzer chỉ chọn đơn vị đầu tiên khi các lựa chọn cùng loại đại lượng và hợp lệ; không tự sửa `kg/cm3` thành `kg/m3`.
- Hằng số đổi đơn vị như `60`, `500` hoặc hệ số `0,01` bị M4 coi là hằng số có đơn vị ẩn/hệ số thang lệch: giữ nguyên luật, owner quyết định duyệt tay sau khi đối chiếu nguồn và thêm ca thử.
- Công thức nằm trong danh sách chặn nghi sai (M6) không được đề nghị duyệt dù sửa được nhãn/đơn vị.
- Công thức chỉ có lời văn (prose-rule) hoặc tài liệu `.doc` chưa có Markdown/authored draft: cần bổ sung bản nháp có định vị nguồn trước khi duyệt.
