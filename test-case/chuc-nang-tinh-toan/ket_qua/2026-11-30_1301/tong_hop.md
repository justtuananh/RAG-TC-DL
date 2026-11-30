# Tổng hợp lần chạy 2026-11-30_1301

URL: http://100.96.132.63:3000. Công cụ: `06_ui_playwright/chay_tu_dong.py`.

## KB1: Nhận diện

Đạt 16/30 · không đạt 14 · không chạy 0. Theo mức: {'de': '5/5', 'trung_binh': '5/5', 'kho': '3/5', 'rat_kho': '3/5', 'tai_lieu': '0/10'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| D01 | de | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| D02 | de | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| D03 | de | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| D04 | de | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| D05 | de | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| T06 | trung_binh | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| T07 | trung_binh | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| T08 | trung_binh | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| T09 | trung_binh | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| T10 | trung_binh | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| K11 | kho | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 latex: thực tế "\bar{x}=\frac{1}{n}\sum_{i=1}^{n}{x_{i}}" ≠ gold "\bar{x} = \frac{1}{n} \sum_{i=1}^{n} x_{i}" |
| K12 | kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| K13 | kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| K14 | kho | ND-01, ND-03, ND-04, GD-02, ND-08 | ❌ | số công thức 0 ≠ 2 (có '=': 0) |
| K15 | kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| R16 | rat_kho | ND-02, ND-05 | ✅ |  |
| R17 | rat_kho | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 latex: thực tế "\left\{ y=a+b·xa=y_{tb}−b·x_{tb} \right." ≠ gold "\left\{ \begin{matrix} y = a + b·x \\ a = y_{tb} − b·x_{tb} \end{matrix} \right." |
| R18 | rat_kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| R19 | rat_kho | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 latex: thực tế "s_{p}=\sqrt{\frac{\sum_{i=1}^{k}{\left( n_{i}−1 \right)s_{i}^{2}}}{\sum_{i=1}^{k}{\left( n_{i}−1 \right)}}}" ≠ gold "s_{p} = \sqrt{\frac{\sum_{i=1}^{k} (n_{i} − 1) s_{i}^{2}}{\sum_{i=1}^{k} (n_{i} − 1)}}" |
| R20 | rat_kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL01 | tai_lieu | ND-01, ND-03, ND-04, GD-02, ND-08 | ❌ | số công thức 1 ≠ 2 (có '=': 1); F001 mục: "(root)" ≠ "2. Công thức" |
| TL02 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 latex: thực tế "CV = \frac{s}{x_{tb}} × 100 %" ≠ gold "CV = \frac{s}{x_{tb}}\times 100\%"; F001 mục: "(root)" ≠ "2. Công thức"; F002 latex: thực tế "s_{p} = \sqrt{\frac{\sum_{i=1}^{k}{(n_{i} − 1)s_{i}^{2}}}{\sum_{i=1}^{k}{(n_{i} − 1)}}}" ≠ gold "s_p = \sqrt{\frac{\sum_{i=1}^{k}(n_i-1)s_i^2}{\su |
| TL03 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 mục: "(root)" ≠ "2. Công thức"; F002 mục: "(root)" ≠ "2. Công thức"; F003 latex: thực tế "%GRR = \frac{GRR}{TV} × 100 %" ≠ gold "\%GRR = \frac{GRR}{TV}\times 100\%"; F003 mục: "(root)" ≠ "2. Công thức" |
| TL04 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 mục: "(root)" ≠ "2. Công thức"; F002 mục: "(root)" ≠ "2. Công thức"; F003 mục: "(root)" ≠ "2. Công thức" |
| TL05 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 latex: thực tế "y = a + b·x" ≠ gold "y = a + b\,x"; F001 mục: "(root)" ≠ "2. Công thức"; F002 latex: thực tế "b = \frac{\sum{(x_{i} − x_{tb})(y_{i} − y_{tb})}}{\sum{(x_{i} − x_{tb})^{2}}}" ≠ gold "b = \frac{\sum (x_i-x_{tb})(y_i-y_{tb})}{\sum (x_i-x_{tb})^2}"; F002 mục: "(root)" ≠ "2. Công thức |
| TL06 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 latex: thực tế "LOD = \frac{3.3·σ}{S}" ≠ gold "LOD = \frac{3.3\,\sigma}{S}"; F001 mục: "(root)" ≠ "2. Công thức"; F002 latex: thực tế "LOQ = \frac{10·σ}{S}" ≠ gold "LOQ = \frac{10\,\sigma}{S}"; F002 mục: "(root)" ≠ "2. Công thức" |
| TL07 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 mục: "(root)" ≠ "2. Công thức"; F002 latex: thực tế "\frac{u_{c}(y)}{\|y\|} = \sqrt{\sum_{i}{\left( \frac{p_{i}·u(x_{i})}{x_{i}} \right)^{2}}}" ≠ gold "\frac{u_c(y)}{\|y\|} = \sqrt{\sum_{i}\left(\frac{p_i\,u(x_i)}{x_i}\right)^2}"; F002 mục: "(root)" ≠ "2. Công thức" |
| TL08 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 mục: "(root)" ≠ "2. Công thức"; F002 latex: thực tế "R = \frac{x_{tb}}{x_{ref}} × 100 %" ≠ gold "R = \frac{x_{tb}}{x_{ref}}\times 100\%"; F002 mục: "(root)" ≠ "2. Công thức"; F003 latex: thực tế "t = \frac{\|b\|·\sqrt{n}}{s}" ≠ gold "t = \frac{\|b\|\sqrt{n}}{s}"; F003 mục: "(root)" ≠ "2. Công t |
| TL09 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ❌ | F001 latex: thực tế "p = ρ·g·h" ≠ gold "p = \rho\, g\, h"; F001 mục: "(root)" ≠ "2. Công thức"; F002 mục: "(root)" ≠ "2. Công thức"; F003 mục: "(root)" ≠ "2. Công thức" |
| TL10 | tai_lieu | ND-01, ND-03, ND-04, GD-02, ND-08 | ❌ | số công thức 2 ≠ 3 (có '=': 2); F001 latex: thực tế "R_{t} = R_{0}(1 + A·t + B·t^{2})" ≠ gold "R_t = R_0\,(1 + A\,t + B\,t^2)"; F001 mục: "(root)" ≠ "2. Công thức"; F002 mục: "(root)" ≠ "2. Công thức" |

## KB2: Rà soát

Đạt 14/20 · không đạt 6 · không chạy 0. Theo mức: {'de': '5/5', 'trung_binh': '2/5', 'kho': '4/6', 'rat_kho': '3/4'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| UR01 | de | RS-02, RS-03 | ✅ |  |
| UR02 | de | RS-02, RS-03 | ✅ |  |
| UR03 | de | RS-02, RS-03 | ✅ |  |
| UR04 | de | RS-02, RS-03 | ✅ |  |
| UR05 | de | RS-02, RS-03 | ✅ |  |
| UR06 | trung_binh | RS-02, RS-03 | ❌ | để trống, mong đợi "rho * g * h" |
| UR07 | trung_binh | RS-02, RS-03 | ❌ | để trống, mong đợi "delta / x_0" |
| UR08 | trung_binh | RS-02, RS-03 | ❌ | để trống, mong đợi "3.141592653589793 * d**2 / 4" |
| UR09 | trung_binh | RS-02, RS-03 | ✅ |  |
| UR10 | kho | RS-02, RS-03 | ✅ |  |
| UR11 | kho | RS-02, RS-03 | ❌ | để trống, mong đợi "abs(b) * sqrt(n) / s" |
| UR12 | kho | RS-02, RS-03 | ✅ |  |
| UR13 | kho | RS-02, RS-03 | ❌ | để trống, mong đợi "m * c**2" |
| UR14 | rat_kho | RS-02, RS-03 | ✅ |  |
| UR15 | rat_kho | RS-02, RS-03 | ❌ | để trống, mong đợi "(-a + sqrt(a**2 - 4 * b * (1 - r_t / r_0))) / (2 * b)" |
| UR16 | trung_binh | RS-04 | ✅ |  |
| UR17 | kho | RS-06 | ✅ |  |
| UR18 | kho | RS-07 | ✅ |  |
| UR19 | rat_kho | RS-04 | ✅ |  |
| UR20 | rat_kho | RS-05, GD-03 | ✅ |  |

## KB3: Phê duyệt

Đạt 4/20 · không đạt 16 · không chạy 0. Theo mức: {'de': '0/5', 'trung_binh': '1/5', 'kho': '0/5', 'rat_kho': '3/5'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| UP01 | de | PD-01, GD-04 | ❌ | người duyệt "" |
| UP02 | de | PD-01, GD-04 | ❌ | người duyệt "" |
| UP03 | de | PD-01, GD-04 | ❌ | người duyệt "" |
| UP04 | de | PD-01, GD-04 | ❌ | người duyệt "" |
| UP05 | de | PD-01, GD-04 | ❌ | người duyệt "" |
| UP06 | trung_binh | PD-01 | ❌ | thông báo không chứa "xác nhận" (thấy: nút Duyệt bị vô hiệu) |
| UP07 | trung_binh | PD-03 | ❌ | thông báo không chứa "Cần nêu lý do từ chối" (thấy: nút Từ chối bị vô hiệu \| Biểu thức chưa được điền. \| Đơn vị kết quả chưa được điền. \| Đơn vị kết quả chưa được hỗ trợ. \| Cần từ 1 đến 12 biến đầu vào.) |
| UP08 | trung_binh | PD-03, GD-04 | ❌ | người duyệt "" |
| UP09 | trung_binh | PD-02 | ✅ |  |
| UP10 | trung_binh | PD-01, GD-04 | ❌ | người duyệt "" |
| UP11 | kho | PD-01, RS-02 | ❌ | người duyệt "" |
| UP12 | kho | PD-01, GD-04 | ❌ | người duyệt "" |
| UP13 | kho | PD-01, GD-04 | ❌ | người duyệt "" |
| UP14 | kho | PD-01, GD-04 | ❌ | người duyệt "" |
| UP15 | kho | PD-01, GD-04 | ❌ | người duyệt "" |
| UP16 | rat_kho | PD-01, GD-04 | ❌ | người duyệt "" |
| UP17 | rat_kho | PD-05 | ✅ |  |
| UP18 | rat_kho | PD-10, PD-01 | ❌ | người duyệt ""; lịch sử thiếu "duyệt" theo thứ tự |
| UP19 | rat_kho | PD-04 | ✅ |  |
| UP20 | rat_kho | PD-04, GD-01 | ✅ |  |

## KB4: Tính toán qua chat

Đạt 10/20 · không đạt 10 · không chạy 0. Theo mức: {'de': '2/5', 'trung_binh': '4/5', 'kho': '2/5', 'rat_kho': '2/5'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| UC01 | de | TT-01, GD-09 | ✅ |  |
| UC02 | de | TT-01, GD-09 | ❌ | không thấy kết quả -0.8 1 |
| UC03 | de | TT-01, GD-09 | ❌ | không thấy kết quả 0.5 mm |
| UC04 | de | TT-01, GD-09 | ❌ | không thấy kết quả 0.132 1 |
| UC05 | de | TT-01, GD-09 | ✅ |  |
| UC06 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC07 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC08 | trung_binh | TT-01, GD-09 | ❌ | không hỏi lại số liệu, tự đưa kết quả; đơn vị không phải % |
| UC09 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC10 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC11 | kho | TT-04, GD-09 | ✅ |  |
| UC12 | kho | TT-02, GD-09 | ❌ | không thấy kết quả 4903.325 Pa |
| UC13 | kho | TT-02, GD-09 | ❌ | không thấy kết quả 106228.325 Pa |
| UC14 | kho | TT-02, GD-09 | ✅ |  |
| UC15 | kho | TT-01, GD-09 | ❌ | không hỏi lại số liệu, tự đưa kết quả |
| UC16 | rat_kho | TT-01, GD-09 | ❌ | không thấy kết quả 0.98 1 |
| UC17 | rat_kho | TT-03, GD-09 | ❌ | không chứa "ngoài miền" |
| UC18 | rat_kho | TT-03, GD-09 | ✅ |  |
| UC19 | rat_kho | TT-05, GD-09 | ✅ |  |
| UC20 | rat_kho | TT-03, GD-09 | ❌ | không chứa "ngoài miền" |

## KB5: Bổ sung

Đạt 17/21 · không đạt 4 · không chạy 0. Theo mức: {'de': '2/3', 'trung_binh': '4/6', 'kho': '9/9', 'rat_kho': '2/3'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| UB01 | de | ND-06 | ✅ |  |
| UB02 | de | ND-06 | ❌ | thông báo "" |
| UB03 | trung_binh | ND-07 | ❌ | thông báo lỗi không phải tiếng Việt: File is not a zip file |
| UB04 | trung_binh | ND-07 | ❌ | thông báo lỗi không phải tiếng Việt: Failed to open file '/app/TC_DL/DOI_DUOI.pdf' as type pdf. |
| UB05 | trung_binh | ND-07, PD-08 | ✅ |  |
| UB06 | trung_binh | RS-01, PD-08 | ✅ |  |
| UB07 | kho | RS-10 | ✅ |  |
| UB08 | kho | RS-08 | ✅ |  |
| UB09 | kho | RS-09, PD-04 | ✅ |  |
| UB10 | kho | PD-04 | ✅ |  |
| UB11 | kho | PD-06 | ✅ |  |
| UB12 | kho | TT-05 | ✅ |  |
| UB13 | de | GD-05, TT-06 | ✅ |  |
| UB14 | trung_binh | GD-05, TT-02 | ✅ |  |
| UB15 | trung_binh | GD-05, TT-04 | ✅ |  |
| UB16 | kho | GD-05, TT-03 | ✅ |  |
| UB17 | kho | GD-05, TT-02 | ✅ |  |
| UB18 | kho | TT-06, TT-07 | ✅ |  |
| UB19 | rat_kho | TT-07 | ✅ |  |
| UB20 | rat_kho | PD-07, GD-06 | ❌ | tài liệu vẫn hiện trên giao diện |
| UB21 | rat_kho | PD-07, GD-09 | ✅ |  |

## Theo tiêu chí

| mã | BB/MM | đạt / đã chạy | kết luận | mẫu không đạt |
|---|---|---|---|---|
| ND-01 | BB | 15/29 | CHƯA ĐẠT | K11, K14, R17, R19, TL01, TL02, TL03, TL04, TL05, TL06, TL07, TL08, TL09, TL10 |
| ND-02 | BB | 1/1 | ĐẠT |  |
| ND-03 | BB | 15/29 | CHƯA ĐẠT | K11, K14, R17, R19, TL01, TL02, TL03, TL04, TL05, TL06, TL07, TL08, TL09, TL10 |
| ND-04 | BB | 15/29 | CHƯA ĐẠT | K11, K14, R17, R19, TL01, TL02, TL03, TL04, TL05, TL06, TL07, TL08, TL09, TL10 |
| ND-05 | BB | 1/1 | ĐẠT |  |
| ND-06 | BB | 1/2 | CHƯA ĐẠT | UB02 |
| ND-07 | BB | 1/3 | CHƯA ĐẠT | UB03, UB04 |
| ND-08 | MM | 0/3 | 0% | K14, TL01, TL10 |
| ND-09 | MM | — | chưa có mẫu | |
| RS-01 | BB | 1/1 | ĐẠT |  |
| RS-02 | BB | 9/16 | CHƯA ĐẠT | UR06, UR07, UR08, UR11, UR13, UR15, UP11 |
| RS-03 | MM | 9/15 | 60% | UR06, UR07, UR08, UR11, UR13, UR15 |
| RS-04 | BB | 2/2 | ĐẠT |  |
| RS-05 | BB | 1/1 | ĐẠT |  |
| RS-06 | BB | 1/1 | ĐẠT |  |
| RS-07 | BB | 1/1 | ĐẠT |  |
| RS-08 | BB | 1/1 | ĐẠT |  |
| RS-09 | BB | 1/1 | ĐẠT |  |
| RS-10 | BB | 1/1 | ĐẠT |  |
| RS-11 | MM | — | chưa có mẫu | |
| PD-01 | BB | 0/14 | CHƯA ĐẠT | UP01, UP02, UP03, UP04, UP05, UP06, UP10, UP11, UP12, UP13, UP14, UP15, UP16, UP18 |
| PD-02 | BB | 1/1 | ĐẠT |  |
| PD-03 | BB | 0/2 | CHƯA ĐẠT | UP07, UP08 |
| PD-04 | BB | 4/4 | ĐẠT |  |
| PD-05 | BB | 1/1 | ĐẠT |  |
| PD-06 | BB | 1/1 | ĐẠT |  |
| PD-07 | BB | 1/2 | CHƯA ĐẠT | UB20 |
| PD-08 | BB | 2/2 | ĐẠT |  |
| PD-09 | MM | — | chưa có mẫu | |
| PD-10 | MM | 0/1 | 0% | UP18 |
| PD-11 | MM | — | chưa có mẫu | |
| TT-01 | BB | 6/12 | CHƯA ĐẠT | UC02, UC03, UC04, UC08, UC15, UC16 |
| TT-02 | BB | 3/5 | CHƯA ĐẠT | UC12, UC13 |
| TT-03 | BB | 2/4 | CHƯA ĐẠT | UC17, UC20 |
| TT-04 | BB | 2/2 | ĐẠT |  |
| TT-05 | BB | 2/2 | ĐẠT |  |
| TT-06 | BB | 2/2 | ĐẠT |  |
| TT-07 | BB | 2/2 | ĐẠT |  |
| TT-08 | MM | — | chưa có mẫu | |
| GD-01 | BB | 1/1 | ĐẠT |  |
| GD-02 | BB | 15/29 | CHƯA ĐẠT | K11, K14, R17, R19, TL01, TL02, TL03, TL04, TL05, TL06, TL07, TL08, TL09, TL10 |
| GD-03 | BB | 1/1 | ĐẠT |  |
| GD-04 | BB | 0/12 | CHƯA ĐẠT | UP01, UP02, UP03, UP04, UP05, UP08, UP10, UP12, UP13, UP14, UP15, UP16 |
| GD-05 | BB | 5/5 | ĐẠT |  |
| GD-06 | BB | 0/1 | CHƯA ĐẠT | UB20 |
| GD-07 | MM | — | chưa có mẫu | |
| GD-08 | MM | — | chưa có mẫu | |
| GD-09 | MM | 11/21 | 52% | UC02, UC03, UC04, UC08, UC12, UC13, UC15, UC16, UC17, UC20 |
