# Danh sách duyệt công thức: 7 QTKĐ áp suất

Ngày 2026-12-14. Đọc từ bản sao kho công thức trên máy chủ (`.formula-registry/registry.sqlite3`); **không đổi trạng thái công thức nào**. Mọi công thức dưới đây đang ở trạng thái chờ duyệt.

## Duyệt ở đâu

Mở `http://<máy chủ>:3000`, đăng nhập tài khoản quản trị → **Tài liệu** → chọn tài liệu → tab **Công thức và phê duyệt**. Mỗi công thức bên dưới có đoạn `#cong-thuc/...`: dán vào sau địa chỉ (`http://<máy chủ>:3000/#cong-thuc/...`) để mở thẳng công thức đó.

Muốn duyệt, mỗi công thức cần đủ năm bước: công thức, cách tính, đại lượng (có đơn vị), điều kiện, một ca thử. Công thức "bỏ qua" thì bấm ✕. QTKĐ 1.016 (áp kế chuẩn hiện số và lò xo, 2014) không có công thức nào trong kho nên không nằm trong danh sách.

## Tổng hợp

| QTKĐ | Thiết bị | Tổng | Khớp | Thiếu đơn vị | Nghi sai | Cần gõ tay | Bỏ qua |
|---|---|---|---|---|---|---|---|
| 1.061 | Van an toàn | 3 | 3 | 0 | 0 | 0 | 0 |
| 1.062 | Bàn tạo áp | 3 | 3 | 0 | 0 | 0 | 0 |
| 1.063 | Bình phân ly | 2 | 2 | 0 | 0 | 0 | 0 |
| 1.071 | Áp kế pít tông H3000 | 12 | 3 | 4 | 0 | 0 | 5 |
| 1.159 | Áp kế pít tông | 67 | 1 | 3 | 12 | 40 | 11 |
| 1.160 | Áp kế chuẩn hiện số và lò xo | 46 | 8 | 7 | 7 | 24 | 0 |
| 1.190 | DPI 610 | 47 | 25 | 2 | 7 | 13 | 0 |
| **Cộng** | | **180** | **45** | **16** | **26** | **77** | **16** |

"Khớp" là biểu thức, biến và đơn vị đang lưu khớp chữ trong tài liệu theo đọc đối chiếu của Claude, chưa phải xác nhận đo lường.

## Nên duyệt trước (khớp, có câu đo dùng)

- QTKĐ 1.190 F005 (`190-dP`, khớp): `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/f400fe76b8680c66be115e70b7c6eed4`
- QTKĐ 1.061 F001 (`061-dP`, khớp): `#cong-thuc/QTKD_1.061_2021_ND_V2/eba5b23131226b500f7e841aa494c3be`
- QTKĐ 1.062 P003 (`062-tutap`, khớp): `#cong-thuc/QTKD_1.062_2021_ND/be527ace689ee5980e61acc77fd14d12`
- QTKĐ 1.063 F001 (`063-Vpl`, khớp): `#cong-thuc/QTKD_1.063_2021_BPL/59a5959e64907aec2f284c7fe4b33c9d`
- QTKĐ 1.071 F013 (`071-tb`, thiếu đơn vị): `#cong-thuc/QTKD_1.071_2022_FINAL/8eeee80d2a6717853d1b7f2856a39cc8`
- QTKĐ 1.071 F033 (`071-rel`, thiếu đơn vị): `#cong-thuc/QTKD_1.071_2022_FINAL/9f39ff8518ba2523f0f1f6452d3630df`

## Cần người đo lường quyết trước khi duyệt (nghi sai ở tài liệu)

| QTKĐ | Công thức | Vấn đề |
|---|---|---|
| 1.190 | F003 | Cả số hạng ẩm cũng bị chia 1000 (tử 3,484 4·Pat tính theo Pa): hiệu chính ẩm gần như mất, ρa lệch khoảng 0,5 %. Gợi ý tự động còn đọc "3,484 4" thành 3,484 × 4: nếu duyệt phải gõ tay 3.4844. |
| 1.190 | F012 | Mẫu số ghi nΣ{x² − (Σx)²}; chuẩn là nΣx² − (Σx)². |
| 1.190 | F013 | Mẫu số ghi nΣ{x² − (Σx)²}; chuẩn là nΣx² − (Σx)². |
| 1.190 | F014 | Thiếu bình phương: phải là Σ(y − a − bx)² / (n − 2). |
| 1.190 | F040 | Ghi max{b_up − b_down}; đại lượng là giá trị lớn nhất của hai chiều, khả năng thiếu dấu phẩy. |
| 1.190 | F044 | Ghi max{b_up − b_down}; đại lượng là giá trị lớn nhất của hai chiều, khả năng thiếu dấu phẩy. |
| 1.190 | F049 | uc xuất hiện ở cả hai vế: trong căn phải là uch (độ không đảm bảo của chuẩn). |
| 1.159 | F011 | Tài liệu viết P×A0×(g0/g)×(…): vế phải ra lực (N), không ra kg (thiếu chia cho gia tốc); tài liệu còn ghi đơn vị A0 là Pa và khối lượng riêng là kg/cm3. Ca đo D31/H17 tính đúng theo chữ tài liệu (ra khoảng 100 "kg" thay vì khoảng 10 kg). KHÔNG duyệt trước khi người đo lường xác nhận. |
| 1.159 | F027 | Với Pa tính bằng hPa như tài liệu ghi, hệ số đúng là 0,34848 chứ không phải 3,4848: tính theo tài liệu ra khoảng 12 kg/m3 thay vì 1,2 kg/m3. |
| 1.159 | F050 | Số trừ ghi ΣX·ΣY², bình phương tối thiểu chuẩn là ΣX·ΣXY. |
| 1.159 | F051 | Ghi nΣX·ΣY, chuẩn là nΣXY. |
| 1.159 | F067 | u1 = p0,s + u(ps)/ps × p: cần đối chiếu (thành phần cố định + tỉ lệ); người đo lường xác nhận ký hiệu p0,s. |
| 1.159 | F070 | Tài liệu nối hai thừa số bằng dấu cộng; các thành phần tương ứng ở F105-F109 và QTKĐ 1.160/1.190 là phép nhân. |
| 1.159 | F072 | Tài liệu nối hai thừa số bằng dấu cộng; các thành phần tương ứng ở F105-F109 và QTKĐ 1.160/1.190 là phép nhân. |
| 1.159 | F074 | Tài liệu nối hai thừa số bằng dấu cộng; các thành phần tương ứng ở F105-F109 và QTKĐ 1.160/1.190 là phép nhân. |
| 1.159 | F097 | u12: nhân A0s·k/Ms với U(ρf)/k khó khớp thứ nguyên với áp suất; người đo lường xác nhận. |
| 1.159 | F105 | Nối bằng dấu cộng, cần là phép nhân (so u2 của QTKĐ 1.190). |
| 1.159 | F114 | Chia Δt cho √2, trong khi F078 (cùng loại, phía chuẩn) chia 2: xác nhận hệ số. |
| 1.159 | F127 | Tổng i = 16..25 đặt tên u_s, trong khi F128 cộng u_s và u_t: khả năng phải là u_t. |
| 1.160 | F003 | Cả số hạng ẩm cũng bị chia 1000 (tử 3,484 4·Pat tính theo Pa): hiệu chính ẩm gần như mất, ρa lệch khoảng 0,5 %. Gợi ý tự động còn đọc "3,484 4" thành 3,484 × 4: nếu duyệt phải gõ tay 3.4844. |
| 1.160 | F011 | Mẫu số ghi nΣ{x² − (Σx)²}; chuẩn là nΣx² − (Σx)². |
| 1.160 | F012 | Mẫu số ghi nΣ{x² − (Σx)²}; chuẩn là nΣx² − (Σx)². |
| 1.160 | F013 | Thiếu bình phương: phải là Σ(y − a − bx)² / (n − 2). |
| 1.160 | F039 | Ghi max{b_up − b_down}; đại lượng là giá trị lớn nhất của hai chiều, khả năng thiếu dấu phẩy. |
| 1.160 | F043 | Ghi max{b_up − b_down}; đại lượng là giá trị lớn nhất của hai chiều, khả năng thiếu dấu phẩy. |
| 1.160 | F048 | uc xuất hiện ở cả hai vế: trong căn phải là uch (độ không đảm bảo của chuẩn). |

## Lỗi của bộ gợi ý cần biết (chưa sửa)

- Số có khoảng trắng nhóm chữ số ("3,484 4", "1 000", "0,002 52") bị tách thành hai thừa số: **đã sửa** (bấm "Phân tích lại" sau khi triển khai bản sửa; biểu thức đã lưu không tự đổi).
- `u_{x}(p)` bị hiểu là nhân với p; `cos`, `e^`, `rad` bị hiểu là biến.
- Vì vậy chỉ bấm "Phân tích lại" khi ô biểu thức đang trống, và đọc lại biểu thức trước khi duyệt.

## Chi tiết

### QTKĐ 1.061 — Van an toàn

#### F001 · `eba5b231` · khớp

- Mở: `#cong-thuc/QTKD_1.061_2021_ND_V2/eba5b23131226b500f7e841aa494c3be`
- Mục: 6.3 Kiểm tra đo lường (dòng 252 của Markdown)
- Biểu thức trích: `pm-pcd`, kết quả [Pa]
- Biến: pm [Pa] Áp suất mở van, pcd [Pa] Áp suất chỉnh đặt
- Nhận xét: Đúng ký hiệu và đơn vị Pa.
- Câu đo dùng (061-dP): D01, D02, D03, D04, H10. Ca thử (đáp án theo đơn vị cơ sở của công thức): D01: pm = 41 bar, pcd = 40 bar → 100000; D02: pm = 4.13 bar, pcd = 4 bar → 13000

```text
Sai số của áp suất chỉnh đặt được xác định theo công thức sau:
|  | $\Delta P_{cd} = P_{m} - P_{cd}$ |  |
| --- | --- | --- |
trong đó:
$\Delta P_{cd}$ - sai số của áp suất chỉnh đặt, Pa;
$P_{cd}$ - áp suất chỉnh đặt, Pa;
$P_{m}$ - áp suất mở van, Pa.
```

#### P001 · `0867c395` · khớp

- Mở: `#cong-thuc/QTKD_1.061_2021_ND_V2/0867c395530ac6cb2061276d70550a09`
- Mục: 6.2 Kiểm tra kỹ thuật (dòng 196 của Markdown)
- Biểu thức trích: `1.5*pmax`, kết quả [Pa]
- Biến: pmax [Pa] Áp suất lớn nhất theo thiết kế
- Nhận xét: Công thức gõ từ lời văn: áp suất thử độ kín = 1,5 lần áp suất lớn nhất theo thiết kế.
- Câu đo dùng: không

```text
- Tiến hành kiểm tra độ kín và tính chịu tải của van ở áp suất bằng 1,5 lần áp suất lớn nhất theo thiết kế và tiến hành hiệu chỉnh đặt lại áp suất chỉnh đặt của van cần kiểm định;
- Đối với các van có hệ thống xả kín thì đầu ra cũng phải thử ở áp suất 1,5 lần áp suất lớn nhất theo thiết kế;
```

#### P002 · `fd4529ed` · khớp

- Mở: `#cong-thuc/QTKD_1.061_2021_ND_V2/fd4529edc01134bc7a840db0d151824b`
- Mục: 6.3 Kiểm tra đo lường (dòng 264 của Markdown)
- Biểu thức trích: `max(0.03*pcd,15000)`, kết quả [Pa]
- Biến: pcd [Pa] Áp suất chỉnh đặt
- Nhận xét: Gõ từ lời văn: ±3 % áp suất chỉnh đặt, không nhỏ hơn ±0,15 bar (= 15000 Pa).
- Câu đo dùng: không

```text
Giá trị cho phép của sai số áp suất chỉnh đặt bằng ± 3% áp suất chỉnh đặt của van nhưng không nhỏ hơn ± 0,15 bar.
```

### QTKĐ 1.062 — Bàn tạo áp

#### P001 · `35d0914b` · khớp

- Mở: `#cong-thuc/QTKD_1.062_2021_ND/35d0914b90d4531d8b70c865d3625e3a`
- Mục: 5.2 Kiểm tra kỹ thuật (dòng 189 của Markdown)
- Biểu thức trích: `pmax/10`, kết quả [Pa]
- Biến: pmax [Pa] Giới hạn áp suất làm việc tối đa
- Nhận xét: Gõ từ lời văn: 1/10 giới hạn áp suất làm việc lớn nhất.
- Câu đo dùng: không

```text
- Dùng bơm tạo áp phụ tạo áp suất đến 1/10 giới hạn áp suất làm việc lớn nhất, khoá van thông với bơm tạo áp phụ (nếu có).
```

#### P002 · `2c18b6c5` · khớp

- Mở: `#cong-thuc/QTKD_1.062_2021_ND/2c18b6c57cfa2efbc380e6920eac8869`
- Mục: 5.2 Kiểm tra kỹ thuật (dòng 171 của Markdown)
- Biểu thức trích: `0.2*pmax`, kết quả [Pa]
- Biến: pmax [Pa] Giới hạn áp suất làm việc tối đa
- Nhận xét: Gõ từ lời văn: không vượt quá 20 % giới hạn.
- Câu đo dùng: không

```text
- Nếu bàn tạo áp được lắp đặt van an toàn bảo vệ bơm tạo áp phụ, tiếp tục nén áp suất bằng bơm phụ đến khi van an toàn xả, nhưng không tăng áp suất vượt quá 20 % giới hạn áp suất làm việc tối đa của bàn tạo áp.
- Nếu tăng tới áp suất bằng 20% giới hạn làm việc tối của bàn tạo áp mà van an toàn vẫn chưa xả thì bàn tạo áp coi như không đạt yêu cầu.
```

#### P003 · `be527ace` · khớp

- Mở: `#cong-thuc/QTKD_1.062_2021_ND/be527ace689ee5980e61acc77fd14d12`
- Mục: 5.3 Kiểm tra đo lường (dòng 209 của Markdown)
- Biểu thức trích: `0.05*pmax`, kết quả [Pa]
- Biến: pmax [Pa] Độ lớn giới hạn áp suất làm việc tối đa
- Nhận xét: Gõ từ lời văn: độ tụt áp sau 5 min không quá 5 % giới hạn.
- Câu đo dùng (062-tutap): D05, D06. Ca thử (đáp án theo đơn vị cơ sở của công thức): D05: pmax = 600 bar → 3000000; D06: pmax = 250 MPa → 12500000

```text
- Độ tụt áp sau 5 min không được vượt quá 5% giới hạn áp suất làm việc tối đa.
```

### QTKĐ 1.063 — Bình phân ly

#### F001 · `59a5959e` · khớp

- Mở: `#cong-thuc/QTKD_1.063_2021_BPL/59a5959e64907aec2f284c7fe4b33c9d`
- Mục: 5.2 Kiểm tra kỹ thuật (dòng 173 của Markdown)
- Biểu thức trích: `500-vd`, kết quả [mL]
- Biến: vd [mL] Nước còn lại trong ống đong 500 mL
- Nhận xét: Tài liệu ghi đơn vị "mL" và "ml", cùng là mililít.
- Câu đo dùng (063-Vpl): D07, D35, D38, H13. Ca thử (đáp án theo đơn vị cơ sở của công thức): D07: v_d = 12 mL → 488; H13: v_d = 35 mL → 465

```text
- Xác định định dung tích làm việc của bình phân ly theo công thức sau:
$ V_{pl}=500- V_{\text{đ}} $ [1]
Trong đó:
$ V_{pl} $ - dung tích làm việc của bình phân ly, mL;
$ V_{\text{đ}} $ - thể tích của lượng nước còn lại trong ống đong, ml.
```

#### P001 · `2feeeb3e` · khớp

- Mở: `#cong-thuc/QTKD_1.063_2021_BPL/2feeeb3ef9d9b3cf5d29d501c065b54d`
- Mục: 5.3 Kiểm tra đo lường (dòng 211 của Markdown)
- Biểu thức trích: `0.05*pmax`, kết quả [Pa]
- Biến: pmax [Pa] Giới hạn áp suất làm việc tối đa
- Nhận xét: Gõ từ lời văn: độ tụt áp trong 5 min không quá 5 % giới hạn.
- Câu đo dùng: không

```text
- Độ tụt áp suất trong bình phân ly trong 5 min không được vượt quá 5% giới hạn áp suất làm việc tối đa.
```

### QTKĐ 1.071 — Áp kế pít tông H3000

#### F001 · `1a277b21` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/1a277b2119ffce0d74536b407161599f`
- Mục: 5.2.3 Kiểm tra thời gian quay tự do của pít tông (dòng 261 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Trùng công thức với bản kế tiếp (cùng dòng ghi hai lần).
- Câu đo dùng: không

```text
Trong trường hợp chênh lệch nhiệt độ pít tông/xi lanh lớn hơn 3 °C so với nhiệt độ tiêu chuẩn do nhà sản xuất quy định, thời gian quay tự do được tính như sau:
$ τ=τ_{t}\frac{η_{t}}{η} $ $\tau = \tau_{t} \times \frac{\eta_{t}}{\eta}$
Trong đó:
$ τ $ - Thời gian quay tự do ở nhiệt độ tiêu chuẩn, s;
$ τ_{t} $ - Thời gian quay tự do ở nhiệt độ t, s;
$ η $ - Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn, Pa · s;
$ η_{t} $ - Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ t, Pa · s.
```

#### F002 · `3e756cf3` · khớp

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/3e756cf326c55fa2c47ddc07faa4942d`
- Mục: 5.2.3 Kiểm tra thời gian quay tự do của pít tông (dòng 261 của Markdown)
- Biểu thức trích: `tau_t*eta_t/eta`, kết quả [s]
- Biến: tau_t [s] Thời gian ở nhiệt độ t, eta_t [Pa.s] Độ nhớt tại t, eta [Pa.s] Độ nhớt tiêu chuẩn, dt [delta_degC] Độ lớn chênh nhiệt độ
- Nhận xét: Khớp. Biến dt (độ lệch nhiệt độ) là điều kiện áp dụng (> 3 °C với F002, > 2 °C với F008), không nằm trong biểu thức.
- Câu đo dùng: không

```text
Trong trường hợp chênh lệch nhiệt độ pít tông/xi lanh lớn hơn 3 °C so với nhiệt độ tiêu chuẩn do nhà sản xuất quy định, thời gian quay tự do được tính như sau:
$ τ=τ_{t}\frac{η_{t}}{η} $ $\tau = \tau_{t} \times \frac{\eta_{t}}{\eta}$
Trong đó:
$ τ $ - Thời gian quay tự do ở nhiệt độ tiêu chuẩn, s;
$ τ_{t} $ - Thời gian quay tự do ở nhiệt độ t, s;
$ η $ - Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn, Pa · s;
$ η_{t} $ - Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ t, Pa · s.
```

#### F007 · `e3ca94f3` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/e3ca94f33d75cff0a6be01e21eaf9a86`
- Mục: 5.2.4 Kiểm tra tốc độ hạ của pít tông (dòng 299 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Trùng công thức với bản kế tiếp (cùng dòng ghi hai lần).
- Câu đo dùng: không

```text
Trường hợp chênh lệch nhiệt độ pít tông so với nhiệt độ tiêu chuẩn lớn hơn 2 °C thì tốc độ hạ của pít tông tính như sau:
$ V=V_{t}\frac{η_{t}}{η} $ $V = V_{t} \times \frac{\eta_{t}}{\eta}$
Trong đó:
$ V $ - Tốc độ hạ của pít tông ở nhiệt độ tiêu chuẩn, mm/min;
$ V_{t} $ - Tốc độ hạ của pít tông ở nhiệt độ t, mm/min;
$ η $ - Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn, Pa · s;
$ η_{t} $ - Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ t, Pa · s.
```

#### F008 · `62580bd9` · khớp

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/62580bd9d9ebbeffcd1fddb0bfbb7d3d`
- Mục: 5.2.4 Kiểm tra tốc độ hạ của pít tông (dòng 299 của Markdown)
- Biểu thức trích: `vt*eta_t/eta`, kết quả [mm/min]
- Biến: vt [mm/min] Tốc độ trung bình ba lần đo tại t, eta_t [Pa.s] Độ nhớt tại t, eta [Pa.s] Độ nhớt tiêu chuẩn, dt [delta_degC] Độ lớn chênh nhiệt độ
- Nhận xét: Khớp. Biến dt (độ lệch nhiệt độ) là điều kiện áp dụng (> 3 °C với F002, > 2 °C với F008), không nằm trong biểu thức.
- Câu đo dùng: không

```text
Trường hợp chênh lệch nhiệt độ pít tông so với nhiệt độ tiêu chuẩn lớn hơn 2 °C thì tốc độ hạ của pít tông tính như sau:
$ V=V_{t}\frac{η_{t}}{η} $ $V = V_{t} \times \frac{\eta_{t}}{\eta}$
Trong đó:
$ V $ - Tốc độ hạ của pít tông ở nhiệt độ tiêu chuẩn, mm/min;
$ V_{t} $ - Tốc độ hạ của pít tông ở nhiệt độ t, mm/min;
$ η $ - Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn, Pa · s;
$ η_{t} $ - Độ nhớt động lực của môi trường truyền áp suất ở nhiệt độ t, Pa · s.
```

#### F013 · `8eeee80d` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/8eeee80d2a6717853d1b7f2856a39cc8`
- Mục: 5.3 Kiểm tra đo lường (dòng 344 của Markdown)
- Biểu thức trích: `((delta_1 + delta_2)/(2))`, kết quả [thiếu]
- Biến: delta_1 [thiếu], delta_2 [thiếu]
- Nhận xét: Công thức khớp; cần đơn vị bar cho delta_1, delta_2 và kết quả.
- Câu đo dùng (071-tb): D32. Ca thử (đáp án theo đơn vị cơ sở của công thức): D32: delta_1 = 0.02 bar, delta_2 = 0.04 bar → 0.03

```text
- Sai số trong cả 3 trường hợp nêu trên đều được xác định theo các công thức sau:
|  | $\Delta = \frac{\Delta_{1} + \Delta_{2}}{2}$ |  |
| --- | --- | --- |
|  | $\Delta_{1} = P - P_{c1}$ |  |
|  | $\Delta_{2} = P - P_{c2}$ |  |
Trong đó:
$\Delta$ $ Δ_{i} $ - Sai số đo, bar;
$\Delta_{1},\Delta_{2}$ $ Δ_{i} $ - Lần lượt là sai số đo của lần đo thứ nhất và thứ hai, bar;
$P_{c1},P_{c2}$ $ Δ_{i} $ - Lần lượt là giá trị chỉ thị trên AKC tại lần đo thứ nhất và thứ hai, bar;
$P$ $ P_{i} $ - Giá trị áp suất danh nghĩa tạo bởi H3000 tương ứng với giá trị gia tốc trọng trường tại nơi đo, bar.
```

#### F014 · `ccb65bc7` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/ccb65bc75ff60b9b764e556de4be7070`
- Mục: 5.3 Kiểm tra đo lường (dòng 346 của Markdown)
- Biểu thức trích: `p - p_c1`, kết quả [thiếu]
- Biến: p [thiếu], p_c1 [thiếu]
- Nhận xét: Công thức khớp; cần đơn vị bar cho p, p_c1/p_c2 và kết quả.
- Câu đo dùng: không

```text
| --- | --- | --- |
|  | $\Delta_{1} = P - P_{c1}$ |  |
|  | $\Delta_{2} = P - P_{c2}$ |  |
Trong đó:
$\Delta$ $ Δ_{i} $ - Sai số đo, bar;
$\Delta_{1},\Delta_{2}$ $ Δ_{i} $ - Lần lượt là sai số đo của lần đo thứ nhất và thứ hai, bar;
$P_{c1},P_{c2}$ $ Δ_{i} $ - Lần lượt là giá trị chỉ thị trên AKC tại lần đo thứ nhất và thứ hai, bar;
$P$ $ P_{i} $ - Giá trị áp suất danh nghĩa tạo bởi H3000 tương ứng với giá trị gia tốc trọng trường tại nơi đo, bar.
```

#### F015 · `af3da23f` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/af3da23fe5917c641aebbb5d44f28e34`
- Mục: 5.3 Kiểm tra đo lường (dòng 347 của Markdown)
- Biểu thức trích: `p - p_c2`, kết quả [thiếu]
- Biến: p [thiếu], p_c2 [thiếu]
- Nhận xét: Công thức khớp; cần đơn vị bar cho p, p_c1/p_c2 và kết quả.
- Câu đo dùng: không

```text
|  | $\Delta_{1} = P - P_{c1}$ |  |
|  | $\Delta_{2} = P - P_{c2}$ |  |
Trong đó:
$\Delta$ $ Δ_{i} $ - Sai số đo, bar;
$\Delta_{1},\Delta_{2}$ $ Δ_{i} $ - Lần lượt là sai số đo của lần đo thứ nhất và thứ hai, bar;
$P_{c1},P_{c2}$ $ Δ_{i} $ - Lần lượt là giá trị chỉ thị trên AKC tại lần đo thứ nhất và thứ hai, bar;
$P$ $ P_{i} $ - Giá trị áp suất danh nghĩa tạo bởi H3000 tương ứng với giá trị gia tốc trọng trường tại nơi đo, bar.
```

#### F024 · `d00c3750` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/d00c375023e030aebebdd6415137f9fc`
- Mục: 5.3 Kiểm tra đo lường (dòng 363 của Markdown)
- Biểu thức trích: `p_0`, kết quả [thiếu]
- Biến: p_0 [thiếu]
- Nhận xét: P = P0 chỉ là phép gán; không cần công cụ tính.
- Câu đo dùng: không

```text
Nếu bộ quả cân áp suất được khắc độ tương ứng với giá trị gia tốc trọng trường tại nơi đo thì giá trị P tính bằng tổng giá trị áp suất khắc độ trên đĩa cân gốc và các quả cân tại điểm kiểm tra:
| $P = P_{0}$ |  |
| --- | --- |
Trong đó:
$P_{0}$ $ Δ_{i} $ - Giá trị tổng áp suất khắc độ trên đĩa cân gốc và các quả cân tại điểm kiểm tra, bar.
```

#### F027 · `53bf4880` · khớp

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/53bf488042b7765f37cd6b24f26d513f`
- Mục: 5.3 Kiểm tra đo lường (dòng 374 của Markdown)
- Biểu thức trích: `p0*gd/g0`, kết quả [bar]
- Biến: p0 [bar] Tổng áp suất khắc độ, gd [m/s2] Gia tốc tại nơi đo, g0 [m/s2] Gia tốc khi khắc độ
- Nhận xét: Đúng theo định nghĩa: gd tại nơi đo, g0 dùng khắc độ quả cân.
- Câu đo dùng: không

```text
Trường hợp bộ quả cân áp suất được khắc độ tương ứng với giá trị gia tốc trọng trường khác với gia tốc trọng trường tại nơi đo, giá trị P được tính theo công thức sau:
| $P = P_{0} \times \frac{g_{d}}{g_{0}}$ |  |
| --- | --- |
Trong đó:
$g_{0}$ $ Δ_{i} $ - Gia tốc trọng trường được sử dụng để khắc độ quả cân áp suất, m/s2;
$g_{d}$ $ Δ_{i} $ - Gia tốc trọng trường tại nơi đo, m/s2.
```

#### F033 · `9f39ff85` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/9f39ff8518ba2523f0f1f6452d3630df`
- Mục: 5.3 Kiểm tra đo lường (dòng 387 của Markdown)
- Biểu thức trích: `((delta)/(p)) * 100`, kết quả [thiếu]
- Biến: delta [thiếu], p [thiếu]
- Nhận xét: Công thức khớp; cần đơn vị: delta, p = bar, kết quả = %.
- Câu đo dùng (071-rel): D33. Ca thử (đáp án theo đơn vị cơ sở của công thức): D33: delta = 0.03 bar, p = 50 bar → 0.06

```text
Sai số tương đối $\delta$ được tính theo công thức sau:
| $\delta = \frac{\Delta}{P} \times 100$ |  |
| --- | --- |
Sai số tương đối của H3000 không được vượt quá ± 0,1 %.
```

#### F034 · `0b45ab13` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/0b45ab1391d28b6a9d8e9fc52d3b6f5a`
- Mục: Mẫu biên bản kiểm định (dòng 510 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Ô trống trong mẫu biên bản.
- Câu đo dùng: không

```text
A.3 Kiểm tra đo lường:
Tỷ số gia tốc trọng trường: $\frac{g_{d}}{g_{0}} = ................$
Phụ lục A (kết thúc)
Bảng A.4- Kết quả đo
| Quả cân | Áp suất danh định, bar |  | Áp suất chuẩn, bar |  |  | Sai số tuyệt đối, bar | Sai số tương đối, % | Sai số cho phép, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | P0 | P | Lần 1 | Lần 2 | Trung bình |  |  |  |
| G | 10 |  |  |  |  |  |  | ± 0,1 |
| G,1 | 11 |  |  |  |  |  |  | ± 0,1 |
| G,2 | 12 |  |  |  |  |  |  | ± 0,1 |
| G,4A | 14 |  |  |  |  |  |  | ± 0,1 |
```

#### F035 · `b17d5a12` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.071_2022_FINAL/b17d5a12af8c9b7136a4a30c0514f03c`
- Mục: Mẫu biên bản kiểm định (dòng 510 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Ô trống trong mẫu biên bản.
- Câu đo dùng: không

```text
A.3 Kiểm tra đo lường:
Tỷ số gia tốc trọng trường: $\frac{g_{d}}{g_{0}} = ................$
Phụ lục A (kết thúc)
Bảng A.4- Kết quả đo
| Quả cân | Áp suất danh định, bar |  | Áp suất chuẩn, bar |  |  | Sai số tuyệt đối, bar | Sai số tương đối, % | Sai số cho phép, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | P0 | P | Lần 1 | Lần 2 | Trung bình |  |  |  |
| G | 10 |  |  |  |  |  |  | ± 0,1 |
| G,1 | 11 |  |  |  |  |  |  | ± 0,1 |
| G,2 | 12 |  |  |  |  |  |  | ± 0,1 |
| G,4A | 14 |  |  |  |  |  |  | ± 0,1 |
```

### QTKĐ 1.159 — Áp kế pít tông

#### F001 · `c9444c53` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/c9444c53b06fb25bc31e67ad971e5e98`
- Mục: 6.2.3 Kiểm tra thời gian quay tự do của píttông (dòng 301 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `tau_t*(eta_t)/(eta)`
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, bấm "Phân tích lại" rồi điền đơn vị (s; mm/min; Pa.s).
- Câu đo dùng (159-tau): D28, D29, D30, D39. Ca thử (đáp án theo đơn vị cơ sở của công thức): D28: tau_t = 240 s, eta_t = 0.012 Pa.s, eta = 0.010 Pa.s → 288; D29: tau_t = 200 s, eta_t = 9 mPa.s, eta = 0.010 Pa.s → 180

```text
Trong trường hợp chênh lệch nhiệt độ píttông/ xilanh lớn hơn 3 °C so với nhiệt độ tiêu chuẩn do nhà sản xuất quy định, thời gian quay tự do được tính như sau:
| $\tau = \tau_{t}\frac{\eta_{t}}{\eta}$ |  |
| --- | --- |
trong đó:
$\tau$ là thời gian quay tự do ở nhiệt độ tiêu chuẩn, s;
$\tau_{t}$ là thời gian quay tự do ở nhiệt độ t, s;
$\eta$ là độ nhớt động của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn, cSt;
$\eta_{t}$ là độ nhớt động của môi trường truyền áp suất ở nhiệt độ t, cSt.
```

#### F006 · `146f1fc3` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/146f1fc372a53fd437222ff1dd3f4a61`
- Mục: 6.2.4 Kiểm tra tốc độ hạ của píttông (dòng 354 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `v_t*(eta_t)/(eta)`
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, bấm "Phân tích lại" rồi điền đơn vị (s; mm/min; Pa.s).
- Câu đo dùng: không

```text
Trường hợp chênh lệch nhiệt độ píttông so với nhiệt độ tiêu chuẩn lớn hơn 3 °C thì tốc độ hạ của píttông tính như sau:
| $V = V_{t}\frac{\eta_{t}}{\eta}$ |  |
| --- | --- |
trong đó:
$V$ là tốc độ hạ của píttông ở nhiệt độ tiêu chuẩn, mm/min;
$V_{t}$ là tốc độ hạ của píttông ở nhiệt độ t, mm/min;
$\eta$ là độ nhớt động của môi trường truyền áp suất ở nhiệt độ tiêu chuẩn, cSt;
$\eta_{t}$ là độ nhớt động của môi trường truyền áp suất ở nhiệt độ t, cSt.
```

#### F011 · `254d6fbd` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/254d6fbddfd683f6110f1d0b9ef09779`
- Mục: 6.3.1 Xác định sai số khối lượng tương đối đĩa cân gốc, píttông, các quả cân (dòng 405 của Markdown)
- Biểu thức trích: `p * a_0 * ((g_0)/(g)) * (1 + ((rho_a)/(rho_mt)))`, kết quả [thiếu]
- Biến: a_0 [thiếu], g [thiếu], g_0 [thiếu], p [thiếu], rho_a [thiếu], rho_mt [thiếu]
- Nhận xét: Tài liệu viết P×A0×(g0/g)×(…): vế phải ra lực (N), không ra kg (thiếu chia cho gia tốc); tài liệu còn ghi đơn vị A0 là Pa và khối lượng riêng là kg/cm3. Ca đo D31/H17 tính đúng theo chữ tài liệu (ra khoảng 100 "kg" thay vì khoảng 10 kg). KHÔNG duyệt trước khi người đo lường xác nhận.
- Câu đo dùng (159-M): D31, H17. Ca thử (đáp án theo đơn vị cơ sở của công thức): D31: p = 1000000 Pa, a_0 = 0.0001 m2, g_0 = 9.80665 m/s2, g = 9.787 m/s2, rho_a = 1.2 kg/m3, rho_mt = 7850 kg/m3 → 100.2161; H17: p = 2500000 Pa, a_0 = 0.0000840 m2, g_0 = 9.80665 m/s2, g = 9.80665 m/s2, rho_a = 0 kg/m3, rho_mt = 7900 kg/m3 → 210

```text
Khối lượng danh nghĩa của đĩa cân gốc, píttông, các quả cân xác định theo công thức:
| $M = P \times A_{0} \times \frac{g_{0}}{g} \times (1 + \frac{\rho_{a}}{\rho_{Mt}})$ |  |
| --- | --- |
trong đó:
P là áp suất chuẩn, Pa;
A0 là diện tích hiệu dụng của pittông được xác định tại 6.3.2, Pa;
g0 là gia tốc trọng trường khắc độ quả cân do nhà sản xuất cung cấp, m/s2;
g là gia tốc trọng trường nơi thực hiện kiểm định, m/s2;
$\rho_{a}$ là khối lượng riêng không khí nơi đo, kg/cm3;
$\rho_{Mt}$ là khối lượng riêng vật liệu chế tạo đĩa cân gốc, píttông, các quả cân, kg/cm3.
```

#### F014 · `97f9b801` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/97f9b8012be8d9eb31a04a878bc0a446`
- Mục: 6.3.1 Xác định sai số khối lượng tương đối đĩa cân gốc, píttông, các quả cân (dòng 426 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(abs(m_i-m))/(m)`
- Nhận xét: Khớp; kết quả không thứ nguyên, điền đơn vị kg cho M, Mi.
- Câu đo dùng: không

```text
Sai số khối lượng tương đối giữa khối lượng thực tế và khối lượng danh nghĩa của cân gốc, píttông, các quả cân như sau:
| $\Delta_{Mi} = \frac{|M_{i} - M|}{M}$ |  |
| --- | --- |
Giá trị trên không được lớn hơn giá trị cho phép quy định tại Bảng 5.
```

#### F015 · `a40e8417` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/a40e8417d21180b0a342ed5af71b5166`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 472 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Công thức ngầm (Ps,i ở cả hai vế).
- Câu đo dùng: không

```text
- Áp suất chuẩn trong chế độ đo áp suất tương đối tại điểm kiểm tra thứ i ứng với điểm mốc cơ sở áp suất của áp kế píttông chuẩn được tính theo công thức sau:
| $P_{s,i} = \frac{\sum M_{i,s}g(1 - \frac{\rho_{a}}{\rho_{Ms}}) + \gamma C_{s}}{A_{0s}(1 + \lambda_{s}P_{s,i})[1 + (\alpha_{p,s} + \alpha_{c,s})(t_{s} - t_{r})]} + (\rho_{f} - \rho_{a})gh$ |  |
| --- | --- |
trong đó:
$\sum M_{i,s}$ là tổng khối lượng của píttông chuẩn, đĩa cân và các quả cân chuẩn trên áp kế píttông chuẩn tại điểm kiểm tra thứ i, kg;
g là gia tốc trọng trường nơi đo, m/s2;
$\rho_{a}$ là khối lượng riêng của không khí, được tính theo công thức (4) , kg/m3;
$\rho_{Ms}$ là khối lượng riêng của píttông chuẩn, đĩa cân và các quả cân chuẩn, kg/m3;
$\gamma$ là hệ số sức căng bề mặt của chất lỏng, N/m;
$C_{s}$ là chu vi của píttông chuẩn, m;
$A_{0s}$ là diện tích hiệu dụng của píttông của áp kế píttông chuẩn, m2;
```

#### F027 · `0d10180d` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/0d10180d8cc4370d3b517c568ab0572b`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 507 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(3.4848*p_a-0.009*h*e**(0.061*t))/(t+273.15)`
- Nhận xét: Với Pa tính bằng hPa như tài liệu ghi, hệ số đúng là 0,34848 chứ không phải 3,4848: tính theo tài liệu ra khoảng 12 kg/m3 thay vì 1,2 kg/m3.
- Câu đo dùng: không

```text
Khối lượng riêng không khí được tính theo công thức sau:
| $\rho_{a} = \frac{3,4848P_{a} - 0,009 \times H \times e^{0,061 \times t}}{t + 273,15}$ |  |
| --- | --- |
trong đó:
$P_{a}$ là áp suất không khí, hPa;
$H$ là độ ẩm tương đối không khí, %;
$t$ là nhiệt độ không khí, °C.
```

#### F031 · `66550171` · khớp

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/665501716719a851aff249e3d2993ad7`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 522 của Markdown)
- Biểu thức trích: `ps+mu`, kết quả [Pa]
- Biến: ps [Pa] P_s,i đã xác định riêng cho chế độ tuyệt đối, mu [Pa] Áp suất dư trong buồng chân không tuyệt đối
- Nhận xét: Khớp.
- Câu đo dùng: không

```text
- Áp suất chuẩn trong chế độ đo áp suất tuyệt đối được tính theo công thức sau:
| $P_{abs} = P_{s,i} + \mu$ |  |
| --- | --- |
trong đó:
$P_{abs}$ là áp suất tuyệt đối tại đáy píttông, Pa;
$\mu$ là áp suất dư trong buồng chân không tuyệt đối, Pa.
```

#### F034 · `c13e04c6` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/c13e04c636d08225798ae508da2b27cf`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 537 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Có dấu ± theo vị trí chênh cao: cần tách hai công thức hoặc nhập h có dấu.
- Câu đo dùng: không

```text
Đối với áp suất dư:
| $P_{m} = P_{s,i} \pm (\rho_{f} - \rho_{a})g\Delta h$ |  |
| --- | --- |
trong đó:
$p_{e}$ là giá trị áp suất chuẩn tại mốc cơ sở, Pa.
```

#### F036 · `873b1640` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/873b1640f99d9b8e80063db6faa4bd01`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 548 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Có dấu ± theo vị trí chênh cao: cần tách hai công thức hoặc nhập h có dấu.
- Câu đo dùng: không

```text
Đối với áp suất tuyệt đối:
| $P_{m} = P_{abs} \pm \rho_{f}g\Delta h$ |  |
| --- | --- |
trong đó:
$\Delta h$ là chiều cao chênh lệch mốc cơ sở giữa 2 áp kế píttông, Pa.
```

#### F039 · `5fccbf15` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/5fccbf15ad6f22b5b93ff000f00233a6`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 561 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Công thức ngầm cho A0t,i.
- Câu đo dùng: không

```text
$A_{0t,i}$ là diện tích hiệu dụng của píttông của AKKĐ tại điểm kiểm tra thứ i được tính từ công thức sau:
| $A_{0t,i}(1 + \lambda_{t}P_{s,i}) = \frac{\sum M_{t,i}g(1 - \frac{\rho_{a}}{\rho_{Mt}}) + \gamma C_{t}}{P_{s,i}[1 + (\alpha_{p,t} + \alpha_{c,t})(t_{t} - t_{r})]} + \frac{(\rho_{f} - \rho_{a})gh}{P_{s,i}}$ |  |
| --- | --- |
trong đó:
$\sum M_{t,i}$ là tổng khối lượng của píttông, đĩa cân và các quả cân trên AKKĐ tại điểm kiểm tra thứ i, kg;
g là gia tốc trọng trường nơi đo, m/s2;
$\rho_{Mt}$ là khối lượng riêng của píttông, đĩa cân và các quả cân của AKKĐ, kg/m3;
$C_{t}$ là chu vi píttông của AKKĐ, m;
$\lambda_{t}$ là hệ số giãn nở do áp suất của píttông của AKKĐ, 1/Pa;
$\alpha_{p,t},\alpha_{c,t}$ lần lượt là hệ số giãn nở nhiệt của píttông và xylanh của AKKĐ, 1/°C;
$t_{t}$ là nhiệt độ píttông/xilanh của AKKĐ, °C;
```

#### F047 · `6ab34338` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/6ab34338cd02179cd37532fe3b4b5de0`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 585 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Phép đặt ký hiệu X, Y.
- Câu đo dùng: không

```text
- Xác định hệ số tuyến tính R
Đặt: $X_{i} = P_{s,i}$ và $Y_{i} = A_{0t,i}$ ta có:
|  | $R = \frac{n\sum X_{i}Y_{i} - \sum X_{i}\sum Y_{i}}{\sqrt{[n\sum X_{i}^{2} - (\sum X_{i})^{2}][n\sum Y_{i}^{2} - (\sum Y_{i})^{2}]}}$ |  |
| --- | --- | --- |
|  | $a = \frac{\sum X_{i}^{2}\sum Y_{i} - \sum X_{i}\sum Y_{i}^{2}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
|  | $b = \frac{n\sum X_{i}\sum Y_{i} - \sum X_{i}\sum Y_{i}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
trong đó:
n là số điểm kiểm định;
a, b là các tham số.
```

#### F048 · `06700ff3` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/06700ff3cc1a6683f668c79c0d4a6b9b`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 585 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Phép đặt ký hiệu X, Y.
- Câu đo dùng: không

```text
- Xác định hệ số tuyến tính R
Đặt: $X_{i} = P_{s,i}$ và $Y_{i} = A_{0t,i}$ ta có:
|  | $R = \frac{n\sum X_{i}Y_{i} - \sum X_{i}\sum Y_{i}}{\sqrt{[n\sum X_{i}^{2} - (\sum X_{i})^{2}][n\sum Y_{i}^{2} - (\sum Y_{i})^{2}]}}$ |  |
| --- | --- | --- |
|  | $a = \frac{\sum X_{i}^{2}\sum Y_{i} - \sum X_{i}\sum Y_{i}^{2}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
|  | $b = \frac{n\sum X_{i}\sum Y_{i} - \sum X_{i}\sum Y_{i}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
trong đó:
n là số điểm kiểm định;
a, b là các tham số.
```

#### F049 · `a6a79fb6` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/a6a79fb6680c97c9ff19c65f6134002b`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 588 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Công thức hệ số tương quan khớp dạng chuẩn.
- Câu đo dùng: không

```text
Đặt: $X_{i} = P_{s,i}$ và $Y_{i} = A_{0t,i}$ ta có:
|  | $R = \frac{n\sum X_{i}Y_{i} - \sum X_{i}\sum Y_{i}}{\sqrt{[n\sum X_{i}^{2} - (\sum X_{i})^{2}][n\sum Y_{i}^{2} - (\sum Y_{i})^{2}]}}$ |  |
| --- | --- | --- |
|  | $a = \frac{\sum X_{i}^{2}\sum Y_{i} - \sum X_{i}\sum Y_{i}^{2}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
|  | $b = \frac{n\sum X_{i}\sum Y_{i} - \sum X_{i}\sum Y_{i}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
trong đó:
n là số điểm kiểm định;
a, b là các tham số.
```

#### F050 · `9dbfe040` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/9dbfe04070c8c730cdc0eb270a4f2e84`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 590 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Số trừ ghi ΣX·ΣY², bình phương tối thiểu chuẩn là ΣX·ΣXY.
- Câu đo dùng: không

```text
| --- | --- | --- |
|  | $a = \frac{\sum X_{i}^{2}\sum Y_{i} - \sum X_{i}\sum Y_{i}^{2}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
|  | $b = \frac{n\sum X_{i}\sum Y_{i} - \sum X_{i}\sum Y_{i}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
trong đó:
n là số điểm kiểm định;
a, b là các tham số.
```

#### F051 · `d152473f` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/d152473f65df94756a13aa4f1b27d035`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 591 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Ghi nΣX·ΣY, chuẩn là nΣXY.
- Câu đo dùng: không

```text
|  | $a = \frac{\sum X_{i}^{2}\sum Y_{i} - \sum X_{i}\sum Y_{i}^{2}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
|  | $b = \frac{n\sum X_{i}\sum Y_{i} - \sum X_{i}\sum Y_{i}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}$ |  |
trong đó:
n là số điểm kiểm định;
a, b là các tham số.
```

#### F052 · `65b9adcc` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/65b9adccb2efcd069756d2279ed5b220`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 605 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Trung bình A0t,i: gõ mean(a), đơn vị m2.
- Câu đo dùng: không

```text
Diện tích hiệu dụng píttông của AKKĐ và hệ số giãn nở áp suất λ xác định như sau:
| $A_{0t} = \overline{A} = \frac{\sum_{i = 1}^{n}A_{0t,i}}{n}$ / λ = 0 |  |
| --- | --- |
Trường hợp R $\geq$ 0,8:
| $A_{0t} = a$ / $\lambda = \frac{b}{A_{0t}}$ |  |
| --- | --- |
So sánh A0t với giá trị diện tích hiệu dụng do nhà sản xuất công bố
```

#### F054 · `1b349fa3` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/1b349fa3e3cb406f2acd3955e0366c13`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 612 của Markdown)
- Biểu thức trích: `a`, kết quả [thiếu]
- Biến: a [thiếu]
- Nhận xét: Phép gán A0t = a.
- Câu đo dùng: không

```text
Trường hợp R $\geq$ 0,8:
| $A_{0t} = a$ / $\lambda = \frac{b}{A_{0t}}$ |  |
| --- | --- |
So sánh A0t với giá trị diện tích hiệu dụng do nhà sản xuất công bố
```

#### F055 · `c452981a` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/c452981a1c9c7e4e210c3fca1313f0d5`
- Mục: 6.3.2 Xác định diện tích hiệu dụng (dòng 612 của Markdown)
- Biểu thức trích: `((b)/(a_0t))`, kết quả [thiếu]
- Biến: a_0t [thiếu], b [thiếu]
- Nhận xét: Khớp; thiếu đơn vị.
- Câu đo dùng: không

```text
Trường hợp R $\geq$ 0,8:
| $A_{0t} = a$ / $\lambda = \frac{b}{A_{0t}}$ |  |
| --- | --- |
So sánh A0t với giá trị diện tích hiệu dụng do nhà sản xuất công bố
```

#### F056 · `eab71cfa` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/eab71cfa27ef91a6c70a9890e68cff09`
- Mục: 6.3.3 Xác định độ chính xác (dòng 629 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ.
- Câu đo dùng: không

```text
ĐKĐBĐ kiểu A của diện tích hiệu dụng được tính bằng:
| $u_{A} = \sqrt{\frac{\sum(A_{i} - \overline{A})^{2}}{n(n - 1)}}$ |  |
| --- | --- |
ĐKĐBĐ kiểu A tính theo giá trị áp suất p được tính bằng:
| $u_{A}(p) = \frac{u_{A}}{A_{0t}} \times p$ |  |
| --- | --- |
Trường hợp R $\geq$ 0,8:
ĐKĐBĐ kiểu A của diện tích hiệu dụng được tính bằng:
Độ lệch chuẩn của Y là Sy:
| $S_{y} = \sqrt{\frac{\sum(Y_{i} - a - bX_{i})^{2}}{n - 2}}$ |  |
| --- | --- |
```

#### F057 · `2381674d` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/2381674d3c2eae26d57db6202d357b58`
- Mục: 6.3.3 Xác định độ chính xác (dòng 636 của Markdown)
- Biểu thức trích: `((u_a)/(a_0t)) * p`, kết quả [thiếu]
- Biến: a_0t [thiếu], p [thiếu], u_a [thiếu]
- Nhận xét: Khớp; thiếu đơn vị.
- Câu đo dùng: không

```text
ĐKĐBĐ kiểu A tính theo giá trị áp suất p được tính bằng:
| $u_{A}(p) = \frac{u_{A}}{A_{0t}} \times p$ |  |
| --- | --- |
Trường hợp R $\geq$ 0,8:
ĐKĐBĐ kiểu A của diện tích hiệu dụng được tính bằng:
Độ lệch chuẩn của Y là Sy:
| $S_{y} = \sqrt{\frac{\sum(Y_{i} - a - bX_{i})^{2}}{n - 2}}$ |  |
| --- | --- |
Độ lệch chuẩn của a là Sa:
| $S_{a} = S_{y} \times \sqrt{\frac{\sum X_{i}^{2}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}}$ |  |
| --- | --- |
```

#### F059 · `a9639208` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/a9639208e4c5a80c98f4a34f9c3caee0`
- Mục: 6.3.3 Xác định độ chính xác (dòng 647 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ.
- Câu đo dùng: không

```text
Độ lệch chuẩn của Y là Sy:
| $S_{y} = \sqrt{\frac{\sum(Y_{i} - a - bX_{i})^{2}}{n - 2}}$ |  |
| --- | --- |
Độ lệch chuẩn của a là Sa:
| $S_{a} = S_{y} \times \sqrt{\frac{\sum X_{i}^{2}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}}$ |  |
| --- | --- |
Độ lệch chuẩn của b là Sb:
| $S_{b} = S_{y} \times \sqrt{\frac{n}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}}$ |  |
| --- | --- |
Hệ tương quan r(a,b) được tính:
| $r(a,b) = - \frac{\sum X_{i}}{\sqrt{n\sum X_{i}^{2}}}$ |  |
```

#### F060 · `6ac6e085` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/6ac6e085575c9200de378641c25200c6`
- Mục: 6.3.3 Xác định độ chính xác (dòng 654 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Dạng công thức khớp chuẩn.
- Câu đo dùng: không

```text
Độ lệch chuẩn của a là Sa:
| $S_{a} = S_{y} \times \sqrt{\frac{\sum X_{i}^{2}}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}}$ |  |
| --- | --- |
Độ lệch chuẩn của b là Sb:
| $S_{b} = S_{y} \times \sqrt{\frac{n}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}}$ |  |
| --- | --- |
Hệ tương quan r(a,b) được tính:
| $r(a,b) = - \frac{\sum X_{i}}{\sqrt{n\sum X_{i}^{2}}}$ |  |
| --- | --- |
Độ không đảm bảo kiểu A của diện tích hiệu dụng được tính bằng:
| $u_{A,i} = \sqrt{S_{a}^{2} + X_{i}^{2}S_{b}^{2} + 2X_{i}S_{a}S_{b}r(a,b)}$ |  |
```

#### F061 · `eead5be3` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/eead5be369d01960d69447468c3b793c`
- Mục: 6.3.3 Xác định độ chính xác (dòng 661 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Dạng công thức khớp chuẩn.
- Câu đo dùng: không

```text
Độ lệch chuẩn của b là Sb:
| $S_{b} = S_{y} \times \sqrt{\frac{n}{n\sum X_{i}^{2} - (\sum X_{i})^{2}}}$ |  |
| --- | --- |
Hệ tương quan r(a,b) được tính:
| $r(a,b) = - \frac{\sum X_{i}}{\sqrt{n\sum X_{i}^{2}}}$ |  |
| --- | --- |
Độ không đảm bảo kiểu A của diện tích hiệu dụng được tính bằng:
| $u_{A,i} = \sqrt{S_{a}^{2} + X_{i}^{2}S_{b}^{2} + 2X_{i}S_{a}S_{b}r(a,b)}$ |  |
| --- | --- |
ĐKĐBĐ kiểu A tính theo giá trị áp suất p được tính bằng:
| $u_{A}(p) = \frac{u_{A,i}}{A_{0t}} \times p$ |  |
```

#### F062 · `b48c76f6` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/b48c76f6bc6659d2adf2cdd6c3669db7`
- Mục: 6.3.3 Xác định độ chính xác (dòng 668 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Dạng công thức khớp chuẩn.
- Câu đo dùng: không

```text
Hệ tương quan r(a,b) được tính:
| $r(a,b) = - \frac{\sum X_{i}}{\sqrt{n\sum X_{i}^{2}}}$ |  |
| --- | --- |
Độ không đảm bảo kiểu A của diện tích hiệu dụng được tính bằng:
| $u_{A,i} = \sqrt{S_{a}^{2} + X_{i}^{2}S_{b}^{2} + 2X_{i}S_{a}S_{b}r(a,b)}$ |  |
| --- | --- |
ĐKĐBĐ kiểu A tính theo giá trị áp suất p được tính bằng:
| $u_{A}(p) = \frac{u_{A,i}}{A_{0t}} \times p$ |  |
| --- | --- |
6.3.3.2 Ước lượng ĐKĐBĐ kiểu B
6.3.3.2.1 ĐKĐBĐ của giá trị áp suất chuẩn $u_{s}(p)$
```

#### F063 · `919184cf` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/919184cf03a3232d0269482071eff7d5`
- Mục: 6.3.3 Xác định độ chính xác (dòng 675 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Dạng công thức khớp chuẩn.
- Câu đo dùng: không

```text
Độ không đảm bảo kiểu A của diện tích hiệu dụng được tính bằng:
| $u_{A,i} = \sqrt{S_{a}^{2} + X_{i}^{2}S_{b}^{2} + 2X_{i}S_{a}S_{b}r(a,b)}$ |  |
| --- | --- |
ĐKĐBĐ kiểu A tính theo giá trị áp suất p được tính bằng:
| $u_{A}(p) = \frac{u_{A,i}}{A_{0t}} \times p$ |  |
| --- | --- |
6.3.3.2 Ước lượng ĐKĐBĐ kiểu B
6.3.3.2.1 ĐKĐBĐ của giá trị áp suất chuẩn $u_{s}(p)$
- Độ lặp lại giá trị áp suất chuẩn $u_{1}(p)$ lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo.
```

#### F064 · `7db25581` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/7db25581db3379b36eebf2fc7cb0c7ba`
- Mục: 6.3.3 Xác định độ chính xác (dòng 682 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(u_ai)/(a_0t)*p`
- Nhận xét: Khớp; điền biểu thức và đơn vị.
- Câu đo dùng: không

```text
ĐKĐBĐ kiểu A tính theo giá trị áp suất p được tính bằng:
| $u_{A}(p) = \frac{u_{A,i}}{A_{0t}} \times p$ |  |
| --- | --- |
6.3.3.2 Ước lượng ĐKĐBĐ kiểu B
6.3.3.2.1 ĐKĐBĐ của giá trị áp suất chuẩn $u_{s}(p)$
- Độ lặp lại giá trị áp suất chuẩn $u_{1}(p)$ lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo.
```

#### F067 · `62ee9f51` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/62ee9f510f40ba2cfdb9c1f23c5dcb44`
- Mục: 6.3.3 Xác định độ chính xác (dòng 693 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: u1 = p0,s + u(ps)/ps × p: cần đối chiếu (thành phần cố định + tỉ lệ); người đo lường xác nhận ký hiệu p0,s.
- Câu đo dùng: không

```text
- Độ lặp lại giá trị áp suất chuẩn $u_{1}(p)$ lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo.
| $u_{1}(p) = p_{0,s} + \frac{u(p_{s})}{p_{s}} \times p$ |  |
| --- | --- |
trong đó:
$p_{0,s}$ là độ lệch áp suất của chuẩn tại điểm áp suất p = 0 do các đại lượng ảnh hưởng gây ra.
```

#### F070 · `efb43c58` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/efb43c58d9b13167994102d29b729240`
- Mục: 6.3.3 Xác định độ chính xác (dòng 704 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Tài liệu nối hai thừa số bằng dấu cộng; các thành phần tương ứng ở F105-F109 và QTKĐ 1.160/1.190 là phép nhân.
- Câu đo dùng: không

```text
ĐKĐBĐ diện tích hiệu dụng $u_{2}(p)$ lấy từ giấy chứng nhận hiệu chuẩn (k = 2):
| $u_{2}(p) = \frac{p}{A_{0,s}} + \frac{U(A_{0,s})}{k}$ |  |
| --- | --- |
ĐKĐBĐ hệ số dãn nở áp suất $u_{3}(p)$ lấy từ giấy chứng nhận hiệu chuẩn (k = 2):
| $u_{3}(p) = - p^{2} + \frac{U(\lambda_{s})}{k}$ |  |
| --- | --- |
ĐKĐBĐ khối lượng quả cân, píttông $u_{4}(p)$ lấy từ giấy chứng nhận hiệu chuẩn (k = 2):
| $u_{4}(p) = \frac{p}{M_{s}} + \frac{U(M_{s})}{k}$ |  |
| --- | --- |
ĐKĐBĐ nhiệt độ píttông/xylanh $u_{5}(p)$ . Nhiệt độ píttông/xylanh đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng ± 1 °C và ĐKĐBĐ có thể được lấy bằng: U(t) = 2 °C.
```

#### F072 · `f24c9ac6` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/f24c9ac6bb2aab83903e36a2a4d63893`
- Mục: 6.3.3 Xác định độ chính xác (dòng 711 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Tài liệu nối hai thừa số bằng dấu cộng; các thành phần tương ứng ở F105-F109 và QTKĐ 1.160/1.190 là phép nhân.
- Câu đo dùng: không

```text
ĐKĐBĐ hệ số dãn nở áp suất $u_{3}(p)$ lấy từ giấy chứng nhận hiệu chuẩn (k = 2):
| $u_{3}(p) = - p^{2} + \frac{U(\lambda_{s})}{k}$ |  |
| --- | --- |
ĐKĐBĐ khối lượng quả cân, píttông $u_{4}(p)$ lấy từ giấy chứng nhận hiệu chuẩn (k = 2):
| $u_{4}(p) = \frac{p}{M_{s}} + \frac{U(M_{s})}{k}$ |  |
| --- | --- |
ĐKĐBĐ nhiệt độ píttông/xylanh $u_{5}(p)$ . Nhiệt độ píttông/xylanh đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng ± 1 °C và ĐKĐBĐ có thể được lấy bằng: U(t) = 2 °C.
```

#### F074 · `749f3065` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/749f3065b2079d8310480fbd2ae497ad`
- Mục: 6.3.3 Xác định độ chính xác (dòng 718 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Tài liệu nối hai thừa số bằng dấu cộng; các thành phần tương ứng ở F105-F109 và QTKĐ 1.160/1.190 là phép nhân.
- Câu đo dùng: không

```text
ĐKĐBĐ khối lượng quả cân, píttông $u_{4}(p)$ lấy từ giấy chứng nhận hiệu chuẩn (k = 2):
| $u_{4}(p) = \frac{p}{M_{s}} + \frac{U(M_{s})}{k}$ |  |
| --- | --- |
ĐKĐBĐ nhiệt độ píttông/xylanh $u_{5}(p)$ . Nhiệt độ píttông/xylanh đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng ± 1 °C và ĐKĐBĐ có thể được lấy bằng: U(t) = 2 °C.
```

#### F076 · `01f4b09a` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/01f4b09ae171655cef7b098cf1322de8`
- Mục: 6.3.3 Xác định độ chính xác (dòng 725 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
ĐKĐBĐ nhiệt độ píttông/xylanh $u_{5}(p)$ . Nhiệt độ píttông/xylanh đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng ± 1 °C và ĐKĐBĐ có thể được lấy bằng: U(t) = 2 °C.
| $u_{5}(p) = p \times (\alpha_{p,s} + \alpha_{c,s}) \times \frac{U(t)}{\sqrt{2}}$ |  |
| --- | --- |
ĐKĐBĐ hệ số dãn nở nhiệt $u_{6}(p)$ . ĐKĐBĐ của hệ số dãn nở nhiệt có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C.
```

#### F078 · `5eed9bc2` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/5eed9bc2df408e775d8c5e3d9ff82f21`
- Mục: 6.3.3 Xác định độ chính xác (dòng 732 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `p_s*u*(alpha_ps-alpha_cs)*(delta_t)/(2)`
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
ĐKĐBĐ hệ số dãn nở nhiệt $u_{6}(p)$ . ĐKĐBĐ của hệ số dãn nở nhiệt có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C.
| $u_{6}(p) = p_{s} \times U(\alpha_{p,s} - \alpha_{c,s}) \times \frac{\Delta t}{2}$ |  |
| --- | --- |
ĐKĐBĐ gia tốc trọng trường $u_{7}(p)$ lấy từ giấy chứng nhận hiệu chuẩn. Trường hợp gia tốc trọng trường tính theo vĩ độ, độ cao so với mặt nước biển của nơi đo thì U(g) có thể lấy bằng: $U(g) = 10^{ - 5} \times g,k = 3$ .
```

#### F080 · `2be668d4` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/2be668d4371adcbbb4de7115f3e7fb22`
- Mục: 6.3.3 Xác định độ chính xác (dòng 736 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Giá trị quy định cố định, không phải công thức tính từ số liệu.
- Câu đo dùng: không

```text
| --- | --- |
ĐKĐBĐ gia tốc trọng trường $u_{7}(p)$ lấy từ giấy chứng nhận hiệu chuẩn. Trường hợp gia tốc trọng trường tính theo vĩ độ, độ cao so với mặt nước biển của nơi đo thì U(g) có thể lấy bằng: $U(g) = 10^{ - 5} \times g,k = 3$ .
| $u_{7}(p) = \frac{p_{s}}{g} \times \frac{U(g)}{k}$ |  |
| --- | --- |
Công thức tính gia tốc trọng trường theo vĩ độ và độ cao so với mặt nước biển:
| g = 9,780 318 4 × {1,0 + [0,005 302 4 × sin2(θ)] – [0,000 005 9 × sin2(2θ)]} – 0,000 003 086 × h0 |  |
| --- | --- |
trong đó:
$\theta$ là vĩ độ nơi đo, o ;
h0 là độ cao so với mực nước biển, m.
```

#### F081 · `5dfde00e` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/5dfde00ec5bdf6a12c5d3a3e3222063d`
- Mục: 6.3.3 Xác định độ chính xác (dòng 739 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
ĐKĐBĐ gia tốc trọng trường $u_{7}(p)$ lấy từ giấy chứng nhận hiệu chuẩn. Trường hợp gia tốc trọng trường tính theo vĩ độ, độ cao so với mặt nước biển của nơi đo thì U(g) có thể lấy bằng: $U(g) = 10^{ - 5} \times g,k = 3$ .
| $u_{7}(p) = \frac{p_{s}}{g} \times \frac{U(g)}{k}$ |  |
| --- | --- |
Công thức tính gia tốc trọng trường theo vĩ độ và độ cao so với mặt nước biển:
| g = 9,780 318 4 × {1,0 + [0,005 302 4 × sin2(θ)] – [0,000 005 9 × sin2(2θ)]} – 0,000 003 086 × h0 |  |
| --- | --- |
trong đó:
$\theta$ là vĩ độ nơi đo, o ;
h0 là độ cao so với mực nước biển, m.
```

#### F084 · `c446cb7d` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/c446cb7da884f9096c1639ef1227035c`
- Mục: 6.3.3 Xác định độ chính xác (dòng 756 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Giá trị quy định cố định, không phải công thức tính từ số liệu.
- Câu đo dùng: không

```text
h0 là độ cao so với mực nước biển, m.
- ĐKĐBĐ khối lượng riêng không khí $u_{8}(p)$ . Giá trị của khối lượng riêng không khí ở điều kiện tiêu chuẩn là 1,2 kg/m3 , nhưng do áp suất khí quyển, nhiệt độ môi trường, độ ẩm tương đối thay đổi nên khối lượng riêng không khí có thể thay đổi tối đa ± 5 % và ĐKĐBĐ khối lượng riêng không khí có thể lấy bằng: $U(\rho_{a}) = 5 \times 10^{ - 2} \times \rho_{a},k = 3$ .
| $u_{8}(p) = \frac{p}{\rho_{Ms} - \rho_{a}} \times \frac{U(\rho_{a})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chênh lệch chiều cao cột môi chất truyền áp suất (chất lỏng) $u_{9}(p)$ , tối đa với: U(Δh) = 2 mm, k = 3:
| $u_{9}(p) = \rho_{f} \times g \times \frac{U(\Delta h)}{k}$ |  |
| --- | --- |
- ĐKĐBĐ lực tác dụng theo phương thẳng đứng $u_{10}(p)$ . Lực tác dụng theo phương thẳng đứng: $F' = F \times cos\theta$ . Trong trường hợp khi $\theta < 0,5'$ , ĐKĐBĐ theo $\theta$ ước lượng bằng: $U(\theta) = 5,82 \times 10^{ - 4}rad$ và lấy theo phân bố hình chữ nhật.
```

#### F085 · `a74f85a6` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/a74f85a63199fe66afc49bb37da9ded4`
- Mục: 6.3.3 Xác định độ chính xác (dòng 759 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ khối lượng riêng không khí $u_{8}(p)$ . Giá trị của khối lượng riêng không khí ở điều kiện tiêu chuẩn là 1,2 kg/m3 , nhưng do áp suất khí quyển, nhiệt độ môi trường, độ ẩm tương đối thay đổi nên khối lượng riêng không khí có thể thay đổi tối đa ± 5 % và ĐKĐBĐ khối lượng riêng không khí có thể lấy bằng: $U(\rho_{a}) = 5 \times 10^{ - 2} \times \rho_{a},k = 3$ .
| $u_{8}(p) = \frac{p}{\rho_{Ms} - \rho_{a}} \times \frac{U(\rho_{a})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chênh lệch chiều cao cột môi chất truyền áp suất (chất lỏng) $u_{9}(p)$ , tối đa với: U(Δh) = 2 mm, k = 3:
| $u_{9}(p) = \rho_{f} \times g \times \frac{U(\Delta h)}{k}$ |  |
| --- | --- |
- ĐKĐBĐ lực tác dụng theo phương thẳng đứng $u_{10}(p)$ . Lực tác dụng theo phương thẳng đứng: $F' = F \times cos\theta$ . Trong trường hợp khi $\theta < 0,5'$ , ĐKĐBĐ theo $\theta$ ước lượng bằng: $U(\theta) = 5,82 \times 10^{ - 4}rad$ và lấy theo phân bố hình chữ nhật.
```

#### F087 · `b87cf054` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/b87cf054cb20fdc0dbb06140da1ffed3`
- Mục: 6.3.3 Xác định độ chính xác (dòng 766 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ chênh lệch chiều cao cột môi chất truyền áp suất (chất lỏng) $u_{9}(p)$ , tối đa với: U(Δh) = 2 mm, k = 3:
| $u_{9}(p) = \rho_{f} \times g \times \frac{U(\Delta h)}{k}$ |  |
| --- | --- |
- ĐKĐBĐ lực tác dụng theo phương thẳng đứng $u_{10}(p)$ . Lực tác dụng theo phương thẳng đứng: $F' = F \times cos\theta$ . Trong trường hợp khi $\theta < 0,5'$ , ĐKĐBĐ theo $\theta$ ước lượng bằng: $U(\theta) = 5,82 \times 10^{ - 4}rad$ và lấy theo phân bố hình chữ nhật.
```

#### F089 · `6174c84c` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/6174c84c5edfa2142993ad61a444004a`
- Mục: 6.3.3 Xác định độ chính xác (dòng 770 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `f*cos*theta`
- Nhận xét: Khớp; gõ f*cos(theta) nếu cần. Gợi ý tự động đọc "cos" thành biến.
- Câu đo dùng: không

```text
| --- | --- |
- ĐKĐBĐ lực tác dụng theo phương thẳng đứng $u_{10}(p)$ . Lực tác dụng theo phương thẳng đứng: $F' = F \times cos\theta$ . Trong trường hợp khi $\theta < 0,5'$ , ĐKĐBĐ theo $\theta$ ước lượng bằng: $U(\theta) = 5,82 \times 10^{ - 4}rad$ và lấy theo phân bố hình chữ nhật.
| $u_{10}(p) = p \times sin\theta_{s} \times \frac{U(\theta_{s})}{\sqrt{3}}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng các quả cân $u_{11}(p)$ , k = 2:
| $u_{11}(p) = \frac{p_{s} \times \rho_{a}}{\rho_{Ms}^{2}} \times \frac{U(\rho_{Ms})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng môi chất truyền áp suất $u_{12}(p)$ , k = 2:
| $u_{12}(p) = \frac{p_{s} \times A_{0s} \times k}{M_{s}} \times \frac{U(\rho_{f})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chu vi píttông $u_{13}(p)$ , k = 2:
```

#### F092 · `e1c76969` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/e1c76969cc84467b9cc3652eb1b2b193`
- Mục: 6.3.3 Xác định độ chính xác (dòng 770 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Giá trị quy định cố định, không phải công thức tính từ số liệu.
- Câu đo dùng: không

```text
| --- | --- |
- ĐKĐBĐ lực tác dụng theo phương thẳng đứng $u_{10}(p)$ . Lực tác dụng theo phương thẳng đứng: $F' = F \times cos\theta$ . Trong trường hợp khi $\theta < 0,5'$ , ĐKĐBĐ theo $\theta$ ước lượng bằng: $U(\theta) = 5,82 \times 10^{ - 4}rad$ và lấy theo phân bố hình chữ nhật.
| $u_{10}(p) = p \times sin\theta_{s} \times \frac{U(\theta_{s})}{\sqrt{3}}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng các quả cân $u_{11}(p)$ , k = 2:
| $u_{11}(p) = \frac{p_{s} \times \rho_{a}}{\rho_{Ms}^{2}} \times \frac{U(\rho_{Ms})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng môi chất truyền áp suất $u_{12}(p)$ , k = 2:
| $u_{12}(p) = \frac{p_{s} \times A_{0s} \times k}{M_{s}} \times \frac{U(\rho_{f})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chu vi píttông $u_{13}(p)$ , k = 2:
```

#### F093 · `3ac4d49f` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/3ac4d49fa6cc18fe4144694de6a566f5`
- Mục: 6.3.3 Xác định độ chính xác (dòng 773 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ lực tác dụng theo phương thẳng đứng $u_{10}(p)$ . Lực tác dụng theo phương thẳng đứng: $F' = F \times cos\theta$ . Trong trường hợp khi $\theta < 0,5'$ , ĐKĐBĐ theo $\theta$ ước lượng bằng: $U(\theta) = 5,82 \times 10^{ - 4}rad$ và lấy theo phân bố hình chữ nhật.
| $u_{10}(p) = p \times sin\theta_{s} \times \frac{U(\theta_{s})}{\sqrt{3}}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng các quả cân $u_{11}(p)$ , k = 2:
| $u_{11}(p) = \frac{p_{s} \times \rho_{a}}{\rho_{Ms}^{2}} \times \frac{U(\rho_{Ms})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng môi chất truyền áp suất $u_{12}(p)$ , k = 2:
| $u_{12}(p) = \frac{p_{s} \times A_{0s} \times k}{M_{s}} \times \frac{U(\rho_{f})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chu vi píttông $u_{13}(p)$ , k = 2:
| $u_{13}(p) = \frac{p_{s} \times \gamma \times k}{g \times M_{s}} \times \frac{U(C_{s})}{k}$ |  |
```

#### F095 · `db4f554b` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/db4f554b23fd6ee4c43a826981974457`
- Mục: 6.3.3 Xác định độ chính xác (dòng 780 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ khối lượng riêng các quả cân $u_{11}(p)$ , k = 2:
| $u_{11}(p) = \frac{p_{s} \times \rho_{a}}{\rho_{Ms}^{2}} \times \frac{U(\rho_{Ms})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng môi chất truyền áp suất $u_{12}(p)$ , k = 2:
| $u_{12}(p) = \frac{p_{s} \times A_{0s} \times k}{M_{s}} \times \frac{U(\rho_{f})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chu vi píttông $u_{13}(p)$ , k = 2:
| $u_{13}(p) = \frac{p_{s} \times \gamma \times k}{g \times M_{s}} \times \frac{U(C_{s})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số sức căng bề mặt $u_{14}(p)$ , k = 2:
| $u_{14}(p) = \frac{p \times C_{s}}{g \times M_{s}} \times \frac{U(\gamma)}{k}$ |  |
```

#### F097 · `d0584b5c` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/d0584b5c0af72a8d86926ad3a2fe3348`
- Mục: 6.3.3 Xác định độ chính xác (dòng 787 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: u12: nhân A0s·k/Ms với U(ρf)/k khó khớp thứ nguyên với áp suất; người đo lường xác nhận.
- Câu đo dùng: không

```text
- ĐKĐBĐ khối lượng riêng môi chất truyền áp suất $u_{12}(p)$ , k = 2:
| $u_{12}(p) = \frac{p_{s} \times A_{0s} \times k}{M_{s}} \times \frac{U(\rho_{f})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chu vi píttông $u_{13}(p)$ , k = 2:
| $u_{13}(p) = \frac{p_{s} \times \gamma \times k}{g \times M_{s}} \times \frac{U(C_{s})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số sức căng bề mặt $u_{14}(p)$ , k = 2:
| $u_{14}(p) = \frac{p \times C_{s}}{g \times M_{s}} \times \frac{U(\gamma)}{k}$ |  |
| --- | --- |
ĐKĐBĐ tổng hợp giá trị áp suất chuẩn $u_{s}(p)$ :
| $u_{s}(p) = \sqrt{\sum_{i = 1}^{14}u_{i}^{2}(p)}$ |  |
```

#### F099 · `6a8ef862` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/6a8ef862c47075af34198d0a115f4a74`
- Mục: 6.3.3 Xác định độ chính xác (dòng 794 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ chu vi píttông $u_{13}(p)$ , k = 2:
| $u_{13}(p) = \frac{p_{s} \times \gamma \times k}{g \times M_{s}} \times \frac{U(C_{s})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số sức căng bề mặt $u_{14}(p)$ , k = 2:
| $u_{14}(p) = \frac{p \times C_{s}}{g \times M_{s}} \times \frac{U(\gamma)}{k}$ |  |
| --- | --- |
ĐKĐBĐ tổng hợp giá trị áp suất chuẩn $u_{s}(p)$ :
| $u_{s}(p) = \sqrt{\sum_{i = 1}^{14}u_{i}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.2 ĐKĐBĐ lực tác dụng lên píttông của AKKĐ, gồm các thành phần:
- ĐKĐBĐ diện tích hiệu dụng $u_{15}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
```

#### F101 · `aa8c2370` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/aa8c2370d3dcd450404ff7cf4f0af2f6`
- Mục: 6.3.3 Xác định độ chính xác (dòng 801 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ hệ số sức căng bề mặt $u_{14}(p)$ , k = 2:
| $u_{14}(p) = \frac{p \times C_{s}}{g \times M_{s}} \times \frac{U(\gamma)}{k}$ |  |
| --- | --- |
ĐKĐBĐ tổng hợp giá trị áp suất chuẩn $u_{s}(p)$ :
| $u_{s}(p) = \sqrt{\sum_{i = 1}^{14}u_{i}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.2 ĐKĐBĐ lực tác dụng lên píttông của AKKĐ, gồm các thành phần:
- ĐKĐBĐ diện tích hiệu dụng $u_{15}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{15}(p) = \frac{p}{A_{0,t}} + \frac{U(A_{0,t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số dãn nở áp suất $u_{16}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
```

#### F103 · `74117dbf` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/74117dbf3ff956927c3876211f4f1a26`
- Mục: 6.3.3 Xác định độ chính xác (dòng 808 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. (tổng bình phương u1..u14).
- Câu đo dùng: không

```text
ĐKĐBĐ tổng hợp giá trị áp suất chuẩn $u_{s}(p)$ :
| $u_{s}(p) = \sqrt{\sum_{i = 1}^{14}u_{i}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.2 ĐKĐBĐ lực tác dụng lên píttông của AKKĐ, gồm các thành phần:
- ĐKĐBĐ diện tích hiệu dụng $u_{15}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{15}(p) = \frac{p}{A_{0,t}} + \frac{U(A_{0,t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số dãn nở áp suất $u_{16}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{16}(p) = - p^{2} \times \frac{U(\lambda_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng quả cân và píttông $u_{17}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
```

#### F105 · `d330eec9` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/d330eec9f349f5bfb462acfa846efbcf`
- Mục: 6.3.3 Xác định độ chính xác (dòng 817 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Nối bằng dấu cộng, cần là phép nhân (so u2 của QTKĐ 1.190).
- Câu đo dùng: không

```text
- ĐKĐBĐ diện tích hiệu dụng $u_{15}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{15}(p) = \frac{p}{A_{0,t}} + \frac{U(A_{0,t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số dãn nở áp suất $u_{16}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{16}(p) = - p^{2} \times \frac{U(\lambda_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng quả cân và píttông $u_{17}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{17}(p) = \frac{p}{M_{t}} \times \frac{U(M_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ nhiệt độ píttông/xy lanh $u_{18}(p)$ , $U(t) = 2^{\circ}C$ :
| $u_{18}(p) = p \times (\alpha_{p,t} + \alpha_{c,t}) \times \frac{U(t)}{\sqrt{2}}$ |  |
```

#### F107 · `c6829b60` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/c6829b602022b5cedf7dbdfcdbdd0e4c`
- Mục: 6.3.3 Xác định độ chính xác (dòng 824 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ hệ số dãn nở áp suất $u_{16}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{16}(p) = - p^{2} \times \frac{U(\lambda_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng quả cân và píttông $u_{17}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{17}(p) = \frac{p}{M_{t}} \times \frac{U(M_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ nhiệt độ píttông/xy lanh $u_{18}(p)$ , $U(t) = 2^{\circ}C$ :
| $u_{18}(p) = p \times (\alpha_{p,t} + \alpha_{c,t}) \times \frac{U(t)}{\sqrt{2}}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số dãn nở nhiệt $u_{19}(p)$ . ĐKĐBĐ hệ số dãn nở nhiệt có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C:
| $u_{19}(p) = p \times U(\alpha_{p,t} + \alpha_{c,t}) \times \frac{\Delta t}{\sqrt{2}}$ |  |
```

#### F109 · `c4400927` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/c4400927b6c91ac22fb60a28b228b6ff`
- Mục: 6.3.3 Xác định độ chính xác (dòng 831 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ khối lượng quả cân và píttông $u_{17}(p)$ được lấy từ kết quả hiệu chuẩn (k = 2):
| $u_{17}(p) = \frac{p}{M_{t}} \times \frac{U(M_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ nhiệt độ píttông/xy lanh $u_{18}(p)$ , $U(t) = 2^{\circ}C$ :
| $u_{18}(p) = p \times (\alpha_{p,t} + \alpha_{c,t}) \times \frac{U(t)}{\sqrt{2}}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số dãn nở nhiệt $u_{19}(p)$ . ĐKĐBĐ hệ số dãn nở nhiệt có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C:
| $u_{19}(p) = p \times U(\alpha_{p,t} + \alpha_{c,t}) \times \frac{\Delta t}{\sqrt{2}}$ |  |
| --- | --- |
- ĐKĐBĐ gia tốc trọng trường $u_{20}(p)$ , k = 3:
| $u_{20}(p) = \frac{p}{g} \times \frac{U(g)}{k}$ |  |
```

#### F111 · `d1e80738` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/d1e807383dd7baadec9a156887e2fb28`
- Mục: 6.3.3 Xác định độ chính xác (dòng 835 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Giá trị quy định cố định, không phải công thức tính từ số liệu.
- Câu đo dùng: không

```text
| --- | --- |
- ĐKĐBĐ nhiệt độ píttông/xy lanh $u_{18}(p)$ , $U(t) = 2^{\circ}C$ :
| $u_{18}(p) = p \times (\alpha_{p,t} + \alpha_{c,t}) \times \frac{U(t)}{\sqrt{2}}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số dãn nở nhiệt $u_{19}(p)$ . ĐKĐBĐ hệ số dãn nở nhiệt có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C:
| $u_{19}(p) = p \times U(\alpha_{p,t} + \alpha_{c,t}) \times \frac{\Delta t}{\sqrt{2}}$ |  |
| --- | --- |
- ĐKĐBĐ gia tốc trọng trường $u_{20}(p)$ , k = 3:
| $u_{20}(p) = \frac{p}{g} \times \frac{U(g)}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng không khí $u_{21}(p)$ , k = 3:
```

#### F112 · `ff8677c7` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/ff8677c78b6b31c081ed55a66657e6b3`
- Mục: 6.3.3 Xác định độ chính xác (dòng 838 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ nhiệt độ píttông/xy lanh $u_{18}(p)$ , $U(t) = 2^{\circ}C$ :
| $u_{18}(p) = p \times (\alpha_{p,t} + \alpha_{c,t}) \times \frac{U(t)}{\sqrt{2}}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số dãn nở nhiệt $u_{19}(p)$ . ĐKĐBĐ hệ số dãn nở nhiệt có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C:
| $u_{19}(p) = p \times U(\alpha_{p,t} + \alpha_{c,t}) \times \frac{\Delta t}{\sqrt{2}}$ |  |
| --- | --- |
- ĐKĐBĐ gia tốc trọng trường $u_{20}(p)$ , k = 3:
| $u_{20}(p) = \frac{p}{g} \times \frac{U(g)}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng không khí $u_{21}(p)$ , k = 3:
| $u_{21}(p) = \frac{p}{\rho_{Mt} - \rho_{a}} \times \frac{U(\rho_{a})}{k}$ |  |
```

#### F114 · `19b577eb` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/19b577ebc6fe09b57472685caee8a662`
- Mục: 6.3.3 Xác định độ chính xác (dòng 845 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `p*u*(alpha_pt+alpha_ct)*(delta_t)/(sqrt(2))`
- Nhận xét: Chia Δt cho √2, trong khi F078 (cùng loại, phía chuẩn) chia 2: xác nhận hệ số.
- Câu đo dùng: không

```text
- ĐKĐBĐ hệ số dãn nở nhiệt $u_{19}(p)$ . ĐKĐBĐ hệ số dãn nở nhiệt có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C:
| $u_{19}(p) = p \times U(\alpha_{p,t} + \alpha_{c,t}) \times \frac{\Delta t}{\sqrt{2}}$ |  |
| --- | --- |
- ĐKĐBĐ gia tốc trọng trường $u_{20}(p)$ , k = 3:
| $u_{20}(p) = \frac{p}{g} \times \frac{U(g)}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng không khí $u_{21}(p)$ , k = 3:
| $u_{21}(p) = \frac{p}{\rho_{Mt} - \rho_{a}} \times \frac{U(\rho_{a})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ lực tác dụng so với phương thẳng đứng $u_{22}(p)$ :
| $u_{22}(p) = p \times sin\theta_{t} \times \frac{U(\theta_{t})}{\sqrt{3}}$ |  |
```

#### F116 · `b897b6ef` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/b897b6ef1d4d52671dd0a73a89572532`
- Mục: 6.3.3 Xác định độ chính xác (dòng 852 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ gia tốc trọng trường $u_{20}(p)$ , k = 3:
| $u_{20}(p) = \frac{p}{g} \times \frac{U(g)}{k}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng không khí $u_{21}(p)$ , k = 3:
| $u_{21}(p) = \frac{p}{\rho_{Mt} - \rho_{a}} \times \frac{U(\rho_{a})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ lực tác dụng so với phương thẳng đứng $u_{22}(p)$ :
| $u_{22}(p) = p \times sin\theta_{t} \times \frac{U(\theta_{t})}{\sqrt{3}}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng các quả cân $u_{23}(p)$ , k = 2:
| $u_{23}(p) = \frac{p \times \rho_{a}}{\rho_{Mt}^{2}} \times \frac{U(\rho_{Mt})}{k}$ |  |
```

#### F118 · `260be7c5` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/260be7c5d8be3433a3f6435daceee70b`
- Mục: 6.3.3 Xác định độ chính xác (dòng 859 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ khối lượng riêng không khí $u_{21}(p)$ , k = 3:
| $u_{21}(p) = \frac{p}{\rho_{Mt} - \rho_{a}} \times \frac{U(\rho_{a})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ lực tác dụng so với phương thẳng đứng $u_{22}(p)$ :
| $u_{22}(p) = p \times sin\theta_{t} \times \frac{U(\theta_{t})}{\sqrt{3}}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng các quả cân $u_{23}(p)$ , k = 2:
| $u_{23}(p) = \frac{p \times \rho_{a}}{\rho_{Mt}^{2}} \times \frac{U(\rho_{Mt})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chu vi píttông $u_{24}(p)$ , k = 2:
| $u_{24}(p) = \frac{p_{s} \times \gamma}{g \times M_{t}} \times \frac{U(C_{t})}{k}$ |  |
```

#### F120 · `adc75fc7` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/adc75fc7689035ecf67d7b3ee66add56`
- Mục: 6.3.3 Xác định độ chính xác (dòng 866 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ lực tác dụng so với phương thẳng đứng $u_{22}(p)$ :
| $u_{22}(p) = p \times sin\theta_{t} \times \frac{U(\theta_{t})}{\sqrt{3}}$ |  |
| --- | --- |
- ĐKĐBĐ khối lượng riêng các quả cân $u_{23}(p)$ , k = 2:
| $u_{23}(p) = \frac{p \times \rho_{a}}{\rho_{Mt}^{2}} \times \frac{U(\rho_{Mt})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chu vi píttông $u_{24}(p)$ , k = 2:
| $u_{24}(p) = \frac{p_{s} \times \gamma}{g \times M_{t}} \times \frac{U(C_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số sức căng bề mặt $u_{25}(p)$ , k = 2:
| $u_{25}(p) = \frac{p \times C_{t}}{g \times M_{t}} \times \frac{U(\gamma)}{k}$ |  |
```

#### F122 · `6f6a0b51` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/6f6a0b51ef9549f35edae8f9ee9f54ab`
- Mục: 6.3.3 Xác định độ chính xác (dòng 873 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ khối lượng riêng các quả cân $u_{23}(p)$ , k = 2:
| $u_{23}(p) = \frac{p \times \rho_{a}}{\rho_{Mt}^{2}} \times \frac{U(\rho_{Mt})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ chu vi píttông $u_{24}(p)$ , k = 2:
| $u_{24}(p) = \frac{p_{s} \times \gamma}{g \times M_{t}} \times \frac{U(C_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số sức căng bề mặt $u_{25}(p)$ , k = 2:
| $u_{25}(p) = \frac{p \times C_{t}}{g \times M_{t}} \times \frac{U(\gamma)}{k}$ |  |
| --- | --- |
ĐKĐBĐ tổng hợp của lực tác dụng lên píttông của AKKĐ:
| $u_{s}(p) = \sqrt{\sum_{i = 16}^{25}u_{i}^{2}(p)}$ |  |
```

#### F124 · `2874ca3b` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/2874ca3b08348cd9d9adc56aa32df751`
- Mục: 6.3.3 Xác định độ chính xác (dòng 880 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ chu vi píttông $u_{24}(p)$ , k = 2:
| $u_{24}(p) = \frac{p_{s} \times \gamma}{g \times M_{t}} \times \frac{U(C_{t})}{k}$ |  |
| --- | --- |
- ĐKĐBĐ hệ số sức căng bề mặt $u_{25}(p)$ , k = 2:
| $u_{25}(p) = \frac{p \times C_{t}}{g \times M_{t}} \times \frac{U(\gamma)}{k}$ |  |
| --- | --- |
ĐKĐBĐ tổng hợp của lực tác dụng lên píttông của AKKĐ:
| $u_{s}(p) = \sqrt{\sum_{i = 16}^{25}u_{i}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.3 ĐKĐBĐ tổng hợp:
| $u_{c}(p) = \sqrt{u_{A}^{2}(p) + u_{s}^{2}(p) + u_{t}^{2}(p)}$ |  |
```

#### F126 · `13211173` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/13211173f363f91ecfb8a7bd135f5ae7`
- Mục: 6.3.3 Xác định độ chính xác (dòng 887 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức thành phần độ không đảm bảo; chưa có biểu thức, điền tay hoặc "Phân tích lại" rồi kiểm biến và đơn vị.
- Câu đo dùng: không

```text
- ĐKĐBĐ hệ số sức căng bề mặt $u_{25}(p)$ , k = 2:
| $u_{25}(p) = \frac{p \times C_{t}}{g \times M_{t}} \times \frac{U(\gamma)}{k}$ |  |
| --- | --- |
ĐKĐBĐ tổng hợp của lực tác dụng lên píttông của AKKĐ:
| $u_{s}(p) = \sqrt{\sum_{i = 16}^{25}u_{i}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.3 ĐKĐBĐ tổng hợp:
| $u_{c}(p) = \sqrt{u_{A}^{2}(p) + u_{s}^{2}(p) + u_{t}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.4 ĐKĐBĐ mở rộng:
| $U = k \times u_{c}(p)$ |  |
```

#### F127 · `2488de39` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/2488de39591274277e10761a1dbf2ebd`
- Mục: 6.3.3 Xác định độ chính xác (dòng 894 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Tổng i = 16..25 đặt tên u_s, trong khi F128 cộng u_s và u_t: khả năng phải là u_t.
- Câu đo dùng: không

```text
ĐKĐBĐ tổng hợp của lực tác dụng lên píttông của AKKĐ:
| $u_{s}(p) = \sqrt{\sum_{i = 16}^{25}u_{i}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.3 ĐKĐBĐ tổng hợp:
| $u_{c}(p) = \sqrt{u_{A}^{2}(p) + u_{s}^{2}(p) + u_{t}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.4 ĐKĐBĐ mở rộng:
| $U = k \times u_{c}(p)$ |  |
| --- | --- |
6.3.3.3 Sai số áp suất tính theo gia tốc trọng trường tại nơi đo (g) so với áp suất danh nghĩa (gs):
| $\Delta p = \frac{M}{A_{0t}} \times (g_{s} - g)$ |  |
```

#### F128 · `86446689` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/864466891a21cd74ac887f7283779b0e`
- Mục: 6.3.3 Xác định độ chính xác (dòng 901 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `sqrt(u_a**(2)*(p)+u_s**(2)*(p)+u_t**(2)*(p))`
- Nhận xét: Khớp; gõ tay biểu thức. Gợi ý tự động hiểu "u(p)" thành phép nhân với p, không dùng.
- Câu đo dùng: không

```text
6.3.3.2.3 ĐKĐBĐ tổng hợp:
| $u_{c}(p) = \sqrt{u_{A}^{2}(p) + u_{s}^{2}(p) + u_{t}^{2}(p)}$ |  |
| --- | --- |
6.3.3.2.4 ĐKĐBĐ mở rộng:
| $U = k \times u_{c}(p)$ |  |
| --- | --- |
6.3.3.3 Sai số áp suất tính theo gia tốc trọng trường tại nơi đo (g) so với áp suất danh nghĩa (gs):
| $\Delta p = \frac{M}{A_{0t}} \times (g_{s} - g)$ |  |
| --- | --- |
Nếu áp suất danh nghĩa trên quả cân được ghi khắc theo gia tốc trọng trường nơi đo thì sai số áp suất tính theo gia tốc trọng trường tại nơi đo bằng 0.
```

#### F129 · `4d59413f` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/4d59413f65e1763537d006760307f5ee`
- Mục: 6.3.3 Xác định độ chính xác (dòng 908 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `k*u_c*(p)`
- Nhận xét: Khớp; gõ tay biểu thức. Gợi ý tự động hiểu "u(p)" thành phép nhân với p, không dùng.
- Câu đo dùng: không

```text
6.3.3.2.4 ĐKĐBĐ mở rộng:
| $U = k \times u_{c}(p)$ |  |
| --- | --- |
6.3.3.3 Sai số áp suất tính theo gia tốc trọng trường tại nơi đo (g) so với áp suất danh nghĩa (gs):
| $\Delta p = \frac{M}{A_{0t}} \times (g_{s} - g)$ |  |
| --- | --- |
Nếu áp suất danh nghĩa trên quả cân được ghi khắc theo gia tốc trọng trường nơi đo thì sai số áp suất tính theo gia tốc trọng trường tại nơi đo bằng 0.
```

#### F130 · `d5e91ba2` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/d5e91ba263ecdd8cdd808dd035195da7`
- Mục: 6.3.3 Xác định độ chính xác (dòng 915 của Markdown)
- Biểu thức trích: `((m)/(a_0t)) * (g_s - g)`, kết quả [thiếu]
- Biến: a_0t [thiếu], g [thiếu], g_s [thiếu], m [thiếu]
- Nhận xét: Khớp; điền đơn vị (kg, m2, m/s2; kết quả Pa).
- Câu đo dùng: không

```text
6.3.3.3 Sai số áp suất tính theo gia tốc trọng trường tại nơi đo (g) so với áp suất danh nghĩa (gs):
| $\Delta p = \frac{M}{A_{0t}} \times (g_{s} - g)$ |  |
| --- | --- |
Nếu áp suất danh nghĩa trên quả cân được ghi khắc theo gia tốc trọng trường nơi đo thì sai số áp suất tính theo gia tốc trọng trường tại nơi đo bằng 0.
```

#### F131 · `8989ff5d` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/8989ff5df2b0d4295dbb146e076961d4`
- Mục: 6.3.3 Xác định độ chính xác (dòng 924 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Khớp; điền tay sqrt(dp**2+u**2)/p.
- Câu đo dùng: không

```text
6.3.3.4 Độ chính xác (sai số tương đối) của áp kế píttông tại nơi đo (g) được tính bằng công thức:
| $\delta = \frac{\sqrt{(\Delta p)^{2} + (U(p))^{2}}}{p}$ |  |
| --- | --- |
Nếu áp suất danh nghĩa trên quả cân được ghi khắc theo gia tốc trọng trường nơi đo thì độ chính xác của áp kế píttông tại nơi đo (g) được tính bằng:
| $\delta = \frac{U(p)}{p}$ |  |
| --- | --- |
Kết quả đo đạt yêu cầu nếu độ chính xác nằm trong giới hạn cho phép được quy định tại thông số kỹ thuật của AKKĐ.
```

#### F132 · `9d46015c` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/9d46015c2653b0e38490c6e0f5a34a3f`
- Mục: 6.3.3 Xác định độ chính xác (dòng 931 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Khớp; gõ u/p.
- Câu đo dùng: không

```text
Nếu áp suất danh nghĩa trên quả cân được ghi khắc theo gia tốc trọng trường nơi đo thì độ chính xác của áp kế píttông tại nơi đo (g) được tính bằng:
| $\delta = \frac{U(p)}{p}$ |  |
| --- | --- |
Kết quả đo đạt yêu cầu nếu độ chính xác nằm trong giới hạn cho phép được quy định tại thông số kỹ thuật của AKKĐ.
```

#### F133 · `1aae98e0` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/1aae98e04dd6b1be66dd5b398772a3cd`
- Mục: Mẫu biên bản kiểm định (dòng 1097 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức bỏ dở (kết thúc bằng "=") trong mẫu biên bản.
- Câu đo dùng: không

```text
U(p) = (với k = 2)
$\Delta p = \frac{M}{A_{0t}} \times (g_{s} - g) =$
Độ chính xác: d =
A.4 Kết luận: Đạt yêu cầu kỹ thuật đo lường.
```

#### F134 · `efd1c44b` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/efd1c44b1c01b323a64febb281541605`
- Mục: Mẫu biên bản kiểm định (dòng 1097 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Công thức bỏ dở (kết thúc bằng "=") trong mẫu biên bản.
- Câu đo dùng: không

```text
U(p) = (với k = 2)
$\Delta p = \frac{M}{A_{0t}} \times (g_{s} - g) =$
Độ chính xác: d =
A.4 Kết luận: Đạt yêu cầu kỹ thuật đo lường.
```

#### F176 · `ed9804be` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/ed9804be53f0cac07bc07481c46881a3`
- Mục: (Quy định) (dòng 1427 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Kết quả số của ví dụ tính, không phải công thức.
- Câu đo dùng: không

```text
| $u_{14}(p)$ | $\gamma,\text{N/}\text{m}^{2}$ | 3,09E-02 | $\frac{p \times C_{s}}{2 \times g \times M_{s}}$ | 1,27E+02 | 1,00E-04 | 1,27E-02 | 1,61E-04 |
| $\begin{matrix} \sum_{i = 1}^{14}u_{i}^{2} = \text{4,15E+02,P}\text{a}^{2} \\ U_{Bs} = \text{2,04E+01,Pa} \end{matrix}$ |  |  |  |  |  |  |  |
Phụ lục D (kết thúc)
2/ ĐKĐBĐ của lực tác dụng lên píttông của AKKĐ tại áp suất P = 5,2111×10+05 Pa
| $u_{i}(p)$ |  | Đại lượng | Giá trị / đại lượng |  | Hệ số độ nhạy |  |  | Giá trị / hệ số |  | U (đại lượng) | $u_{i}(p),\text{Pa}$ | $u_{i}^{2}(p),\text{P}\text{a}^{\text{2}}$ |  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $u_{15}(p)$ |  | A0t, m2 | 8,05E-05 |  | $\frac{p}{2A_{0,t}}$ |  |  | 2,10E+01 |  | 2,91E-09 | 6,10E-08 | 3,72E-15 |  |
| $u_{16}(p)$ |  | $\lambda_{t},\text{1/Pa}$ | 4,51E-11 |  | $\frac{p^{2}}{2}$ |  |  | 1,36E+11 |  | 1,16E-11 | 1,57E+00 | 2,47E+00 |  |
| $u_{17}(p)$ |  | Mt, kg | 4,29E+00 |  | $\frac{p}{2M_{t}}$ |  |  | 1,12E+06 |  | 1,56E-05 | 1,74E+01 | 3,04E+02 |  |
| $u_{18}(p)$ |  | $t_{t},^{\circ}C$ | -4,00E+00 |  | $\frac{p \times (\alpha_{p,t} + \alpha_{c,t})}{\sqrt{2}}$ |  |  | 3,35E+00 |  | 2,00E+00 | 6,71E+00 | 4,50E+01 |  |
| $u_{19}(p)$ |  | $\begin{matrix} (\alpha_{p,t} + \alpha_{c,t}), \\ 1/^{\circ}C \end{matrix}$ | 9,10E-06 |  | $\frac{p \times \Delta t}{\sqrt{2}}$ |  |  | -1,04E+06 |  | 1,00E-07 | -1,04E-01 | 1,09E-02 |  |
```

#### F210 · `4113e678` · bỏ qua (✕)

- Mở: `#cong-thuc/QTKD_1.159_2021_ND_FINAL/4113e678ec1e0e807da4da3ae85a9ac7`
- Mục: (Quy định) (dòng 1448 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Kết quả số của ví dụ tính, không phải công thức.
- Câu đo dùng: không

```text
| $u_{25}(p)$ |  | $\gamma,\text{N/}\text{m}^{2}$ | 3,09E-02 |  | $\frac{p \times C_{t}}{2 \times g \times M_{t}}$ |  |  | 3,08E+02 |  | 1,00E-04 | 3,08E-02 | 9,49E-04 |  |
| $\begin{matrix} \sum_{i = 15}^{25}u_{i}^{2} = \text{6,42E+02,P}\text{a}^{2} \\ U_{Bt} = \text{2,53E+01,Pa} \end{matrix}$ |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Uc(p) = |  |  | 36,3 |  | Pa |  |  |  |  |  |  |  |  |
| Uexp(p) = |  |  | 72,6 |  | Pa | (k = 2) |  |  |  |  |  |  |  |
| Độ chính xác = |  |  | 0,0144 |  | % | (k = 2) |  |  |  |  |  |  |  |
Kết quả cuối cùng
| Diện tích hiệu dụng của píttông: | Ao = | (8,051516×10-5 ± 2,91×10-9) m2 |
| --- | --- | --- |
| Hệ số dãn nở áp suất: | λ = | (4,5×10-11 ± 1,2×10-11) 1/Pa |
| ĐKĐBĐ: | uC = | 36,3 Pa |
|  | U = | 72,6 Pa (k = 2) |
```

### QTKĐ 1.160 — Áp kế chuẩn hiện số và lò xo

#### F001 · `4cef2516` · khớp

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/4cef2516cae3c2a3e03ec7d072162aca`
- Mục: 4.2.1 Yêu cầu lắp đặt (dòng 180 của Markdown)
- Biểu thức trích: `rho*g*h`, kết quả [Pa]
- Biến: rho [kg/m3] Khối lượng riêng môi trường, g [m/s2] Gia tốc trọng trường, h [m] Chênh cao có dấu giữa hai mốc
- Nhận xét: Bù cột chất lỏng ρ·g·h, đơn vị đủ.
- Câu đo dùng: không

```text
Chú ý: Nếu có chênh lệch chiều cao cột chất lỏng thì phải tính bù áp suất theo công thức:
$ \Delta P_{0}=ρ×g×h (1) $
trong đó:
ΔP0 là áp suất do chênh lệch chiều cao cột chất lỏng gây ra, Pa;
ρ là khối lượng riêng của môi trường truyền áp suất, kg/m3;
g là giá trị gia tốc tại nơi kiểm định, m/s2;
h là chênh lệch chiều cao giữa hai điểm mốc cơ sở của AKKĐ và chuẩn, m.
```

#### F002 · `cc1ec651` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/cc1ec6515c336db128684f94d1f82251`
- Mục: 5.3.1 Xác định sai số (dòng 341 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Phương trình áp kế pít tông.
- Câu đo dùng: không

```text
- Trường hợp sử dụng chuẩn là áp kế chuẩn, chân không kế chuẩn kiểu píttông để kiểm định các AKKĐ thì phải áp dụng phương trình cơ bản của áp kế píttông tính giá trị áp suất tạo bởi chuẩn (dựa vào nguyên lý cấu tạo của áp kế píttông chuẩn để xác định các thành phần ảnh hưởng tới giá trị áp suất tạo bởi chuẩn).
$ P_{c}=\frac{\sum{M_{c}×g×\left( 1-\frac{ρ_{a}}{ρ_{M,c}} \right)+γ×C_{c}}}{A_{0,c}\left( 1+λ_{c} \right)\left[ 1+\left( α_{p,c}+α_{x,c} \right)×\left( t-t_{r} \right) \right]}+\left( ρ_{f}-ρ_{a} \right)×g×h+P_{vac} (2) $
trong đó:
Mc là khối lượng của các quả cân, đĩa cân gốc, píttông chuẩn, kg;
M,c là khối lượng riêng của các quả cân, đĩa cân, píttông của chuẩn, kg/m3;
Ao,c là diện tích hiệu dụng của píttông của áp kế píttông chuẩn, m2;
c là hệ số dãn nở do áp suất của píttông/xylanh chuẩn, 1/Pa;
p,c là hệ số dãn nở nhiệt của píttông chuẩn, 1/°C;
x,c là hệ số dãn nở nhiệt của xy lanh chuẩn, 1/°C;
tc là nhiệt độ của píttông/xylanh chuẩn, °C;
tref là nhiệt độ quy chuẩn: 23 °C;
```

#### F003 · `57b908a0` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/57b908a0a1baa02500fc243f7073f781`
- Mục: 5.3.1 Xác định sai số (dòng 375 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(3.484*4*p_at-h*(0.002*52*t-0.020*582))/(1*000*(t+273.15))`
- Nhận xét: Cả số hạng ẩm cũng bị chia 1000 (tử 3,484 4·Pat tính theo Pa): hiệu chính ẩm gần như mất, ρa lệch khoảng 0,5 %. Gợi ý tự động còn đọc "3,484 4" thành 3,484 × 4: nếu duyệt phải gõ tay 3.4844.
- Câu đo dùng: không

```text
a là khối lượng riêng của không khí được tính theo công thức sau:
$ ρ_{a}=\frac{3,484 4×P_{at}-H×\left( 0,002 52×t-0,020 582 \right)}{1 000×\left( t+273,15 \right)} (3) $
trong đó:
Pat là áp suất khí quyển, Pa;
H là độ ẩm tương đối của môi trường không khí, %;
t là nhiệt độ môi trường không khí, °C.
```

#### F004 · `c3030b09` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/c3030b092f615b99045a3e0c9fb38516`
- Mục: 5.3.1 Xác định sai số (dòng 387 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `abs(mean(p_k)-p_c)+u_c`
- Nhận xét: Khớp; "Phân tích lại" cho abs(mean(p_k)-p_c)+u_c, điền đơn vị Pa.
- Câu đo dùng: không

```text
- Sai số của áp kế ΔP được xác định theo công thức sau:
$ \Delta P=\left| \frac{\sum_{i=1}^{n}{P_{k,i}}}{n}-P_{C} \right|+U_{c} (4) $
trong đó:
n là tổng số loạt đo;
Pk,i là giá trị áp suất đọc được trên áp kế cần kiểm định tại loạt đo thứ i, Pa;
Pc là giá trị áp suất đọc được trên chuẩn, Pa;
Uc là độ không đảm bảo đo mở rộng (được đánh giá theo hướng dẫn tại Phụ lục D).
```

#### F005 · `34e96e57` · khớp

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/34e96e57ed52897a4072554d41a83352`
- Mục: Đánh giá độ không đảm bảo đo (dòng 706 của Markdown)
- Biểu thức trích: `a+b*x`, kết quả [Pa]
- Biến: a [Pa] Hệ số chặn a, b [1] Hệ số góc b, x [Pa] Áp suất chuẩn X
- Nhận xét: Đường hồi quy Y = a + bX.
- Câu đo dùng: không

```text
Vì X và Y có mối quan hệ tuyến tính nên công thức thể hiện mối tương quan là:
| $ Y=a+b×X $ |  |
| --- | --- |
Giá trị của hệ số a, b được tìm bằng phương pháp bình phương cực tiểu:
| $ \overline{x}=\frac{\sum{x_{i}}}{n} $ |  |
| --- | --- |
| $ \overline{y}=\frac{\sum{y_{i}}}{n} $ |  |
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
```

#### F006 · `eeded91b` · khớp

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/eeded91bdedf5512d8fa651b041d6111`
- Mục: Đánh giá độ không đảm bảo đo (dòng 713 của Markdown)
- Biểu thức trích: `mean(readings)`, kết quả [Pa]
- Biến: readings [Pa] Các giá trị X_i
- Nhận xét: Trung bình; giữ biểu thức đang có (gợi ý mới để trống, đừng ghi đè).
- Câu đo dùng: không

```text
Giá trị của hệ số a, b được tìm bằng phương pháp bình phương cực tiểu:
| $ \overline{x}=\frac{\sum{x_{i}}}{n} $ |  |
| --- | --- |
| $ \overline{y}=\frac{\sum{y_{i}}}{n} $ |  |
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
Dùng phương pháp bình phương cực tiểu để lập biểu thức tính toán độ không đảm bảo đo kiểu A
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
```

#### F007 · `1948fa9a` · khớp

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/1948fa9a75d4d7626b566f0d54cba2d8`
- Mục: Đánh giá độ không đảm bảo đo (dòng 715 của Markdown)
- Biểu thức trích: `mean(readings)`, kết quả [Pa]
- Biến: readings [Pa] Các giá trị Y_i
- Nhận xét: Trung bình; giữ biểu thức đang có (gợi ý mới để trống, đừng ghi đè).
- Câu đo dùng: không

```text
| --- | --- |
| $ \overline{y}=\frac{\sum{y_{i}}}{n} $ |  |
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
Dùng phương pháp bình phương cực tiểu để lập biểu thức tính toán độ không đảm bảo đo kiểu A
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
| --- | --- |
trong đó:
```

#### F008 · `404ea1db` · khớp

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/404ea1db3ea2fa5ad22334b967b68e79`
- Mục: Đánh giá độ không đảm bảo đo (dòng 716 của Markdown)
- Biểu thức trích: `slope(xs,ys)`, kết quả [1]
- Biến: xs [Pa] Các áp suất chuẩn X_i, ys [Pa] Các chỉ thị Y_i tương ứng
- Nhận xét: Hệ số hồi quy b, a: dạng chuẩn.
- Câu đo dùng: không

```text
| $ \overline{y}=\frac{\sum{y_{i}}}{n} $ |  |
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
Dùng phương pháp bình phương cực tiểu để lập biểu thức tính toán độ không đảm bảo đo kiểu A
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
| --- | --- |
trong đó:
- Sa là độ lệch chuẩn của a:
```

#### F009 · `bad2479e` · khớp

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/bad2479ed1150451f5533080cb33188b`
- Mục: Đánh giá độ không đảm bảo đo (dòng 717 của Markdown)
- Biểu thức trích: `y_mean-b*x_mean`, kết quả [Pa]
- Biến: y_mean [Pa] Trung bình Y, b [1] Hệ số góc b, x_mean [Pa] Trung bình X
- Nhận xét: Hệ số hồi quy b, a: dạng chuẩn.
- Câu đo dùng: không

```text
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
Dùng phương pháp bình phương cực tiểu để lập biểu thức tính toán độ không đảm bảo đo kiểu A
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
| --- | --- |
trong đó:
- Sa là độ lệch chuẩn của a:
| $ S_{a}=S_{y}×\sqrt{\frac{\sum{x_{i}^{2}}}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}} } $ |  |
```

#### F010 · `412e51c7` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/412e51c7d705744c0bcac0e22936f34d`
- Mục: Đánh giá độ không đảm bảo đo (dòng 729 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Công thức khớp chuẩn.
- Câu đo dùng: không

```text
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
| --- | --- |
trong đó:
- Sa là độ lệch chuẩn của a:
| $ S_{a}=S_{y}×\sqrt{\frac{\sum{x_{i}^{2}}}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}} } $ |  |
| --- | --- |
- Sb là độ lệch chuẩn của b:
| $ S_{b}=S_{y}×\sqrt{\frac{n}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}}} $ |  |
| --- | --- |
- Sy là độ lệch chuẩn của Y:
```

#### F011 · `ed23eba6` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/ed23eba62819ad718fb1637c410b1d00`
- Mục: Đánh giá độ không đảm bảo đo (dòng 738 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Mẫu số ghi nΣ{x² − (Σx)²}; chuẩn là nΣx² − (Σx)².
- Câu đo dùng: không

```text
- Sa là độ lệch chuẩn của a:
| $ S_{a}=S_{y}×\sqrt{\frac{\sum{x_{i}^{2}}}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}} } $ |  |
| --- | --- |
- Sb là độ lệch chuẩn của b:
| $ S_{b}=S_{y}×\sqrt{\frac{n}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}}} $ |  |
| --- | --- |
- Sy là độ lệch chuẩn của Y:
| $ S_{y}=\sqrt{\frac{\sum{\left( y_{i}-a-bx_{i} \right)}}{n-2}} $ |  |
| --- | --- |
- r(a,b) là hệ số tương quan:
| $ r\left( a,b \right)=-\frac{\sum{x_{i}}}{\sqrt{n\sum{x_{i}^{2}}}} $ |  |
```

#### F012 · `8abf1696` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/8abf1696cb3d737ed5e87b65e0ba2e3e`
- Mục: Đánh giá độ không đảm bảo đo (dòng 745 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Mẫu số ghi nΣ{x² − (Σx)²}; chuẩn là nΣx² − (Σx)².
- Câu đo dùng: không

```text
- Sb là độ lệch chuẩn của b:
| $ S_{b}=S_{y}×\sqrt{\frac{n}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}}} $ |  |
| --- | --- |
- Sy là độ lệch chuẩn của Y:
| $ S_{y}=\sqrt{\frac{\sum{\left( y_{i}-a-bx_{i} \right)}}{n-2}} $ |  |
| --- | --- |
- r(a,b) là hệ số tương quan:
| $ r\left( a,b \right)=-\frac{\sum{x_{i}}}{\sqrt{n\sum{x_{i}^{2}}}} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
D.2.2 Độ không đảm bảo đo của chuẩn: uch
```

#### F013 · `1c827459` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/1c827459bce18a8a5887a7d9ecadfbce`
- Mục: Đánh giá độ không đảm bảo đo (dòng 752 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Thiếu bình phương: phải là Σ(y − a − bx)² / (n − 2).
- Câu đo dùng: không

```text
- Sy là độ lệch chuẩn của Y:
| $ S_{y}=\sqrt{\frac{\sum{\left( y_{i}-a-bx_{i} \right)}}{n-2}} $ |  |
| --- | --- |
- r(a,b) là hệ số tương quan:
| $ r\left( a,b \right)=-\frac{\sum{x_{i}}}{\sqrt{n\sum{x_{i}^{2}}}} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
D.2.2 Độ không đảm bảo đo của chuẩn: uch
D.2.2.1 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế chuẩn kiểu chất lỏng, áp kế chuẩn, chân không kế chuẩn kiểu chỉ thị tương tự và chỉ thị số, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
- Độ không đảm bảo đo của áp suất chuẩn: uch1
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1, tính theo công thức:
```

#### F014 · `b647e610` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/b647e6105f0729b83518804cf774be4c`
- Mục: Đánh giá độ không đảm bảo đo (dòng 759 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Khớp chuẩn. Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ.
- Câu đo dùng: không

```text
- r(a,b) là hệ số tương quan:
| $ r\left( a,b \right)=-\frac{\sum{x_{i}}}{\sqrt{n\sum{x_{i}^{2}}}} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
D.2.2 Độ không đảm bảo đo của chuẩn: uch
D.2.2.1 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế chuẩn kiểu chất lỏng, áp kế chuẩn, chân không kế chuẩn kiểu chỉ thị tương tự và chỉ thị số, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
- Độ không đảm bảo đo của áp suất chuẩn: uch1
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1, tính theo công thức:
| $ u_{ch1}=\frac{U_{ch1}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của phương tiện đo áp suất khí quyển: uamb
```

#### F015 · `64c21a75` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/64c21a75f59222db16e3e449ac64c1ce`
- Mục: Đánh giá độ không đảm bảo đo (dòng 774 của Markdown)
- Biểu thức trích: `((u_ch1)/(k))`, kết quả [thiếu]
- Biến: k [thiếu], u_ch1 [thiếu]
- Nhận xét: Thành phần độ không đảm bảo của chuẩn; đơn vị Pa (k không thứ nguyên). "driffvalue" là lỗi chính tả của độ trôi.
- Câu đo dùng: không

```text
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1, tính theo công thức:
| $ u_{ch1}=\frac{U_{ch1}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của phương tiện đo áp suất khí quyển: uamb
Áp dụng khi sử dụng chuẩn đo áp suất tương đối và thiết bị đo áp suất khí quyển (Bảng 2) để kiểm định các áp kế đo áp suất tuyệt đối. Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uamb, tính theo công thức:
| $ u_{amb}=\frac{U_{amb}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo do độ ổn định của chuẩn: ustability
Thành phần này lấy từ thực nghiệm để có được độ tái lặp lại của chuẩn:
| $ u_{stability}=\frac{driffvalue}{\sqrt{3}} $ |  |
| --- | --- |
```

#### F016 · `fc59c150` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/fc59c150547d968e3800855b2ba15a99`
- Mục: Đánh giá độ không đảm bảo đo (dòng 783 của Markdown)
- Biểu thức trích: `((u_amb)/(k))`, kết quả [thiếu]
- Biến: k [thiếu], u_amb [thiếu]
- Nhận xét: Thành phần độ không đảm bảo của chuẩn; đơn vị Pa (k không thứ nguyên). "driffvalue" là lỗi chính tả của độ trôi.
- Câu đo dùng: không

```text
Áp dụng khi sử dụng chuẩn đo áp suất tương đối và thiết bị đo áp suất khí quyển (Bảng 2) để kiểm định các áp kế đo áp suất tuyệt đối. Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uamb, tính theo công thức:
| $ u_{amb}=\frac{U_{amb}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo do độ ổn định của chuẩn: ustability
Thành phần này lấy từ thực nghiệm để có được độ tái lặp lại của chuẩn:
| $ u_{stability}=\frac{driffvalue}{\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{ch}=\sqrt{u_{ch1}^{2}+u_{amb}^{2}+u_{stability}^{2}} $ |  |
| --- | --- |
D.2.2.2 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế píttông chuẩn, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
```

#### F017 · `e4208cdf` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/e4208cdf22e8719b703ebfc403955489`
- Mục: Đánh giá độ không đảm bảo đo (dòng 792 của Markdown)
- Biểu thức trích: `((driffvalue)/(sqrt(3)))`, kết quả [thiếu]
- Biến: driffvalue [thiếu]
- Nhận xét: Thành phần độ không đảm bảo của chuẩn; đơn vị Pa (k không thứ nguyên). "driffvalue" là lỗi chính tả của độ trôi.
- Câu đo dùng: không

```text
Thành phần này lấy từ thực nghiệm để có được độ tái lặp lại của chuẩn:
| $ u_{stability}=\frac{driffvalue}{\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{ch}=\sqrt{u_{ch1}^{2}+u_{amb}^{2}+u_{stability}^{2}} $ |  |
| --- | --- |
D.2.2.2 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế píttông chuẩn, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
- Độ không đảm bảo đo do độ ổn định của giá trị áp suất chuẩn: u1
Được lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo:
| $ u_{1}=a+b×p $ |  |
| --- | --- |
```

#### F018 · `4843a34e` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/4843a34e9aae01c71a4a0b650d52f09d`
- Mục: Đánh giá độ không đảm bảo đo (dòng 799 của Markdown)
- Biểu thức trích: `sqrt(u_ch1**(2)+u_amb**(2)+u_stability**(2))`, kết quả [thiếu]
- Biến: u_amb [thiếu], u_ch1 [thiếu], u_stability [thiếu]
- Nhận xét: Thành phần độ không đảm bảo của chuẩn; đơn vị Pa (k không thứ nguyên). "driffvalue" là lỗi chính tả của độ trôi.
- Câu đo dùng: không

```text
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{ch}=\sqrt{u_{ch1}^{2}+u_{amb}^{2}+u_{stability}^{2}} $ |  |
| --- | --- |
D.2.2.2 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế píttông chuẩn, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
- Độ không đảm bảo đo do độ ổn định của giá trị áp suất chuẩn: u1
Được lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo:
| $ u_{1}=a+b×p $ |  |
| --- | --- |
- Độ không đảm bảo đo của diện tích hiệu dụng: u2
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{A_{0,c}} $ , tính theo công thức:
| $ u_{2}=\frac{p}{A_{0,c}}×\frac{U_{A_{0,c}}}{k} $ |  |
```

#### F019 · `f1b757fd` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/f1b757fd404abe9fb513e257d5fab749`
- Mục: Đánh giá độ không đảm bảo đo (dòng 810 của Markdown)
- Biểu thức trích: `a+b*p`, kết quả [thiếu]
- Biến: a [thiếu], b [thiếu], p [thiếu]
- Nhận xét: u1 = a + b·p: tài liệu không cho đơn vị a, b.
- Câu đo dùng: không

```text
Được lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo:
| $ u_{1}=a+b×p $ |  |
| --- | --- |
- Độ không đảm bảo đo của diện tích hiệu dụng: u2
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{A_{0,c}} $ , tính theo công thức:
| $ u_{2}=\frac{p}{A_{0,c}}×\frac{U_{A_{0,c}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của hệ số dãn nở áp suất: u3
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{λ_{c}} $ , tính theo công thức:
| $ u_{3}=-p^{2}×\frac{U_{λ_{c}}}{k} $ |  |
| --- | --- |
```

#### F021 · `4468faf0` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/4468faf0502b12d199a4e4897bce2ee8`
- Mục: Đánh giá độ không đảm bảo đo (dòng 819 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: u2, u3, u4 theo giấy chứng nhận; kiểm đơn vị (u3 mang dấu âm, chỉ có nghĩa khi bình phương).
- Câu đo dùng: không

```text
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{A_{0,c}} $ , tính theo công thức:
| $ u_{2}=\frac{p}{A_{0,c}}×\frac{U_{A_{0,c}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của hệ số dãn nở áp suất: u3
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{λ_{c}} $ , tính theo công thức:
| $ u_{3}=-p^{2}×\frac{U_{λ_{c}}}{k} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
- Độ không đảm bảo đo của khối lượng quả cân píttông chuẩn: u4
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{M_{c}} $ , tính theo công thức:
| $ u_{4}=\frac{p}{M_{c}}×\frac{U_{M_{c}}}{k} $ |  |
```

#### F023 · `224e21c7` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/224e21c78f52df0deb8abbf62e3b4950`
- Mục: Đánh giá độ không đảm bảo đo (dòng 828 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: u2, u3, u4 theo giấy chứng nhận; kiểm đơn vị (u3 mang dấu âm, chỉ có nghĩa khi bình phương).
- Câu đo dùng: không

```text
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{λ_{c}} $ , tính theo công thức:
| $ u_{3}=-p^{2}×\frac{U_{λ_{c}}}{k} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
- Độ không đảm bảo đo của khối lượng quả cân píttông chuẩn: u4
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{M_{c}} $ , tính theo công thức:
| $ u_{4}=\frac{p}{M_{c}}×\frac{U_{M_{c}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của nhiệt độ píttông/xylanh chuẩn: u5
Nhiệt độ píttông/xylanh được đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng 1 °C và độ không đảm bảo đo có thể được lấy bằng Ut = 2 °C, tính theo công thức:
| $ u_{5}=p×\left( α_{p,c}+α_{c,c} \right)×\frac{U_{t}}{\sqrt{2}} $ |  |
```

#### F025 · `65d16e19` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/65d16e198ae91261a3bea3a1eb950a0b`
- Mục: Đánh giá độ không đảm bảo đo (dòng 839 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: u2, u3, u4 theo giấy chứng nhận; kiểm đơn vị (u3 mang dấu âm, chỉ có nghĩa khi bình phương).
- Câu đo dùng: không

```text
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{M_{c}} $ , tính theo công thức:
| $ u_{4}=\frac{p}{M_{c}}×\frac{U_{M_{c}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của nhiệt độ píttông/xylanh chuẩn: u5
Nhiệt độ píttông/xylanh được đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng 1 °C và độ không đảm bảo đo có thể được lấy bằng Ut = 2 °C, tính theo công thức:
| $ u_{5}=p×\left( α_{p,c}+α_{c,c} \right)×\frac{U_{t}}{\sqrt{2}} $ |  |
| --- | --- |
- Độ không đảm bảo đo của hệ số dãn nở nhiệt: u6
Độ không đảm bảo đo của hệ số dãn nở nhiệt của píttông/xylanh có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C, tính theo công thức:
| $ u_{6}=p_{c}×\left( α_{p,c}+α_{c,c} \right)×\frac{\Delta}{2} $ |  |
| --- | --- |
```

#### F026 · `3bf33a52` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/3bf33a52f919687766785b5d1d919474`
- Mục: Đánh giá độ không đảm bảo đo (dòng 848 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `p*(alpha_pc+alpha_cc)*(u_t)/(sqrt(2))`
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, điền tay rồi kiểm đơn vị.
- Câu đo dùng: không

```text
Nhiệt độ píttông/xylanh được đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng 1 °C và độ không đảm bảo đo có thể được lấy bằng Ut = 2 °C, tính theo công thức:
| $ u_{5}=p×\left( α_{p,c}+α_{c,c} \right)×\frac{U_{t}}{\sqrt{2}} $ |  |
| --- | --- |
- Độ không đảm bảo đo của hệ số dãn nở nhiệt: u6
Độ không đảm bảo đo của hệ số dãn nở nhiệt của píttông/xylanh có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C, tính theo công thức:
| $ u_{6}=p_{c}×\left( α_{p,c}+α_{c,c} \right)×\frac{\Delta}{2} $ |  |
| --- | --- |
- Độ không đảm bảo đo của gia tốc trọng trường: u7
Được lấy từ giấy chứng nhận hiệu chuẩn. Trường hợp gia tốc trọng trường tính theo vĩ độ, độ cao so với mặt nước biển của nơi đo thì Ug có thể lấy bằng: Ug = 1.10-5 g
Công thức tính gia tốc trọng trường theo vĩ độ và độ cao so với mặt nước biển:
| g = 9,780 318 4 × {1,0 + [0,005 302 4 × sin2(θ)] – [0,000 005 9 × sin2(2θ)]} – 0,000 003 086 × h0 |  |
```

#### F027 · `225b78a0` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/225b78a08752f72423af543c0fd3c1b8`
- Mục: Đánh giá độ không đảm bảo đo (dòng 857 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `p_c*(alpha_pc+alpha_cc)*(delta)/(2)`
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, điền tay rồi kiểm đơn vị.
- Câu đo dùng: không

```text
Độ không đảm bảo đo của hệ số dãn nở nhiệt của píttông/xylanh có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C, tính theo công thức:
| $ u_{6}=p_{c}×\left( α_{p,c}+α_{c,c} \right)×\frac{\Delta}{2} $ |  |
| --- | --- |
- Độ không đảm bảo đo của gia tốc trọng trường: u7
Được lấy từ giấy chứng nhận hiệu chuẩn. Trường hợp gia tốc trọng trường tính theo vĩ độ, độ cao so với mặt nước biển của nơi đo thì Ug có thể lấy bằng: Ug = 1.10-5 g
Công thức tính gia tốc trọng trường theo vĩ độ và độ cao so với mặt nước biển:
| g = 9,780 318 4 × {1,0 + [0,005 302 4 × sin2(θ)] – [0,000 005 9 × sin2(2θ)]} – 0,000 003 086 × h0 |  |
| --- | --- |
trong đó:
g là gia tốc trọng trường nơi đo, m/s2;
θ là vĩ độ nơi đo, o;
```

#### F028 · `c90ce603` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/c90ce6034d26ed5e38e8de81a9955c31`
- Mục: Đánh giá độ không đảm bảo đo (dòng 881 của Markdown)
- Biểu thức trích: `((p_c)/(g))*((u_g)/(3))`, kết quả [thiếu]
- Biến: g [thiếu], p_c [thiếu], u_g [thiếu]
- Nhận xét: Khớp (hệ số 3 theo U(g) k = 3); điền đơn vị g = m/s2, p_c = Pa, U_g = m/s2.
- Câu đo dùng: không

```text
h0 là độ cao nơi đo so với mặt nước biển, m.
| $ u_{7}=\frac{p_{c}}{g}×\frac{U_{g}}{3} $ |  |
| --- | --- |
- Độ không đảm bảo đo của khối lượng riêng không khí: u8
Giá trị của khối lượng riêng không khí ở điều kiện tiêu chuẩn là 1,2 kg/m3, nhưng do áp suất khí quyển, nhiệt độ môi trường, độ ẩm tương đối thay đổi nên khối lượng riêng không khí có thể thay đổi tối đa 5 % và độ không đảm bảo đo của khối lượng riêng không khí có thể lấy bằng Ua = 5,0.10-2 a , tính theo công thức:
| $ u_{8}=\frac{p}{\left( ρ_{M_{c}}-ρ_{a} \right)}×\frac{U_{ρ_{a}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng: u9
Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng tối đa bằng Uh = 2 mm, tính theo công thức:
| $ u_{9}=ρ_{f}×g×\frac{U_{\Delta h}}{k} $ |  |
| --- | --- |
```

#### F029 · `c688ac06` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/c688ac06b61b9548574ad5c9f67d411b`
- Mục: Đánh giá độ không đảm bảo đo (dòng 890 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, điền tay rồi kiểm đơn vị.
- Câu đo dùng: không

```text
Giá trị của khối lượng riêng không khí ở điều kiện tiêu chuẩn là 1,2 kg/m3, nhưng do áp suất khí quyển, nhiệt độ môi trường, độ ẩm tương đối thay đổi nên khối lượng riêng không khí có thể thay đổi tối đa 5 % và độ không đảm bảo đo của khối lượng riêng không khí có thể lấy bằng Ua = 5,0.10-2 a , tính theo công thức:
| $ u_{8}=\frac{p}{\left( ρ_{M_{c}}-ρ_{a} \right)}×\frac{U_{ρ_{a}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng: u9
Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng tối đa bằng Uh = 2 mm, tính theo công thức:
| $ u_{9}=ρ_{f}×g×\frac{U_{\Delta h}}{k} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
- Độ không đảm bảo đo của lực tác dụng theo phương thẳng đứng: u10
Lực tác dụng theo phương thẳng đứng: F’ = F cos. Trong trường hợp khi < 0,5’ độ không đảm bảo đo theo được ước lượng bằng: U = 5,82.10-4 rad và lấy theo phân bố hình chữ nhật, tính theo công thức:
| $ u_{10}=p×sinθ_{c}×\frac{U_{θ_{c}}}{\sqrt{3}} $ |  |
```

#### F030 · `97dd0396` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/97dd0396d5403d848df2ad8e29acd420`
- Mục: Đánh giá độ không đảm bảo đo (dòng 899 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `rho_f*g*(u_deltah)/(k)`
- Nhận xét: u9 = ρf·g·U(Δh)/k.
- Câu đo dùng: không

```text
Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng tối đa bằng Uh = 2 mm, tính theo công thức:
| $ u_{9}=ρ_{f}×g×\frac{U_{\Delta h}}{k} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
- Độ không đảm bảo đo của lực tác dụng theo phương thẳng đứng: u10
Lực tác dụng theo phương thẳng đứng: F’ = F cos. Trong trường hợp khi < 0,5’ độ không đảm bảo đo theo được ước lượng bằng: U = 5,82.10-4 rad và lấy theo phân bố hình chữ nhật, tính theo công thức:
| $ u_{10}=p×sinθ_{c}×\frac{U_{θ_{c}}}{\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{c}=\sqrt{u_{1}^{2}+u_{2}^{2}+…+u_{10}^{2}} $ |  |
| --- | --- |
```

#### F031 · `87e135aa` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/87e135aac0e2aa0b9937eddfb02cf1de`
- Mục: Đánh giá độ không đảm bảo đo (dòng 910 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, điền tay rồi kiểm đơn vị.
- Câu đo dùng: không

```text
Lực tác dụng theo phương thẳng đứng: F’ = F cos. Trong trường hợp khi < 0,5’ độ không đảm bảo đo theo được ước lượng bằng: U = 5,82.10-4 rad và lấy theo phân bố hình chữ nhật, tính theo công thức:
| $ u_{10}=p×sinθ_{c}×\frac{U_{θ_{c}}}{\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{c}=\sqrt{u_{1}^{2}+u_{2}^{2}+…+u_{10}^{2}} $ |  |
| --- | --- |
D.2.3 Độ không đảm bảo đo của áp kế kiểm: ubk
D.2.3.1 Độ không đảm bảo đo do độ phân giải: ur
- Đối với các áp kế kiểm kiểu chỉ thị tương tự: Độ phân giải (r) của áp kế kiểm kiểu chỉ thị tương tự là khoảng cách nh nhất giữa hai vạch chia liền kề có thể chia một cách ước lượng để xác định kim chỉ của chỉ thị chỉ vào giá trị nào. Đối với áp kế chỉ thị tương tự độ phân giải có thể được lấy bằng 1/2 hoặc 1/5 giá trị áp suất giữa hai vạch chia liền kề. Trường hợp khoảng cách giữa hai vạch chia 
```

#### F032 · `341a5210` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/341a5210efed01bde2e06a8808391636`
- Mục: Đánh giá độ không đảm bảo đo (dòng 917 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Căn tổng bình phương u1..u10 (nhập dãy thành phần).
- Câu đo dùng: không

```text
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{c}=\sqrt{u_{1}^{2}+u_{2}^{2}+…+u_{10}^{2}} $ |  |
| --- | --- |
D.2.3 Độ không đảm bảo đo của áp kế kiểm: ubk
D.2.3.1 Độ không đảm bảo đo do độ phân giải: ur
- Đối với các áp kế kiểm kiểu chỉ thị tương tự: Độ phân giải (r) của áp kế kiểm kiểu chỉ thị tương tự là khoảng cách nh nhất giữa hai vạch chia liền kề có thể chia một cách ước lượng để xác định kim chỉ của chỉ thị chỉ vào giá trị nào. Đối với áp kế chỉ thị tương tự độ phân giải có thể được lấy bằng 1/2 hoặc 1/5 giá trị áp suất giữa hai vạch chia liền kề. Trường hợp khoảng cách giữa hai vạch chia 
```

#### F033 · `0d6bba08` · khớp

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/0d6bba08af00742febde6b54e62e611c`
- Mục: Đánh giá độ không đảm bảo đo (dòng 934 của Markdown)
- Biểu thức trích: `r/sqrt(6)`, kết quả [Pa]
- Biến: r [Pa] Độ phân giải r
- Nhận xét: Độ phân giải: r/√6 (tương tự), r/√3 (số).
- Câu đo dùng: không

```text
- Đối với cơ cấu chỉ thị có dạng phân bố là hình tam giác công thức tính độ không đảm bảo đo ur như sau:
| $ u_{r}=\frac{r}{\sqrt{6}} $ |  |
| --- | --- |
- Đối với cơ cấu chỉ thị có dạng phân bố là hình chữ nhật công thức tính độ không đảm bảo đo ur như sau:
| $ u_{r}=\frac{r}{\sqrt{3}} $ |  |
| --- | --- |
D.2.3.2 Độ không đảm bảo đo do độ lệch “0”: uf0
Độ lệch “0” cần được xác định với mỗi chu kỳ đo bao gồm cả chu trình đo khi tăng và giảm áp suất. Các giá trị độ lệch “0” được tính như sau:
| $ f_{0}=max\left\{ \left\| x_{2,0}-x_{1,0} \right\|,\left\| x_{4,0}-x_{3,0} \right\|,\left\| x_{6,0}-x_{5,0} \right\| \right\} $ |  |
| --- | --- |
Các chỉ số của giá trị đo đọc tại điểm “0” của một loạt đo M1 đến M6
```

#### F034 · `07f534a5` · khớp

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/07f534a55ef45e28c8701199fca3ba14`
- Mục: Đánh giá độ không đảm bảo đo (dòng 941 của Markdown)
- Biểu thức trích: `r/sqrt(3)`, kết quả [Pa]
- Biến: r [Pa] Độ phân giải r
- Nhận xét: Độ phân giải: r/√6 (tương tự), r/√3 (số).
- Câu đo dùng: không

```text
- Đối với cơ cấu chỉ thị có dạng phân bố là hình chữ nhật công thức tính độ không đảm bảo đo ur như sau:
| $ u_{r}=\frac{r}{\sqrt{3}} $ |  |
| --- | --- |
D.2.3.2 Độ không đảm bảo đo do độ lệch “0”: uf0
Độ lệch “0” cần được xác định với mỗi chu kỳ đo bao gồm cả chu trình đo khi tăng và giảm áp suất. Các giá trị độ lệch “0” được tính như sau:
| $ f_{0}=max\left\{ \left\| x_{2,0}-x_{1,0} \right\|,\left\| x_{4,0}-x_{3,0} \right\|,\left\| x_{6,0}-x_{5,0} \right\| \right\} $ |  |
| --- | --- |
Các chỉ số của giá trị đo đọc tại điểm “0” của một loạt đo M1 đến M6
Phụ lục D (kết thúc)
Công thức tính độ không đảm bảo đo uf0 như sau:
| $ u_{f0}=\frac{f_{0}}{2\sqrt{3}} $ |  |
```

#### F035 · `c2bc40fa` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/c2bc40fa4fbaceb34043111bd75fc8c9`
- Mục: Đánh giá độ không đảm bảo đo (dòng 950 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Sai lệch điểm không: lớn nhất của ba cặp |x2−x1|, |x4−x3|, |x6−x5|.
- Câu đo dùng: không

```text
| $ f_{0}=max\left\{ \left\| x_{2,0}-x_{1,0} \right\|,\left\| x_{4,0}-x_{3,0} \right\|,\left\| x_{6,0}-x_{5,0} \right\| \right\} $ |  |
| --- | --- |
Các chỉ số của giá trị đo đọc tại điểm “0” của một loạt đo M1 đến M6
```

#### F036 · `dd73e391` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/dd73e391864cc873cb238411a3c28e27`
- Mục: Đánh giá độ không đảm bảo đo (dòng 961 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(f_0)/(2*sqrt(3))`
- Nhận xét: f0/(2√3).
- Câu đo dùng: không

```text
Công thức tính độ không đảm bảo đo uf0 như sau:
| $ u_{f0}=\frac{f_{0}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.3 Độ không đảm bảo đo do độ lặp lại: ub’
Độ không đảm bảo đo do độ lặp lại được xác định như sau:
| $ b^{'}_{up,j}=\left\| \left( x_{3,j}-x_{3,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b^{'}_{mean,j}=max\left\{ b^{'}_{up,j}-b^{'}_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
```

#### F037 · `b0fbad73` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/b0fbad73ad2a93795eef5a9241332b20`
- Mục: Đánh giá độ không đảm bảo đo (dòng 970 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Độ lặp lại / tái lặp theo từng loạt đo.
- Câu đo dùng: không

```text
| $ b^{'}_{up,j}=\left\| \left( x_{3,j}-x_{3,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b^{'}_{mean,j}=max\left\{ b^{'}_{up,j}-b^{'}_{down,j} \right\} $ |  |
```

#### F038 · `282fca8b` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/282fca8b697df34a2c2f3a3dac373b52`
- Mục: Đánh giá độ không đảm bảo đo (dòng 972 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Độ lặp lại / tái lặp theo từng loạt đo.
- Câu đo dùng: không

```text
| $ b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b^{'}_{mean,j}=max\left\{ b^{'}_{up,j}-b^{'}_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
```

#### F039 · `521ab3b7` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/521ab3b7a870f2b2045a3092a33aa752`
- Mục: Đánh giá độ không đảm bảo đo (dòng 973 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Ghi max{b_up − b_down}; đại lượng là giá trị lớn nhất của hai chiều, khả năng thiếu dấu phẩy.
- Câu đo dùng: không

```text
| $ b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b^{'}_{mean,j}=max\left\{ b^{'}_{up,j}-b^{'}_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
Công thức tính độ không đảm bảo đo ub’ như sau:
| $ u_{b^{'}}=\frac{b^{'}_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.4 Độ không đảm bảo đo do độ tái lặp lại: ub
Độ không đảm bảo đo do độ tái lặp lại được xác định như sau:
| $ b_{up,j}=\left\| \left( x_{5,j}-x_{5,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
```

#### F040 · `e89182a2` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/e89182a2f5aa1b2eef4b3fd125cce381`
- Mục: Đánh giá độ không đảm bảo đo (dòng 981 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Chia 2√3; chưa có biểu thức, "Phân tích lại" rồi điền đơn vị Pa.
- Câu đo dùng: không

```text
Công thức tính độ không đảm bảo đo ub’ như sau:
| $ u_{b^{'}}=\frac{b^{'}_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.4 Độ không đảm bảo đo do độ tái lặp lại: ub
Độ không đảm bảo đo do độ tái lặp lại được xác định như sau:
| $ b_{up,j}=\left\| \left( x_{5,j}-x_{5,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b_{mean,j}=max\left\{ b_{up,j}-b_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
```

#### F041 · `99d96588` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/99d9658852a6958ef4dfadd624b59d07`
- Mục: Đánh giá độ không đảm bảo đo (dòng 990 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Độ lặp lại / tái lặp theo từng loạt đo.
- Câu đo dùng: không

```text
| $ b_{up,j}=\left\| \left( x_{5,j}-x_{5,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b_{mean,j}=max\left\{ b_{up,j}-b_{down,j} \right\} $ |  |
```

#### F042 · `18bd53ee` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/18bd53ee5741e7f353777e0f11bbda4c`
- Mục: Đánh giá độ không đảm bảo đo (dòng 992 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Độ lặp lại / tái lặp theo từng loạt đo.
- Câu đo dùng: không

```text
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b_{mean,j}=max\left\{ b_{up,j}-b_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
```

#### F043 · `13990108` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/139901088dc318bdd1e38916ca817869`
- Mục: Đánh giá độ không đảm bảo đo (dòng 993 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Ghi max{b_up − b_down}; đại lượng là giá trị lớn nhất của hai chiều, khả năng thiếu dấu phẩy.
- Câu đo dùng: không

```text
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b_{mean,j}=max\left\{ b_{up,j}-b_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
Công thức tính độ không đảm bảo đo ub như sau:
| $ u_{b}=\frac{b_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.5 Độ không đảm bảo đo do độ hồi sai: uh
Độ không đảm bảo đo do độ hồi sai được xác định như sau:
| $ h_{mean,j}=\frac{1}{n}\left\{ \left\| \left( x_{2,j}-x_{1,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\|+\left\| \left( x_{4,j}-x_{3,0} \right)-\left( x_{3,j}-x_{3,0} \right) \right\|+\left\| \left( x_{6,j}-x_{5,0} \right)-\left( x_{5,j}-x_{5,0} \right) \right\| \right\} $ |  |
| --- | --- |
Với j là số của điểm đo và n là số chu kỳ đo trong chu trình.
```

#### F044 · `0a65e90d` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/0a65e90d6137c6dd145977a44a87bc5f`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1001 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(b_meanj)/(2*sqrt(3))`
- Nhận xét: Chia 2√3; chưa có biểu thức, "Phân tích lại" rồi điền đơn vị Pa.
- Câu đo dùng: không

```text
Công thức tính độ không đảm bảo đo ub như sau:
| $ u_{b}=\frac{b_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.5 Độ không đảm bảo đo do độ hồi sai: uh
Độ không đảm bảo đo do độ hồi sai được xác định như sau:
| $ h_{mean,j}=\frac{1}{n}\left\{ \left\| \left( x_{2,j}-x_{1,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\|+\left\| \left( x_{4,j}-x_{3,0} \right)-\left( x_{3,j}-x_{3,0} \right) \right\|+\left\| \left( x_{6,j}-x_{5,0} \right)-\left( x_{5,j}-x_{5,0} \right) \right\| \right\} $ |  |
| --- | --- |
Với j là số của điểm đo và n là số chu kỳ đo trong chu trình.
```

#### F045 · `997a5899` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/997a5899028e087e0625315f6e336521`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1010 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Độ trễ trung bình; bản trích dài, đối chiếu nguyên văn trong Word trước khi gõ biểu thức.
- Câu đo dùng: không

```text
| $ h_{mean,j}=\frac{1}{n}\left\{ \left\| \left( x_{2,j}-x_{1,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\|+\left\| \left( x_{4,j}-x_{3,0} \right)-\left( x_{3,j}-x_{3,0} \right) \right\|+\left\| \left( x_{6,j}-x_{5,0} \right)-\left( x_{5,j}-x_{5,0} \right) \right\| \right\} $ |  |
| --- | --- |
Với j là số của điểm đo và n là số chu kỳ đo trong chu trình.
```

#### F046 · `e54e4718` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/e54e47186bee575fd5ddf4f0cf245fc3`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1019 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(h_meanj)/(2*sqrt(3))`
- Nhận xét: Chia 2√3; chưa có biểu thức, "Phân tích lại" rồi điền đơn vị Pa.
- Câu đo dùng: không

```text
Công thức tính độ không đảm bảo đo uh như sau:
| $ u_{h}=\frac{h_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của AKKĐ: ubk
| $ u_{bk}=\sqrt{u_{r}^{2}+u_{f_{0}}^{2}+u_{b^{'}}^{2}+u_{b}^{2}+u_{h}^{2}} $ |  |
| --- | --- |
D.2.4 Độ không đảm bảo đo liên hợp: uc
| $ u_{c}=\sqrt{u_{a}^{2}+u_{c}^{2}+u_{bk}^{2}} $ |  |
| --- | --- |
D.2.5 Độ không đảm bảo đo mở rộng: Uc
| $ U_{c}=k×u_{c} $ |  |
```

#### F047 · `59d8889d` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/59d8889db5e50308deaa07cac25f7fb8`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1026 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Căn tổng bình phương ur, uf0, ub', ub, uh; điền tay.
- Câu đo dùng: không

```text
- Độ không đảm bảo đo chuẩn liên hợp của AKKĐ: ubk
| $ u_{bk}=\sqrt{u_{r}^{2}+u_{f_{0}}^{2}+u_{b^{'}}^{2}+u_{b}^{2}+u_{h}^{2}} $ |  |
| --- | --- |
D.2.4 Độ không đảm bảo đo liên hợp: uc
| $ u_{c}=\sqrt{u_{a}^{2}+u_{c}^{2}+u_{bk}^{2}} $ |  |
| --- | --- |
D.2.5 Độ không đảm bảo đo mở rộng: Uc
| $ U_{c}=k×u_{c} $ |  |
| --- | --- |
```

#### F048 · `3474711b` · NGHI SAI

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/3474711b6ef12b8c3fbcc4d20f6bc655`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1033 của Markdown)
- Biểu thức trích: `sqrt(u_a**(2)+u_c**(2)+u_bk**(2))`, kết quả [thiếu]
- Biến: u_a [thiếu], u_bk [thiếu], u_c [thiếu]
- Nhận xét: uc xuất hiện ở cả hai vế: trong căn phải là uch (độ không đảm bảo của chuẩn).
- Câu đo dùng: không

```text
D.2.4 Độ không đảm bảo đo liên hợp: uc
| $ u_{c}=\sqrt{u_{a}^{2}+u_{c}^{2}+u_{bk}^{2}} $ |  |
| --- | --- |
D.2.5 Độ không đảm bảo đo mở rộng: Uc
| $ U_{c}=k×u_{c} $ |  |
| --- | --- |
```

#### F049 · `c34bb9dd` · thiếu đơn vị

- Mở: `#cong-thuc/QTKD_1.160_2021_ND_FINAL/c34bb9dd4c18636a506d3d22c488a1a5`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1040 của Markdown)
- Biểu thức trích: `k*u_c`, kết quả [thiếu]
- Biến: k [thiếu], u_c [thiếu]
- Nhận xét: U = k·uc; đơn vị Pa.
- Câu đo dùng: không

```text
D.2.5 Độ không đảm bảo đo mở rộng: Uc
| $ U_{c}=k×u_{c} $ |  |
| --- | --- |
```

### QTKĐ 1.190 — DPI 610

#### F001 · `a8ac0135` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/a8ac0135ac78ed8027796bf714b13a4b`
- Mục: 4.2.1 Yêu cầu lắp đặt (dòng 168 của Markdown)
- Biểu thức trích: `rho*g*h`, kết quả [Pa]
- Biến: rho [kg/m3] Khối lượng riêng môi trường, g [m/s2] Gia tốc trọng trường, h [m] Chênh cao có dấu theo quy ước
- Nhận xét: Bù cột chất lỏng ρ·g·h, đơn vị đủ.
- Câu đo dùng: không

```text
Chú ý: Nếu có chênh lệch chiều cao cột chất lỏng thì phải tính bù áp suất theo công thức (1):
$ \Delta P_{0}=ρ×g×h (1) $
trong đó:
ΔP0 là áp suất do chênh lệch chiều cao cột chất lỏng gây ra, Pa;
ρ là khối lượng riêng của môi trường truyền áp suất, kg/m3;
g là giá trị gia tốc tại nơi kiểm định, m/s2;
h là chênh lệch chiều cao giữa hai điểm mốc cơ sở của DPI 610 và chuẩn, m.
```

#### F002 · `399e60c4` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/399e60c492dc9816a0e3be47ff584ca7`
- Mục: 5.3.2 Xác định sai số (dòng 327 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Phương trình áp kế pít tông.
- Câu đo dùng: không

```text
- Trường hợp sử dụng chuẩn là áp kế chuẩn, chân không kế chuẩn kiểu pít tông để kiểm định các DPI 610 thì phải áp dụng phương trình cơ bản của áp kế pít tông tính giá trị áp suất tạo bởi chuẩn.
$ P_{c}=\frac{\sum{M_{c}×g×\left( 1-\frac{ρ_{a}}{ρ_{M,c}} \right)+γ×C_{c}}}{A_{0,c}\left( 1+λ_{c} \right)\left[ 1+\left( α_{p,c}+α_{x,c} \right)×\left( t_{c}-t_{r} \right) \right]}+\left( ρ_{f}-ρ_{a} \right)×g×h+P_{vac} (2) $
trong đó:
Pc là giá trị áp suất tạo bởi chuẩn, Pa;
Mc là khối lượng của các quả cân, đĩa cân gốc, pít tông chuẩn, kg;
M,c là khối lượng riêng của các quả cân, đĩa cân, pít tông của chuẩn, kg/m3;
Ao,c là diện tích hiệu dụng của pít tông của áp kế pít tông chuẩn, m2;
c là hệ số dãn nở do áp suất của pít tông/xylanh chuẩn, 1/Pa;
p,c là hệ số dãn nở nhiệt của pít tông chuẩn, 1/°C;
x,c là hệ số dãn nở nhiệt của xy lanh chuẩn, 1/°C;
tc là nhiệt độ của pít tông/xylanh chuẩn, °C;
```

#### F003 · `352670ae` · NGHI SAI

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/352670ae22294378c3186dca9a0cdb73`
- Mục: 5.3.2 Xác định sai số (dòng 363 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(3.484*4*p_at-h*(0.002*52*t-0.020*582))/(1*000*(t+273.15))`
- Nhận xét: Cả số hạng ẩm cũng bị chia 1000 (tử 3,484 4·Pat tính theo Pa): hiệu chính ẩm gần như mất, ρa lệch khoảng 0,5 %. Gợi ý tự động còn đọc "3,484 4" thành 3,484 × 4: nếu duyệt phải gõ tay 3.4844.
- Câu đo dùng: không

```text
a là khối lượng riêng của không khí được tính theo công thức (3):
$ ρ_{a}=\frac{3,484 4×P_{at}-H×\left( 0,002 52×t-0,020 582 \right)}{1 000×\left( t+273,15 \right)} (3) $
trong đó:
Pat là áp suất khí quyển, Pa;
H là độ ẩm tương đối của môi trường không khí, %;
t là nhiệt độ môi trường không khí, °C.
```

#### F004 · `a74bb56a` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/a74bb56a69f328096a5a4712314975a0`
- Mục: 5.3.2 Xác định sai số (dòng 375 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `mean(p_k)-p_c`
- Nhận xét: ΔP theo trung bình các loạt đo trừ Pc; "Phân tích lại" cho biểu thức mean(p_k)-p_c (ký hiệu ρ trong tài liệu dễ nhầm với khối lượng riêng).
- Câu đo dùng: không

```text
- Độ lệch được xác định theo công thức (4):
$ ρ=\frac{\sum_{i=1}^{n}{P_{k,i}}}{n}-P_{C} (4) $
trong đó:
ρ là độ lệch, Pa;
n là tổng số loạt đo;
Pk,i là giá trị áp suất đọc được trên DPI 610 tại loạt đo thứ i, Pa;
Pc là giá trị áp suất đọc được trên AKC, Pa;
Sai số được xác định bằng công thức (5):
$ \Delta P=\left| ρ \right|+U (5) $
trong đó:
∆P là sai số, Pa;
```

#### F005 · `f400fe76` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/f400fe76b8680c66be115e70b7c6eed4`
- Mục: 5.3.2 Xác định sai số (dòng 389 của Markdown)
- Biểu thức trích: `abs(bias)+u`, kết quả [Pa]
- Biến: bias [Pa] Độ lệch rho, u [Pa] Độ không đảm bảo đo mở rộng U
- Nhận xét: ΔP = |độ lệch| + U; ký hiệu ρ là độ lệch, không phải khối lượng riêng.
- Câu đo dùng (190-dP): D34. Ca thử (đáp án theo đơn vị cơ sở của công thức): D34: rho = -120 Pa, u = 80 Pa → 200

```text
Sai số được xác định bằng công thức (5):
$ \Delta P=\left| ρ \right|+U (5) $
trong đó:
∆P là sai số, Pa;
U là độ không đảm bảo đo mở rộng (k = 2, P = 95 %), Pa.
```

#### F006 · `43406b32` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/43406b322b60c8b8f20fbdf4c2b8f571`
- Mục: Đánh giá độ không đảm bảo đo (dòng 732 của Markdown)
- Biểu thức trích: `a+b*x`, kết quả [Pa]
- Biến: a [Pa] Hệ số chặn a, b [1] Hệ số góc b, x [Pa] Áp suất chuẩn X
- Nhận xét: Đường hồi quy Y = a + bX.
- Câu đo dùng: không

```text
Vì X và Y có mối quan hệ tuyến tính nên công thức thể hiện mối tương quan là:
| $ Y=a+b×X $ |  |
| --- | --- |
Giá trị của hệ số a, b được tìm bằng phương pháp bình phương cực tiểu:
| $ \overline{x}=\frac{\sum{x_{i}}}{n} $ |  |
| --- | --- |
| $ \overline{y}=\frac{\sum{y_{i}}}{n} $ |  |
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
```

#### F007 · `b45af260` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/b45af260493987bc05101a8239046fb1`
- Mục: Đánh giá độ không đảm bảo đo (dòng 739 của Markdown)
- Biểu thức trích: `mean(readings)`, kết quả [Pa]
- Biến: readings [Pa] Các giá trị X_i
- Nhận xét: Trung bình; giữ biểu thức đang có (gợi ý mới để trống, đừng ghi đè).
- Câu đo dùng: không

```text
Giá trị của hệ số a, b được tìm bằng phương pháp bình phương cực tiểu:
| $ \overline{x}=\frac{\sum{x_{i}}}{n} $ |  |
| --- | --- |
| $ \overline{y}=\frac{\sum{y_{i}}}{n} $ |  |
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
Dùng phương pháp bình phương cực tiểu để lập biểu thức tính toán độ không đảm bảo đo kiểu A
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
```

#### F008 · `812cde64` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/812cde64c6cf44b1471262c0b858d0ca`
- Mục: Đánh giá độ không đảm bảo đo (dòng 741 của Markdown)
- Biểu thức trích: `mean(readings)`, kết quả [Pa]
- Biến: readings [Pa] Các giá trị Y_i
- Nhận xét: Trung bình; giữ biểu thức đang có (gợi ý mới để trống, đừng ghi đè).
- Câu đo dùng: không

```text
| --- | --- |
| $ \overline{y}=\frac{\sum{y_{i}}}{n} $ |  |
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
Dùng phương pháp bình phương cực tiểu để lập biểu thức tính toán độ không đảm bảo đo kiểu A
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
| --- | --- |
trong đó:
```

#### F009 · `8c5630e9` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/8c5630e93f9c1ce6cd9d5b51a6d90a18`
- Mục: Đánh giá độ không đảm bảo đo (dòng 742 của Markdown)
- Biểu thức trích: `slope(xs,ys)`, kết quả [1]
- Biến: xs [Pa] Các áp suất chuẩn X_i, ys [Pa] Các chỉ thị Y_i tương ứng
- Nhận xét: Hệ số hồi quy b, a: dạng chuẩn.
- Câu đo dùng: không

```text
| $ \overline{y}=\frac{\sum{y_{i}}}{n} $ |  |
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
Dùng phương pháp bình phương cực tiểu để lập biểu thức tính toán độ không đảm bảo đo kiểu A
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
| --- | --- |
trong đó:
Sa là độ lệch chuẩn của a:
```

#### F010 · `4445e3b9` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/4445e3b9710d3747b9c273d9c192bbb4`
- Mục: Đánh giá độ không đảm bảo đo (dòng 743 của Markdown)
- Biểu thức trích: `y_mean-b*x_mean`, kết quả [Pa]
- Biến: y_mean [Pa] Trung bình Y, b [1] Hệ số góc b, x_mean [Pa] Trung bình X
- Nhận xét: Hệ số hồi quy b, a: dạng chuẩn.
- Câu đo dùng: không

```text
| $ b=\frac{\sum{\left( x_{i}-\overline{x} \right)\left( y_{i}-\overline{y} \right)}}{\sum{\left( x_{i}-\overline{x} \right)^{2}}} $ |  |
| $ a=\overline{y}-b×\overline{x} $ |  |
D.2 Ước lượng độ không đảm bảo đo
D.2.1 Độ không đảm bảo đo kiểu A: ua
Dùng phương pháp bình phương cực tiểu để lập biểu thức tính toán độ không đảm bảo đo kiểu A
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
| --- | --- |
trong đó:
Sa là độ lệch chuẩn của a:
| $ S_{a}=S_{y}×\sqrt{\frac{\sum{x_{i}^{2}}}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}} } $ |  |
```

#### F011 · `947e8285` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/947e82854a406f1f81b5692664cac3e1`
- Mục: Đánh giá độ không đảm bảo đo (dòng 755 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ. Công thức khớp chuẩn.
- Câu đo dùng: không

```text
Độ không đảm bảo đo kiểu A tại điểm đo thứ i được tính theo công thức:
| $ u_{ai}=\sqrt{S_{a}^{2}+x_{i}^{2}S_{b}^{2}+2x_{i}S_{a}S_{b}r\left( a,b \right)} $ |  |
| --- | --- |
trong đó:
Sa là độ lệch chuẩn của a:
| $ S_{a}=S_{y}×\sqrt{\frac{\sum{x_{i}^{2}}}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}} } $ |  |
| --- | --- |
Sb là độ lệch chuẩn của b:
| $ S_{b}=S_{y}×\sqrt{\frac{n}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}}} $ |  |
| --- | --- |
Sy là độ lệch chuẩn của Y:
```

#### F012 · `de27009d` · NGHI SAI

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/de27009d84490ed218a3bf3dcb0eccb2`
- Mục: Đánh giá độ không đảm bảo đo (dòng 764 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Mẫu số ghi nΣ{x² − (Σx)²}; chuẩn là nΣx² − (Σx)².
- Câu đo dùng: không

```text
Sa là độ lệch chuẩn của a:
| $ S_{a}=S_{y}×\sqrt{\frac{\sum{x_{i}^{2}}}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}} } $ |  |
| --- | --- |
Sb là độ lệch chuẩn của b:
| $ S_{b}=S_{y}×\sqrt{\frac{n}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}}} $ |  |
| --- | --- |
Sy là độ lệch chuẩn của Y:
| $ S_{y}=\sqrt{\frac{\sum{\left( y_{i}-a-bx_{i} \right)}}{n-2}} $ |  |
| --- | --- |
r(a,b) là hệ số tương quan:
| $ r\left( a,b \right)=-\frac{\sum{x_{i}}}{\sqrt{n\sum{x_{i}^{2}}}} $ |  |
```

#### F013 · `1abdb537` · NGHI SAI

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/1abdb5377dde8d5fa1a04d43f12decad`
- Mục: Đánh giá độ không đảm bảo đo (dòng 771 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Mẫu số ghi nΣ{x² − (Σx)²}; chuẩn là nΣx² − (Σx)².
- Câu đo dùng: không

```text
Sb là độ lệch chuẩn của b:
| $ S_{b}=S_{y}×\sqrt{\frac{n}{n\sum{x_{i}^{2}-\left( \sum{x_{i}} \right)^{2}}}} $ |  |
| --- | --- |
Sy là độ lệch chuẩn của Y:
| $ S_{y}=\sqrt{\frac{\sum{\left( y_{i}-a-bx_{i} \right)}}{n-2}} $ |  |
| --- | --- |
r(a,b) là hệ số tương quan:
| $ r\left( a,b \right)=-\frac{\sum{x_{i}}}{\sqrt{n\sum{x_{i}^{2}}}} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
D.2.2 Độ không đảm bảo đo của chuẩn: uch
```

#### F014 · `5be00ed3` · NGHI SAI

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/5be00ed31f05e211c793ffee019e3651`
- Mục: Đánh giá độ không đảm bảo đo (dòng 778 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Thiếu bình phương: phải là Σ(y − a − bx)² / (n − 2).
- Câu đo dùng: không

```text
Sy là độ lệch chuẩn của Y:
| $ S_{y}=\sqrt{\frac{\sum{\left( y_{i}-a-bx_{i} \right)}}{n-2}} $ |  |
| --- | --- |
r(a,b) là hệ số tương quan:
| $ r\left( a,b \right)=-\frac{\sum{x_{i}}}{\sqrt{n\sum{x_{i}^{2}}}} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
D.2.2 Độ không đảm bảo đo của chuẩn: uch
D.2.2.1 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế chuẩn kiểu chất lỏng, áp kế chuẩn, chân không kế chuẩn kiểu chỉ thị tương tự và chỉ thị số, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
- Độ không đảm bảo đo của áp suất chuẩn: uch1
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1, tính theo công thức:
```

#### F015 · `daca2c34` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/daca2c3496591e570b821b262bffd4de`
- Mục: Đánh giá độ không đảm bảo đo (dòng 785 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Khớp chuẩn. Bộ tính chưa diễn đạt được tổng theo từng điểm đo / từng thành phần; không gõ tay được thì để chờ.
- Câu đo dùng: không

```text
r(a,b) là hệ số tương quan:
| $ r\left( a,b \right)=-\frac{\sum{x_{i}}}{\sqrt{n\sum{x_{i}^{2}}}} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
D.2.2 Độ không đảm bảo đo của chuẩn: uch
D.2.2.1 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế chuẩn kiểu chất lỏng, áp kế chuẩn, chân không kế chuẩn kiểu chỉ thị tương tự và chỉ thị số, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
- Độ không đảm bảo đo của áp suất chuẩn: uch1
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1, tính theo công thức:
| $ u_{ch1}=\frac{U_{ch1}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của phương tiện đo áp suất khí quyển: uamb
```

#### F016 · `0c2c6ef8` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/0c2c6ef8fbdaf78b38e23ce8aac7c1ad`
- Mục: Đánh giá độ không đảm bảo đo (dòng 800 của Markdown)
- Biểu thức trích: `u/k`, kết quả [Pa]
- Biến: u [Pa] U_ch1 từ chứng nhận, k [1] Hệ số phủ k theo chứng nhận
- Nhận xét: Thành phần độ không đảm bảo của chuẩn; đơn vị Pa (k không thứ nguyên). "driffvalue" là lỗi chính tả của độ trôi.
- Câu đo dùng: không

```text
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uch1, tính theo công thức:
| $ u_{ch1}=\frac{U_{ch1}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của phương tiện đo áp suất khí quyển: uamb
Áp dụng khi sử dụng chuẩn đo áp suất tương đối và thiết bị đo áp suất khí quyển (Bảng 2) để kiểm định các áp kế đo áp suất tuyệt đối. Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uamb, tính theo công thức:
| $ u_{amb}=\frac{U_{amb}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo do độ ổn định của chuẩn: ustability
Thành phần này lấy từ thực nghiệm để có được độ tái lặp lại của chuẩn:
| $ u_{stability}=\frac{driffvalue}{\sqrt{3}} $ |  |
| --- | --- |
```

#### F017 · `01377557` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/013775572d7c4ced12326ccae7b1018a`
- Mục: Đánh giá độ không đảm bảo đo (dòng 809 của Markdown)
- Biểu thức trích: `u/k`, kết quả [Pa]
- Biến: u [Pa] U_amb từ chứng nhận, k [1] Hệ số phủ k theo chứng nhận
- Nhận xét: Thành phần độ không đảm bảo của chuẩn; đơn vị Pa (k không thứ nguyên). "driffvalue" là lỗi chính tả của độ trôi.
- Câu đo dùng: không

```text
Áp dụng khi sử dụng chuẩn đo áp suất tương đối và thiết bị đo áp suất khí quyển (Bảng 2) để kiểm định các áp kế đo áp suất tuyệt đối. Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng Uamb, tính theo công thức:
| $ u_{amb}=\frac{U_{amb}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo do độ ổn định của chuẩn: ustability
Thành phần này lấy từ thực nghiệm để có được độ tái lặp lại của chuẩn:
| $ u_{stability}=\frac{driffvalue}{\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{ch}=\sqrt{u_{ch1}^{2}+u_{amb}^{2}+u_{stability}^{2}} $ |  |
| --- | --- |
D.2.2.2 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế pít tông chuẩn, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
```

#### F018 · `1b20226f` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/1b20226faeaefe07d5b9ba64ad559652`
- Mục: Đánh giá độ không đảm bảo đo (dòng 818 của Markdown)
- Biểu thức trích: `drift/sqrt(3)`, kết quả [Pa]
- Biến: drift [Pa] Độ trôi driffvalue từ thực nghiệm
- Nhận xét: Thành phần độ không đảm bảo của chuẩn; đơn vị Pa (k không thứ nguyên). "driffvalue" là lỗi chính tả của độ trôi.
- Câu đo dùng: không

```text
Thành phần này lấy từ thực nghiệm để có được độ tái lặp lại của chuẩn:
| $ u_{stability}=\frac{driffvalue}{\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{ch}=\sqrt{u_{ch1}^{2}+u_{amb}^{2}+u_{stability}^{2}} $ |  |
| --- | --- |
D.2.2.2 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế pít tông chuẩn, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
- Độ không đảm bảo đo do độ ổn định của giá trị áp suất chuẩn: u1
Được lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo:
| $ u_{1}=a+b×p $ |  |
| --- | --- |
```

#### F019 · `200775b5` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/200775b59ebc66c25126caf4023f0676`
- Mục: Đánh giá độ không đảm bảo đo (dòng 825 của Markdown)
- Biểu thức trích: `sqrt(u_ch1**2+u_amb**2+u_stability**2)`, kết quả [Pa]
- Biến: u_ch1 [Pa] u_ch1, u_amb [Pa] u_amb, u_stability [Pa] u_stability
- Nhận xét: Thành phần độ không đảm bảo của chuẩn; đơn vị Pa (k không thứ nguyên). "driffvalue" là lỗi chính tả của độ trôi.
- Câu đo dùng: không

```text
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{ch}=\sqrt{u_{ch1}^{2}+u_{amb}^{2}+u_{stability}^{2}} $ |  |
| --- | --- |
D.2.2.2 Độ không đảm bảo đo của chuẩn đối với trường hợp chuẩn được sử dụng là áp kế pít tông chuẩn, các thành phần độ không đảm bảo đo của chuẩn bao gồm:
- Độ không đảm bảo đo do độ ổn định của giá trị áp suất chuẩn: u1
Được lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo:
| $ u_{1}=a+b×p $ |  |
| --- | --- |
- Độ không đảm bảo đo của diện tích hiệu dụng: u2
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{A_{0,c}} $ , tính theo công thức:
| $ u_{2}=\frac{p}{A_{0,c}}×\frac{U_{A_{0,c}}}{k} $ |  |
```

#### F020 · `183f3b7f` · thiếu đơn vị

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/183f3b7f59e369c5e0b574268cb0b713`
- Mục: Đánh giá độ không đảm bảo đo (dòng 836 của Markdown)
- Biểu thức trích: `a+b*p`, kết quả [thiếu]
- Biến: a [thiếu], b [thiếu], p [thiếu]
- Nhận xét: u1 = a + b·p: tài liệu không cho đơn vị a, b.
- Câu đo dùng: không

```text
Được lấy từ giấy chứng nhận hiệu chuẩn hoặc lấy từ tính toán thực nghiệm cho từng điểm đo:
| $ u_{1}=a+b×p $ |  |
| --- | --- |
- Độ không đảm bảo đo của diện tích hiệu dụng: u2
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{A_{0,c}} $ , tính theo công thức:
| $ u_{2}=\frac{p}{A_{0,c}}×\frac{U_{A_{0,c}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của hệ số dãn nở áp suất: u3
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{λ_{c}} $ , tính theo công thức:
| $ u_{3}=-p^{2}×\frac{U_{λ_{c}}}{k} $ |  |
| --- | --- |
```

#### F022 · `03a815cd` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/03a815cdb6b5998bccd50b7ceda382d2`
- Mục: Đánh giá độ không đảm bảo đo (dòng 845 của Markdown)
- Biểu thức trích: `p/area*ua/k`, kết quả [Pa]
- Biến: p [Pa] Áp suất p, area [m2] Diện tích hiệu dụng A_0,c, ua [m2] U_A0,c, k [1] Hệ số phủ k theo chứng nhận
- Nhận xét: u2, u3, u4 theo giấy chứng nhận; kiểm đơn vị (u3 mang dấu âm, chỉ có nghĩa khi bình phương).
- Câu đo dùng: không

```text
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{A_{0,c}} $ , tính theo công thức:
| $ u_{2}=\frac{p}{A_{0,c}}×\frac{U_{A_{0,c}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của hệ số dãn nở áp suất: u3
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{λ_{c}} $ , tính theo công thức:
| $ u_{3}=-p^{2}×\frac{U_{λ_{c}}}{k} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
- Độ không đảm bảo đo của khối lượng quả cân pít tông chuẩn: u4
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{M_{c}} $ , tính theo công thức:
| $ u_{4}=\frac{p}{M_{c}}×\frac{U_{M_{c}}}{k} $ |  |
```

#### F024 · `1fd853b2` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/1fd853b2ccf3af4d1c5945f8839ec97c`
- Mục: Đánh giá độ không đảm bảo đo (dòng 854 của Markdown)
- Biểu thức trích: `-p**2*ulambda/k`, kết quả [Pa]
- Biến: p [Pa] Áp suất p, ulambda [1/Pa] U_lambda,c, k [1] Hệ số phủ k theo chứng nhận
- Nhận xét: u2, u3, u4 theo giấy chứng nhận; kiểm đơn vị (u3 mang dấu âm, chỉ có nghĩa khi bình phương).
- Câu đo dùng: không

```text
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{λ_{c}} $ , tính theo công thức:
| $ u_{3}=-p^{2}×\frac{U_{λ_{c}}}{k} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
- Độ không đảm bảo đo của khối lượng quả cân pít tông chuẩn: u4
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{M_{c}} $ , tính theo công thức:
| $ u_{4}=\frac{p}{M_{c}}×\frac{U_{M_{c}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của nhiệt độ pít tông/xylanh chuẩn: u5
Nhiệt độ pít tông/xylanh được đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng 1 °C và độ không đảm bảo đo có thể được lấy bằng Ut = 2 °C, tính theo công thức:
| $ u_{5}=p×\left( α_{p,c}+α_{c,c} \right)×\frac{U_{t}}{\sqrt{2}} $ |  |
```

#### F026 · `662dbd61` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/662dbd610983a57bd3e3a4a99e508b98`
- Mục: Đánh giá độ không đảm bảo đo (dòng 865 của Markdown)
- Biểu thức trích: `p/mass*um/k`, kết quả [Pa]
- Biến: p [Pa] Áp suất p, mass [kg] Khối lượng M_c, um [kg] U_Mc, k [1] Hệ số phủ k theo chứng nhận
- Nhận xét: u2, u3, u4 theo giấy chứng nhận; kiểm đơn vị (u3 mang dấu âm, chỉ có nghĩa khi bình phương).
- Câu đo dùng: không

```text
Thành phần này được lấy trong giấy chứng nhận hiệu chuẩn, tính từ độ không đảm bảo đo mở rộng $ U_{M_{c}} $ , tính theo công thức:
| $ u_{4}=\frac{p}{M_{c}}×\frac{U_{M_{c}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của nhiệt độ pít tông/xylanh chuẩn: u5
Nhiệt độ pít tông/xylanh được đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng 1 °C và độ không đảm bảo đo có thể được lấy bằng Ut = 2 °C, tính theo công thức:
| $ u_{5}=p×\left( α_{p,c}+α_{c,c} \right)×\frac{U_{t}}{\sqrt{2}} $ |  |
| --- | --- |
- Độ không đảm bảo đo của hệ số dãn nở nhiệt: u6
Độ không đảm bảo đo của hệ số dãn nở nhiệt của pít tông/xylanh có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C, tính theo công thức:
| $ u_{6}=p_{c}×\left( α_{p,c}+α_{c,c} \right)×\frac{\Delta}{2} $ |  |
| --- | --- |
```

#### F027 · `9c107e65` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/9c107e65422117230f77e9e5d9412b05`
- Mục: Đánh giá độ không đảm bảo đo (dòng 874 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `p*(alpha_pc+alpha_cc)*(u_t)/(sqrt(2))`
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, điền tay rồi kiểm đơn vị.
- Câu đo dùng: không

```text
Nhiệt độ pít tông/xylanh được đo trực tiếp với điều kiện nhiệt độ duy trì trong khoảng 1 °C và độ không đảm bảo đo có thể được lấy bằng Ut = 2 °C, tính theo công thức:
| $ u_{5}=p×\left( α_{p,c}+α_{c,c} \right)×\frac{U_{t}}{\sqrt{2}} $ |  |
| --- | --- |
- Độ không đảm bảo đo của hệ số dãn nở nhiệt: u6
Độ không đảm bảo đo của hệ số dãn nở nhiệt của pít tông/xylanh có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C, tính theo công thức:
| $ u_{6}=p_{c}×\left( α_{p,c}+α_{c,c} \right)×\frac{\Delta}{2} $ |  |
| --- | --- |
- Độ không đảm bảo đo của gia tốc trọng trường: u7
Được lấy từ giấy chứng nhận hiệu chuẩn. Trường hợp gia tốc trọng trường tính theo vĩ độ, độ cao so với mặt nước biển của nơi đo thì Ug có thể lấy bằng: Ug = 1.10-5 g
Công thức tính gia tốc trọng trường theo vĩ độ và độ cao so với mặt nước biển:
| g = 9,780 318 4 × {1,0 + [0,005 302 4 × sin2(θ)] – [0,000 005 9 × sin2(2θ)]} – 0,000 003 086 × h0 |  |
```

#### F028 · `a4ab0aaa` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/a4ab0aaa746545a459e3471336db4825`
- Mục: Đánh giá độ không đảm bảo đo (dòng 883 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `p_c*(alpha_pc+alpha_cc)*(delta)/(2)`
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, điền tay rồi kiểm đơn vị.
- Câu đo dùng: không

```text
Độ không đảm bảo đo của hệ số dãn nở nhiệt của pít tông/xylanh có thể lấy bằng 10 % và độ lệch so với nhiệt độ chuẩn là 2 °C, tính theo công thức:
| $ u_{6}=p_{c}×\left( α_{p,c}+α_{c,c} \right)×\frac{\Delta}{2} $ |  |
| --- | --- |
- Độ không đảm bảo đo của gia tốc trọng trường: u7
Được lấy từ giấy chứng nhận hiệu chuẩn. Trường hợp gia tốc trọng trường tính theo vĩ độ, độ cao so với mặt nước biển của nơi đo thì Ug có thể lấy bằng: Ug = 1.10-5 g
Công thức tính gia tốc trọng trường theo vĩ độ và độ cao so với mặt nước biển:
| g = 9,780 318 4 × {1,0 + [0,005 302 4 × sin2(θ)] – [0,000 005 9 × sin2(2θ)]} – 0,000 003 086 × h0 |  |
| --- | --- |
trong đó:
g là gia tốc trọng trường nơi đo, m/s2;
θ là vĩ độ nơi đo, o;
```

#### F029 · `d588c326` · thiếu đơn vị

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/d588c3268ad45ce95fb5a4ef860eea13`
- Mục: Đánh giá độ không đảm bảo đo (dòng 907 của Markdown)
- Biểu thức trích: `((p_c)/(g))*((u_g)/(3))`, kết quả [thiếu]
- Biến: g [thiếu], p_c [thiếu], u_g [thiếu]
- Nhận xét: Khớp (hệ số 3 theo U(g) k = 3); điền đơn vị g = m/s2, p_c = Pa, U_g = m/s2.
- Câu đo dùng: không

```text
h0 là độ cao nơi đo so với mặt nước biển, m.
| $ u_{7}=\frac{p_{c}}{g}×\frac{U_{g}}{3} $ |  |
| --- | --- |
- Độ không đảm bảo đo của khối lượng riêng không khí: u8
Giá trị của khối lượng riêng không khí ở điều kiện tiêu chuẩn là 1,2 kg/m3, nhưng do áp suất khí quyển, nhiệt độ môi trường, độ ẩm tương đối thay đổi nên khối lượng riêng không khí có thể thay đổi tối đa 5 % và độ không đảm bảo đo của khối lượng riêng không khí có thể lấy bằng Ua = 5,0.10-2 a , tính theo công thức:
| $ u_{8}=\frac{p}{\left( ρ_{M_{c}}-ρ_{a} \right)}×\frac{U_{ρ_{a}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng: u9
Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng tối đa bằng Uh = 2 mm, tính theo công thức:
| $ u_{9}=ρ_{f}×g×\frac{U_{\Delta h}}{k} $ |  |
| --- | --- |
```

#### F030 · `326cec8a` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/326cec8a63bea9f8b69a3d8cb4f932f0`
- Mục: Đánh giá độ không đảm bảo đo (dòng 916 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, điền tay rồi kiểm đơn vị.
- Câu đo dùng: không

```text
Giá trị của khối lượng riêng không khí ở điều kiện tiêu chuẩn là 1,2 kg/m3, nhưng do áp suất khí quyển, nhiệt độ môi trường, độ ẩm tương đối thay đổi nên khối lượng riêng không khí có thể thay đổi tối đa 5 % và độ không đảm bảo đo của khối lượng riêng không khí có thể lấy bằng Ua = 5,0.10-2 a , tính theo công thức:
| $ u_{8}=\frac{p}{\left( ρ_{M_{c}}-ρ_{a} \right)}×\frac{U_{ρ_{a}}}{k} $ |  |
| --- | --- |
- Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng: u9
Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng tối đa bằng Uh = 2 mm, tính theo công thức:
| $ u_{9}=ρ_{f}×g×\frac{U_{\Delta h}}{k} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
- Độ không đảm bảo đo của lực tác dụng theo phương thẳng đứng: u10
Lực tác dụng theo phương thẳng đứng: F’ = F cos. Trong trường hợp khi < 0,5’ độ không đảm bảo đo theo được ước lượng bằng: U = 5,82.10-4 rad và lấy theo phân bố hình chữ nhật, tính theo công thức:
| $ u_{10}=p×sinθ_{c}×\frac{U_{θ_{c}}}{\sqrt{3}} $ |  |
```

#### F031 · `50849663` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/5084966348f4b6f346d6b71a725a1d39`
- Mục: Đánh giá độ không đảm bảo đo (dòng 925 của Markdown)
- Biểu thức trích: `rho*g*uh/k`, kết quả [Pa]
- Biến: rho [kg/m3] Khối lượng riêng chất lỏng, g [m/s2] Gia tốc trọng trường, uh [m] U_delta_h, k [1] Hệ số phủ k theo chứng nhận
- Nhận xét: u9 = ρf·g·U(Δh)/k.
- Câu đo dùng: không

```text
Độ không đảm bảo đo của chênh lệch chiều cao cột chất lỏng tối đa bằng Uh = 2 mm, tính theo công thức:
| $ u_{9}=ρ_{f}×g×\frac{U_{\Delta h}}{k} $ |  |
| --- | --- |
Phụ lục D (tiếp theo)
- Độ không đảm bảo đo của lực tác dụng theo phương thẳng đứng: u10
Lực tác dụng theo phương thẳng đứng: F’ = F cos. Trong trường hợp khi < 0,5’ độ không đảm bảo đo theo được ước lượng bằng: U = 5,82.10-4 rad và lấy theo phân bố hình chữ nhật, tính theo công thức:
| $ u_{10}=p×sinθ_{c}×\frac{U_{θ_{c}}}{\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{c}=\sqrt{u_{1}^{2}+u_{2}^{2}+…+u_{10}^{2}} $ |  |
| --- | --- |
```

#### F032 · `1767c03c` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/1767c03c2e4092f8a22381169ce5c797`
- Mục: Đánh giá độ không đảm bảo đo (dòng 936 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Khớp nguyên văn; chưa có biểu thức, điền tay rồi kiểm đơn vị.
- Câu đo dùng: không

```text
Lực tác dụng theo phương thẳng đứng: F’ = F cos. Trong trường hợp khi < 0,5’ độ không đảm bảo đo theo được ước lượng bằng: U = 5,82.10-4 rad và lấy theo phân bố hình chữ nhật, tính theo công thức:
| $ u_{10}=p×sinθ_{c}×\frac{U_{θ_{c}}}{\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{c}=\sqrt{u_{1}^{2}+u_{2}^{2}+…+u_{10}^{2}} $ |  |
| --- | --- |
D.2.3 Độ không đảm bảo đo của áp kế kiểm: ubk
D.2.3.1 Độ không đảm bảo đo do độ phân giải: ur
- Đối với các áp kế kiểm kiểu chỉ thị tương tự: Độ phân giải (r) của áp kế kiểm kiểu chỉ thị tương tự là khoảng cách nh nhất giữa hai vạch chia liền kề có thể chia một cách ước lượng để xác định kim chỉ của chỉ thị chỉ vào giá trị nào. Đối với áp kế chỉ thị tương tự độ phân giải có thể được lấy bằng 1/2 hoặc 1/5 giá trị áp suất giữa hai vạch chia liền kề. Trường hợp khoảng cách giữa hai vạch chia 
```

#### F033 · `0cd2d5ed` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/0cd2d5ed5381552c48292b3ad4851e4d`
- Mục: Đánh giá độ không đảm bảo đo (dòng 943 của Markdown)
- Biểu thức trích: `rss(components)`, kết quả [Pa]
- Biến: components [Pa] u1 đến u10 theo thứ tự; giữ nguyên dấu
- Nhận xét: Căn tổng bình phương u1..u10 (nhập dãy thành phần).
- Câu đo dùng: không

```text
- Độ không đảm bảo đo chuẩn liên hợp của tổ hợp chuẩn: uch
| $ u_{c}=\sqrt{u_{1}^{2}+u_{2}^{2}+…+u_{10}^{2}} $ |  |
| --- | --- |
D.2.3 Độ không đảm bảo đo của áp kế kiểm: ubk
D.2.3.1 Độ không đảm bảo đo do độ phân giải: ur
- Đối với các áp kế kiểm kiểu chỉ thị tương tự: Độ phân giải (r) của áp kế kiểm kiểu chỉ thị tương tự là khoảng cách nh nhất giữa hai vạch chia liền kề có thể chia một cách ước lượng để xác định kim chỉ của chỉ thị chỉ vào giá trị nào. Đối với áp kế chỉ thị tương tự độ phân giải có thể được lấy bằng 1/2 hoặc 1/5 giá trị áp suất giữa hai vạch chia liền kề. Trường hợp khoảng cách giữa hai vạch chia 
```

#### F034 · `854d1d92` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/854d1d921002b089762aaa6b161af24c`
- Mục: Đánh giá độ không đảm bảo đo (dòng 960 của Markdown)
- Biểu thức trích: `r/sqrt(6)`, kết quả [Pa]
- Biến: r [Pa] Độ phân giải r theo loại chỉ thị
- Nhận xét: Độ phân giải: r/√6 (tương tự), r/√3 (số).
- Câu đo dùng: không

```text
- Đối với cơ cấu chỉ thị có dạng phân bố là hình tam giác công thức tính độ không đảm bảo đo ur như sau:
| $ u_{r}=\frac{r}{\sqrt{6}} $ |  |
| --- | --- |
- Đối với cơ cấu chỉ thị có dạng phân bố là hình chữ nhật công thức tính độ không đảm bảo đo ur như sau:
| $ u_{r}=\frac{r}{\sqrt{3}} $ |  |
| --- | --- |
D.2.3.2 Độ không đảm bảo đo do độ lệch “0”: uf0
Độ lệch “0” cần được xác định với mỗi chu kỳ đo bao gồm cả chu trình đo khi tăng và giảm áp suất. Các giá trị độ lệch “0” được tính như sau:
| $ f_{0}=max\left\{ \left\| x_{2,0}-x_{1,0} \right\|,\left\| x_{4,0}-x_{3,0} \right\|,\left\| x_{6,0}-x_{5,0} \right\| \right\} $ |  |
| --- | --- |
Các chỉ số của giá trị đo đọc tại điểm “0” của một loạt đo M1 đến M6
```

#### F035 · `7d89530f` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/7d89530f725b53c674b60d64e80149b1`
- Mục: Đánh giá độ không đảm bảo đo (dòng 967 của Markdown)
- Biểu thức trích: `r/sqrt(3)`, kết quả [Pa]
- Biến: r [Pa] Độ phân giải r theo loại chỉ thị
- Nhận xét: Độ phân giải: r/√6 (tương tự), r/√3 (số).
- Câu đo dùng: không

```text
- Đối với cơ cấu chỉ thị có dạng phân bố là hình chữ nhật công thức tính độ không đảm bảo đo ur như sau:
| $ u_{r}=\frac{r}{\sqrt{3}} $ |  |
| --- | --- |
D.2.3.2 Độ không đảm bảo đo do độ lệch “0”: uf0
Độ lệch “0” cần được xác định với mỗi chu kỳ đo bao gồm cả chu trình đo khi tăng và giảm áp suất. Các giá trị độ lệch “0” được tính như sau:
| $ f_{0}=max\left\{ \left\| x_{2,0}-x_{1,0} \right\|,\left\| x_{4,0}-x_{3,0} \right\|,\left\| x_{6,0}-x_{5,0} \right\| \right\} $ |  |
| --- | --- |
Các chỉ số của giá trị đo đọc tại điểm “0” của một loạt đo M1 đến M6
Phụ lục D (kết thúc)
Công thức tính độ không đảm bảo đo uf0 như sau:
| $ u_{f0}=\frac{f_{0}}{2\sqrt{3}} $ |  |
```

#### F036 · `f547b448` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/f547b448d76775a13db20f88bc2f6dce`
- Mục: Đánh giá độ không đảm bảo đo (dòng 976 của Markdown)
- Biểu thức trích: `max(abs(x2-x1),abs(x4-x3),abs(x6-x5))`, kết quả [Pa]
- Biến: x1 [Pa] Chỉ thị tại điểm 0 của loạt M1, x2 [Pa] Chỉ thị tại điểm 0 của loạt M2, x3 [Pa] Chỉ thị tại điểm 0 của loạt M3, x4 [Pa] Chỉ thị tại điểm 0 của loạt M4, x5 [Pa] Chỉ thị tại điểm 0 của loạt M5, x6 [Pa] Chỉ thị tại điểm 0 của loạt M6
- Nhận xét: Sai lệch điểm không: lớn nhất của ba cặp |x2−x1|, |x4−x3|, |x6−x5|.
- Câu đo dùng: không

```text
| $ f_{0}=max\left\{ \left\| x_{2,0}-x_{1,0} \right\|,\left\| x_{4,0}-x_{3,0} \right\|,\left\| x_{6,0}-x_{5,0} \right\| \right\} $ |  |
| --- | --- |
Các chỉ số của giá trị đo đọc tại điểm “0” của một loạt đo M1 đến M6
```

#### F037 · `13154ca4` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/13154ca42d723600a72717bf2ed7309e`
- Mục: Đánh giá độ không đảm bảo đo (dòng 987 của Markdown)
- Biểu thức trích: `f0/(2*sqrt(3))`, kết quả [Pa]
- Biến: f0 [Pa] Độ lệch điểm không f0 đã xác định từ M1 đến M6
- Nhận xét: f0/(2√3).
- Câu đo dùng: không

```text
Công thức tính độ không đảm bảo đo uf0 như sau:
| $ u_{f0}=\frac{f_{0}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.3 Độ không đảm bảo đo do độ lặp lại: ub’
Độ không đảm bảo đo do độ lặp lại được xác định như sau:
| $ b^{'}_{up,j}=\left\| \left( x_{3,j}-x_{3,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b^{'}_{mean,j}=max\left\{ b^{'}_{up,j}-b^{'}_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
```

#### F038 · `d2ae2d8c` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/d2ae2d8cf5f379a6c098f25fe2835139`
- Mục: Đánh giá độ không đảm bảo đo (dòng 996 của Markdown)
- Biểu thức trích: `abs((x3_j-x3_0)-(x1_j-x1_0))`, kết quả [Pa]
- Biến: x3_j [Pa] Chỉ thị loạt M3 tại điểm j, x3_0 [Pa] Chỉ thị loạt M3 tại điểm 0, x1_j [Pa] Chỉ thị loạt M1 tại điểm j, x1_0 [Pa] Chỉ thị loạt M1 tại điểm 0
- Nhận xét: Độ lặp lại / tái lặp theo từng loạt đo.
- Câu đo dùng: không

```text
| $ b^{'}_{up,j}=\left\| \left( x_{3,j}-x_{3,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b^{'}_{mean,j}=max\left\{ b^{'}_{up,j}-b^{'}_{down,j} \right\} $ |  |
```

#### F039 · `c16814b6` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/c16814b6f8c12ae0476d56dd295680df`
- Mục: Đánh giá độ không đảm bảo đo (dòng 998 của Markdown)
- Biểu thức trích: `abs((x4_j-x4_0)-(x2_j-x2_0))`, kết quả [Pa]
- Biến: x4_j [Pa] Chỉ thị loạt M4 tại điểm j, x4_0 [Pa] Chỉ thị loạt M4 tại điểm 0, x2_j [Pa] Chỉ thị loạt M2 tại điểm j, x2_0 [Pa] Chỉ thị loạt M2 tại điểm 0
- Nhận xét: Độ lặp lại / tái lặp theo từng loạt đo.
- Câu đo dùng: không

```text
| $ b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b^{'}_{mean,j}=max\left\{ b^{'}_{up,j}-b^{'}_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
```

#### F040 · `f95eac45` · NGHI SAI

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/f95eac4518acd2bde8d3748348f47172`
- Mục: Đánh giá độ không đảm bảo đo (dòng 999 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Ghi max{b_up − b_down}; đại lượng là giá trị lớn nhất của hai chiều, khả năng thiếu dấu phẩy.
- Câu đo dùng: không

```text
| $ b^{'}_{down,j}=\left\| \left( x_{4,j}-x_{4,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b^{'}_{mean,j}=max\left\{ b^{'}_{up,j}-b^{'}_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
Công thức tính độ không đảm bảo đo ub’ như sau:
| $ u_{b^{'}}=\frac{b^{'}_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.4 Độ không đảm bảo đo do độ tái lặp lại: ub
Độ không đảm bảo đo do độ tái lặp lại được xác định như sau:
| $ b_{up,j}=\left\| \left( x_{5,j}-x_{5,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
```

#### F041 · `008d3d47` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/008d3d470980736ff511455618938d1e`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1007 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Chia 2√3; chưa có biểu thức, "Phân tích lại" rồi điền đơn vị Pa.
- Câu đo dùng: không

```text
Công thức tính độ không đảm bảo đo ub’ như sau:
| $ u_{b^{'}}=\frac{b^{'}_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.4 Độ không đảm bảo đo do độ tái lặp lại: ub
Độ không đảm bảo đo do độ tái lặp lại được xác định như sau:
| $ b_{up,j}=\left\| \left( x_{5,j}-x_{5,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b_{mean,j}=max\left\{ b_{up,j}-b_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
```

#### F042 · `3d9a8c22` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/3d9a8c2224d470e2d1e174286a3ed591`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1016 của Markdown)
- Biểu thức trích: `abs((x5_j-x5_0)-(x1_j-x1_0))`, kết quả [Pa]
- Biến: x5_j [Pa] Chỉ thị loạt M5 tại điểm j, x5_0 [Pa] Chỉ thị loạt M5 tại điểm 0, x1_j [Pa] Chỉ thị loạt M1 tại điểm j, x1_0 [Pa] Chỉ thị loạt M1 tại điểm 0
- Nhận xét: Độ lặp lại / tái lặp theo từng loạt đo.
- Câu đo dùng: không

```text
| $ b_{up,j}=\left\| \left( x_{5,j}-x_{5,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\| $ |  |
| --- | --- |
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b_{mean,j}=max\left\{ b_{up,j}-b_{down,j} \right\} $ |  |
```

#### F043 · `9800d832` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/9800d832396dc12db5f9b978a099d9a3`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1018 của Markdown)
- Biểu thức trích: `abs((x6_j-x6_0)-(x2_j-x2_0))`, kết quả [Pa]
- Biến: x6_j [Pa] Chỉ thị loạt M6 tại điểm j, x6_0 [Pa] Chỉ thị loạt M6 tại điểm 0, x2_j [Pa] Chỉ thị loạt M2 tại điểm j, x2_0 [Pa] Chỉ thị loạt M2 tại điểm 0
- Nhận xét: Độ lặp lại / tái lặp theo từng loạt đo.
- Câu đo dùng: không

```text
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b_{mean,j}=max\left\{ b_{up,j}-b_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
```

#### F044 · `69172b74` · NGHI SAI

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/69172b74088d0f4495c356c51234661b`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1019 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Ghi max{b_up − b_down}; đại lượng là giá trị lớn nhất của hai chiều, khả năng thiếu dấu phẩy.
- Câu đo dùng: không

```text
| $ b_{down,j}=\left\| \left( x_{6,j}-x_{6,0} \right)-\left( x_{2,j}-x_{2,0} \right) \right\| $ |  |
| $ b_{mean,j}=max\left\{ b_{up,j}-b_{down,j} \right\} $ |  |
Với j là số thứ tự của điểm đo.
Công thức tính độ không đảm bảo đo ub như sau:
| $ u_{b}=\frac{b_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.5 Độ không đảm bảo đo do độ hồi sai: uh
Độ không đảm bảo đo do độ hồi sai được xác định như sau:
| $ h_{mean,j}=\frac{1}{n}\left\{ \left\| \left( x_{2,j}-x_{1,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\|+\left\| \left( x_{4,j}-x_{3,0} \right)-\left( x_{3,j}-x_{3,0} \right) \right\|+\left\| \left( x_{6,j}-x_{5,0} \right)-\left( x_{5,j}-x_{5,0} \right) \right\| \right\} $ |  |
| --- | --- |
Với j là số của điểm đo và n là số chu kỳ đo trong chu trình.
```

#### F045 · `51cea592` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/51cea59259c4c3dc47599b296376fa1c`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1027 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(b_meanj)/(2*sqrt(3))`
- Nhận xét: Chia 2√3; chưa có biểu thức, "Phân tích lại" rồi điền đơn vị Pa.
- Câu đo dùng: không

```text
Công thức tính độ không đảm bảo đo ub như sau:
| $ u_{b}=\frac{b_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
D.2.3.5 Độ không đảm bảo đo do độ hồi sai: uh
Độ không đảm bảo đo do độ hồi sai được xác định như sau:
| $ h_{mean,j}=\frac{1}{n}\left\{ \left\| \left( x_{2,j}-x_{1,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\|+\left\| \left( x_{4,j}-x_{3,0} \right)-\left( x_{3,j}-x_{3,0} \right) \right\|+\left\| \left( x_{6,j}-x_{5,0} \right)-\left( x_{5,j}-x_{5,0} \right) \right\| \right\} $ |  |
| --- | --- |
Với j là số của điểm đo và n là số chu kỳ đo trong chu trình.
```

#### F046 · `85bcc68c` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/85bcc68cffc601d185feee5dd90e89d1`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1036 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Độ trễ trung bình; bản trích dài, đối chiếu nguyên văn trong Word trước khi gõ biểu thức.
- Câu đo dùng: không

```text
| $ h_{mean,j}=\frac{1}{n}\left\{ \left\| \left( x_{2,j}-x_{1,0} \right)-\left( x_{1,j}-x_{1,0} \right) \right\|+\left\| \left( x_{4,j}-x_{3,0} \right)-\left( x_{3,j}-x_{3,0} \right) \right\|+\left\| \left( x_{6,j}-x_{5,0} \right)-\left( x_{5,j}-x_{5,0} \right) \right\| \right\} $ |  |
| --- | --- |
Với j là số của điểm đo và n là số chu kỳ đo trong chu trình.
```

#### F047 · `881fe202` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/881fe202ba3392cd5278caafc8e6abd8`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1045 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Gợi ý khi bấm "Phân tích lại" (sau khi triển khai PR #17): `(h_meanj)/(2*sqrt(3))`
- Nhận xét: Chia 2√3; chưa có biểu thức, "Phân tích lại" rồi điền đơn vị Pa.
- Câu đo dùng: không

```text
Công thức tính độ không đảm bảo đo uh như sau:
| $ u_{h}=\frac{h_{mean,j}}{2\sqrt{3}} $ |  |
| --- | --- |
- Độ không đảm bảo đo chuẩn liên hợp của DPI 610: ubk
| $ u_{bk}=\sqrt{u_{r}^{2}+u_{f_{0}}^{2}+u_{b^{'}}^{2}+u_{b}^{2}+u_{h}^{2}} $ |  |
| --- | --- |
D.2.4 Độ không đảm bảo đo liên hợp: uc
| $ u_{c}=\sqrt{u_{a}^{2}+u_{c}^{2}+u_{bk}^{2}} $ |  |
| --- | --- |
D.2.5 Độ không đảm bảo đo mở rộng: Uc
| $ U_{c}=k×u_{c} $ |  |
```

#### F048 · `acda4b2a` · chưa có biểu thức / cần gõ tay

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/acda4b2a5b92160c67ab6cda4d160e64`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1052 của Markdown)
- Biểu thức trích: `(trống)`, kết quả [thiếu]
- Biến: —
- Nhận xét: Căn tổng bình phương ur, uf0, ub', ub, uh; điền tay.
- Câu đo dùng: không

```text
- Độ không đảm bảo đo chuẩn liên hợp của DPI 610: ubk
| $ u_{bk}=\sqrt{u_{r}^{2}+u_{f_{0}}^{2}+u_{b^{'}}^{2}+u_{b}^{2}+u_{h}^{2}} $ |  |
| --- | --- |
D.2.4 Độ không đảm bảo đo liên hợp: uc
| $ u_{c}=\sqrt{u_{a}^{2}+u_{c}^{2}+u_{bk}^{2}} $ |  |
| --- | --- |
D.2.5 Độ không đảm bảo đo mở rộng: Uc
| $ U_{c}=k×u_{c} $ |  |
| --- | --- |
```

#### F049 · `23637bd3` · NGHI SAI

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/23637bd33d23e06d48ae5ce6b1edfd40`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1059 của Markdown)
- Biểu thức trích: `sqrt(u_a**(2)+u_c**(2)+u_bk**(2))`, kết quả [thiếu]
- Biến: u_a [thiếu], u_bk [thiếu], u_c [thiếu]
- Nhận xét: uc xuất hiện ở cả hai vế: trong căn phải là uch (độ không đảm bảo của chuẩn).
- Câu đo dùng: không

```text
D.2.4 Độ không đảm bảo đo liên hợp: uc
| $ u_{c}=\sqrt{u_{a}^{2}+u_{c}^{2}+u_{bk}^{2}} $ |  |
| --- | --- |
D.2.5 Độ không đảm bảo đo mở rộng: Uc
| $ U_{c}=k×u_{c} $ |  |
| --- | --- |
```

#### F050 · `f902aa5e` · khớp

- Mở: `#cong-thuc/2023._QTKD_1.190_2023_DPI_610_ND_24.01.24/f902aa5edd8d9565542623816f8c2556`
- Mục: Đánh giá độ không đảm bảo đo (dòng 1066 của Markdown)
- Biểu thức trích: `k*uc`, kết quả [Pa]
- Biến: k [1] Hệ số phủ k theo chứng nhận, uc [Pa] Độ không đảm bảo liên hợp đã được xác định
- Nhận xét: U = k·uc; đơn vị Pa.
- Câu đo dùng: không

```text
D.2.5 Độ không đảm bảo đo mở rộng: Uc
| $ U_{c}=k×u_{c} $ |  |
| --- | --- |
```

