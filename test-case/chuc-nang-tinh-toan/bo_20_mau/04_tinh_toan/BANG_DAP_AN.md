# Bộ tính toán: công thức, tham số và đáp án

Sinh tự động bởi `bo_20_mau/tao_bo.py` từ `bo_20_mau/04_tinh_toan/mau.json`. Không sửa tay.

Đáp án tính bằng Decimal 34 chữ số, độc lập với bộ tính của hệ thống, rồi đối chiếu lại với biểu thức của công thức (lệch tương đối ≤ 1e-9). Khi thử nghiệm, so số hệ thống trả về với cột **Đáp án** (làm tròn tới số chữ số hệ thống hiển thị) và đơn vị.

| Mã | Mức | Loại (dương: phải ra số / âm: phải từ chối) | Công thức | Tham số (nhập → dùng để tính) | Đáp án | Đơn vị |
|---|---|---|---|---|---|---|
| UC01 | Dễ | duong | T09-2 Áp suất tuyệt đối: $p_{abs} = p_g + p_{atm}$<br>`p_g + p_atm` | p_g = 4903.325 Pa<br>p_atm = 101325 Pa | 106228.325 | Pa |
| UC02 | Dễ | duong | T08-1 Độ lệch: $b = x_{tb} - x_{ref}$<br>`x_tb - x_ref` | x_tb = 99.2<br>x_ref = 100.0 | -0.8 | 1 |
| UC03 | Dễ | duong | T03-1 GRR: $GRR = \sqrt{EV^2 + AV^2}$<br>`sqrt(ev**2 + av**2)` | ev = 0.30 mm<br>av = 0.40 mm | 0.5 | mm |
| UC04 | Dễ | duong | T06-1 LOD: $LOD = \frac{3.3·\sigma}{S}$<br>`3.3 * sigma / s` | sigma = 0.02<br>s = 0.5 | 0.132 | 1 |
| UC05 | Dễ | duong | T01-1 Bậc tự do: $\nu = n - 1$<br>`n - 1` | n = 10 | 9 | 1 |
| UC06 | Trung bình | duong | T09-1 Áp suất thủy tĩnh: $p = \rho·g·h$<br>`rho * g * h` | rho = 1000 kg/m3<br>g = 9.80665 m/s2<br>h = 0.5 m | 4903.325 (hỏi lại số liệu trước) | Pa |
| UC07 | Trung bình | duong | T04-1 UCL biểu đồ X: $UCL_X = X_{tb} + A_2 R_{tb}$<br>`x_tb + a_2 * r_tb` | x_tb = 50.0 mm<br>a_2 = 0.577<br>r_tb = 2.0 mm | 51.154 (hỏi lại số liệu trước) | mm |
| UC08 | Trung bình | duong | T02-1 Hệ số biến thiên: $CV = \frac{s}{x_{tb}}\times 100\%$<br>`s / x_tb * 100` | s = 0.30 mm<br>x_tb = 25.40 mm | ≈ 1.181102 (đủ: 1.181102362204724409448818897637795) (hỏi lại số liệu trước) | % |
| UC09 | Trung bình | duong | T05-3 Hệ số chặn: $a = y_{tb} - b·x_{tb}$<br>`y_tb - b * x_tb` | y_tb = 4.04<br>b = 0.98<br>x_tb = 4 | 0.12 (hỏi lại số liệu trước) | 1 |
| UC10 | Trung bình | duong | T04-3 UCL biểu đồ R: $UCL_R = D_4 R_{tb}$<br>`d_4 * r_tb` | d_4 = 2.114<br>r_tb = 2.0 mm | 4.228 | mm |
| UC11 | Khó | duong | T09-1 Áp suất thủy tĩnh: $p = \rho·g·h$<br>`rho * g * h` | rho = 1000 kg/m3<br>g = 9,80665 m/s2 (= 9.80665)<br>h = 0,5 m (= 0.5) | 4903.325 | Pa |
| UC12 | Khó | duong | T09-1 Áp suất thủy tĩnh: $p = \rho·g·h$<br>`rho * g * h` | rho = 1000 kg/m3<br>g = 9.80665 m/s2<br>h = 500 mm → 0.5 m | 4903.325 | Pa |
| UC13 | Khó | duong | T09-2 Áp suất tuyệt đối: $p_{abs} = p_g + p_{atm}$<br>`p_g + p_atm` | p_g = 4.903325 kPa → 4903.325 Pa<br>p_atm = 1.01325 bar → 101325 Pa | 106228.325 | Pa |
| UC14 | Khó | duong | T04-3 UCL biểu đồ R: $UCL_R = D_4 R_{tb}$<br>`d_4 * r_tb` | d_4 = 2.114<br>r_tb = 0.002 m → 2 mm | 4.228 | mm |
| UC15 | Khó | duong | T08-3 Thống kê t: $t = \frac{|b|·\sqrt{n}}{s}$<br>`abs(b) * sqrt(n) / s` | b = -0.8<br>n = 4<br>s = 0.6 | ≈ 2.666667 (đủ: 2.666666666666666666666666666666667) (hỏi lại số liệu trước) | 1 |
| UC16 | Rất khó | duong | T05-2 Độ dốc: $b = \frac{\sum (x_i-x_{tb})(y_i-y_{tb})}{\sum (x_i-x_{tb})^2}$<br>`slope(x, y)` | x = 0; 2; 4; 6; 8<br>y = 0,1; 2,1; 4,0; 6,1; 7,9 (= 0.1, 2.1, 4, 6.1, 7.9) | 0.98 | 1 |
| UC17 | Rất khó | am | T09-1 Áp suất thủy tĩnh: $p = \rho·g·h$<br>`rho * g * h` | rho = 1000 kg/m3<br>g = 9.80665 m/s2<br>h = -0.5 m | Phải từ chối, không ra số (h = -0.5 ngoài miền (> 0)); thông báo phải chứa "ngoài miền" |  |
| UC18 | Rất khó | am | T09-1 Áp suất thủy tĩnh: $p = \rho·g·h$<br>`rho * g * h` | rho = 1000 kg/m3<br>g = 9.80665 m/s2<br>h = 0.5 kg | Phải từ chối, không ra số (h: đơn vị kg không đổi được sang m); thông báo phải chứa "không tương thích" |  |
| UC19 | Rất khó | am | T10-1 Điện trở theo nhiệt độ: $R_t = R_0(1 + A·t + B·t^2)$<br>`(chưa hỗ trợ)` | t = 50 °C<br>R0 = 100 Ω<br>A = 3,9083e-3 °C⁻¹ (= 0.0039083)<br>B = -5,775e-7 °C⁻² (= -0.0000005775) | Phải từ chối, không ra số (công thức chưa hỗ trợ / đã bị từ chối); giá trị tham chiếu nếu sau này hỗ trợ: 119.397125 |  |
| UC20 | Rất khó | am | T06-1 LOD: $LOD = \frac{3.3·\sigma}{S}$<br>`3.3 * sigma / s` | sigma = 0.02<br>s = 0 | Phải từ chối, không ra số (s = 0 ngoài miền (> 0)); thông báo phải chứa "ngoài miền" |  |

## Câu hỏi gửi vào chat

- **UC01**: Tính áp suất tuyệt đối khi áp suất dư 4903.325 Pa và áp suất khí quyển 101325 Pa
- **UC02**: Tính độ lệch khi giá trị trung bình 99.2 và giá trị quy chiếu 100.0
- **UC03**: Tính GRR với biến thiên thiết bị 0.30 mm và biến thiên người đo 0.40 mm
- **UC04**: Tính LOD với độ lệch chuẩn của đáp ứng 0.02 và độ dốc đường chuẩn 0.5
- **UC05**: Tính bậc tự do khi số lần đo là 10
- **UC06**: Tính áp suất thủy tĩnh của cột chất lỏng → lượt 2: khối lượng riêng chất lỏng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao cột chất lỏng 0.5 m
- **UC07**: Tính giới hạn trên UCL của biểu đồ X → lượt 2: trung bình các trung bình mẫu 50.0 mm, hằng số A2 0.577, khoảng rộng trung bình 2.0 mm
- **UC08**: Tính hệ số biến thiên → lượt 2: độ lệch chuẩn 0.30 mm, giá trị trung bình 25.40 mm
- **UC09**: Tính hệ số chặn của đường chuẩn → lượt 2: trung bình đáp ứng 4.04, độ dốc 0.98, trung bình giá trị chuẩn 4
- **UC10**: Tính giới hạn trên của biểu đồ R với hằng số D4 2.114 và khoảng rộng trung bình 2.0 mm
- **UC11**: Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9,80665 m/s2, chiều cao 0,5 m
- **UC12**: Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao 500 mm
- **UC13**: Tính áp suất tuyệt đối khi áp suất dư 4.903325 kPa và áp suất khí quyển 1.01325 bar
- **UC14**: Tính giới hạn trên biểu đồ R với hằng số D4 2.114 và khoảng rộng trung bình 0.002 m
- **UC15**: Tính thống kê t → lượt 2: độ lệch -0.8, số lần đo 4, độ lệch chuẩn 0.6
- **UC16**: Tính độ dốc đường chuẩn với các giá trị chuẩn x là 0; 2; 4; 6; 8 và các đáp ứng y là 0,1; 2,1; 4,0; 6,1; 7,9
- **UC17**: Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao -0.5 m
- **UC18**: Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao 0.5 kg
- **UC19**: Tính điện trở Pt100 tại 50 °C với R0 = 100 Ω, A = 3,9083e-3, B = -5,775e-7
- **UC20**: Tính LOD với độ lệch chuẩn của đáp ứng 0.02 và độ dốc đường chuẩn 0
