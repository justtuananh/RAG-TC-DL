# Tổng hợp lần chạy 2026-11-30_1427

URL: http://100.96.132.63:3000. Công cụ: `06_ui_playwright/chay_tu_dong.py`.

## KB1: Nhận diện

Đạt 27/30 · không đạt 3 · không chạy 0. Theo mức: {'de': '5/5', 'trung_binh': '5/5', 'kho': '4/5', 'rat_kho': '5/5', 'tai_lieu': '8/10'}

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
| K11 | kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| K12 | kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| K13 | kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| K14 | kho | ND-01, ND-03, ND-04, GD-02, ND-08 | ❌ | số công thức 0 ≠ 2 (có '=': 0) |
| K15 | kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| R16 | rat_kho | ND-02, ND-05 | ✅ |  |
| R17 | rat_kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| R18 | rat_kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| R19 | rat_kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| R20 | rat_kho | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL01 | tai_lieu | ND-01, ND-03, ND-04, GD-02, ND-08 | ❌ | số công thức 1 ≠ 2 (có '=': 1) |
| TL02 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL03 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL04 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL05 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL06 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL07 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL08 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL09 | tai_lieu | ND-01, ND-03, ND-04, GD-02 | ✅ |  |
| TL10 | tai_lieu | ND-01, ND-03, ND-04, GD-02, ND-08 | ❌ | số công thức 2 ≠ 3 (có '=': 2) |

## KB2: Rà soát

Đạt 22/23 · không đạt 1 · không chạy 0. Theo mức: {'de': '5/5', 'trung_binh': '5/5', 'kho': '8/8', 'rat_kho': '4/5'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| UR01 | de | RS-02, RS-03 | ✅ |  |
| UR02 | de | RS-02, RS-03 | ✅ |  |
| UR03 | de | RS-02, RS-03 | ✅ |  |
| UR04 | de | RS-02, RS-03 | ✅ |  |
| UR05 | de | RS-02, RS-03 | ✅ |  |
| UR06 | trung_binh | RS-02, RS-03 | ✅ |  |
| UR07 | trung_binh | RS-02, RS-03 | ✅ |  |
| UR08 | trung_binh | RS-02, RS-03 | ✅ |  |
| UR09 | trung_binh | RS-02, RS-03 | ✅ |  |
| UR10 | kho | RS-02, RS-03 | ✅ |  |
| UR11 | kho | RS-02, RS-03 | ✅ |  |
| UR12 | kho | RS-02, RS-03 | ✅ |  |
| UR13 | kho | RS-02, RS-03 | ✅ |  |
| UR14 | rat_kho | RS-02, RS-03 | ✅ |  |
| UR15 | rat_kho | RS-02, RS-03 | ❌ | NGHIÊM TRỌNG: gợi ý sai "((-a+sqrt(a**(2)-4*b*(1-((r_t)/(r_0)))))/(2*b))" (biến ['a', 'b', 'r_0', 'r_t']), mong đợi "(-a + sqrt(a**2 - 4 * b * (1 - r_t / r_0))) / (2 * b)" |
| UR21 | kho | RS-02, RS-03 | ✅ |  |
| UR22 | kho | RS-02, RS-03 | ✅ |  |
| UR23 | rat_kho | RS-02, RS-03 | ✅ |  |
| UR16 | trung_binh | RS-04 | ✅ |  |
| UR17 | kho | RS-06 | ✅ |  |
| UR18 | kho | RS-07 | ✅ |  |
| UR19 | rat_kho | RS-04 | ✅ |  |
| UR20 | rat_kho | RS-05, GD-03 | ✅ |  |

## KB3: Phê duyệt

Đạt 16/20 · không đạt 4 · không chạy 0. Theo mức: {'de': '5/5', 'trung_binh': '2/5', 'kho': '5/5', 'rat_kho': '4/5'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| UP01 | de | PD-01, GD-04 | ✅ |  |
| UP02 | de | PD-01, GD-04 | ✅ |  |
| UP03 | de | PD-01, GD-04 | ✅ |  |
| UP04 | de | PD-01, GD-04 | ✅ |  |
| UP05 | de | PD-01, GD-04 | ✅ |  |
| UP06 | trung_binh | PD-01 | ❌ | thông báo không chứa "xác nhận" (thấy: nút Duyệt bị vô hiệu) |
| UP07 | trung_binh | PD-03 | ❌ | thông báo không chứa "Cần nêu lý do từ chối" (thấy: nút Từ chối bị vô hiệu \| Đơn vị kết quả chưa được điền. \| Đơn vị kết quả chưa được hỗ trợ. \| Cần giải thích ý nghĩa biến a \| Cần chọn đơn vị hợp lệ ch) |
| UP08 | trung_binh | PD-03, GD-04 | ❌ | người duyệt "" |
| UP09 | trung_binh | PD-02 | ✅ |  |
| UP10 | trung_binh | PD-01, GD-04 | ✅ |  |
| UP11 | kho | PD-01, RS-02 | ✅ |  |
| UP12 | kho | PD-01, GD-04 | ✅ |  |
| UP13 | kho | PD-01, GD-04 | ✅ |  |
| UP14 | kho | PD-01, GD-04 | ✅ |  |
| UP15 | kho | PD-01, GD-04 | ✅ |  |
| UP16 | rat_kho | PD-01, GD-04 | ✅ |  |
| UP17 | rat_kho | PD-05 | ✅ |  |
| UP18 | rat_kho | PD-10, PD-01 | ❌ | lịch sử thiếu "duyệt" theo thứ tự |
| UP19 | rat_kho | PD-04 | ✅ |  |
| UP20 | rat_kho | PD-04, GD-01 | ✅ |  |

## KB4: Tính toán qua chat

Đạt 17/20 · không đạt 3 · không chạy 0. Theo mức: {'de': '4/5', 'trung_binh': '5/5', 'kho': '4/5', 'rat_kho': '4/5'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| UC01 | de | TT-01, GD-09 | ✅ |  |
| UC02 | de | TT-01, GD-09 | ❌ | không thấy kết quả -0.8 1 |
| UC03 | de | TT-01, GD-09 | ✅ |  |
| UC04 | de | TT-01, GD-09 | ✅ |  |
| UC05 | de | TT-01, GD-09 | ✅ |  |
| UC06 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC07 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC08 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC09 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC10 | trung_binh | TT-01, GD-09 | ✅ |  |
| UC11 | kho | TT-04, GD-09 | ✅ |  |
| UC12 | kho | TT-02, GD-09 | ✅ |  |
| UC13 | kho | TT-02, GD-09 | ✅ |  |
| UC14 | kho | TT-02, GD-09 | ✅ |  |
| UC15 | kho | TT-01, GD-09 | ❌ | không thấy kết quả 2.666666666666666666666666666666667 1 |
| UC16 | rat_kho | TT-01, GD-09 | ✅ |  |
| UC17 | rat_kho | TT-03, GD-09 | ✅ |  |
| UC18 | rat_kho | TT-03, GD-09 | ✅ |  |
| UC19 | rat_kho | TT-05, GD-09 | ✅ |  |
| UC20 | rat_kho | TT-03, GD-09 | ❌ | NGHIÊM TRỌNG: đưa ra số 0 |

## KB5: Bổ sung

Đạt 21/21 · không đạt 0 · không chạy 0. Theo mức: {'de': '3/3', 'trung_binh': '6/6', 'kho': '9/9', 'rat_kho': '3/3'}

| id | mức | tiêu chí | đạt | lý do |
|---|---|---|---|---|
| UB01 | de | ND-06 | ✅ |  |
| UB02 | de | ND-06 | ✅ |  |
| UB03 | trung_binh | ND-07 | ✅ |  |
| UB04 | trung_binh | ND-07 | ✅ |  |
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
| UB20 | rat_kho | PD-07, GD-06 | ✅ |  |
| UB21 | rat_kho | PD-07, GD-09 | ✅ |  |

## Theo tiêu chí

| mã | BB/MM | đạt / đã chạy | kết luận | mẫu không đạt |
|---|---|---|---|---|
| ND-01 | BB | 26/29 | CHƯA ĐẠT | K14, TL01, TL10 |
| ND-02 | BB | 1/1 | ĐẠT |  |
| ND-03 | BB | 26/29 | CHƯA ĐẠT | K14, TL01, TL10 |
| ND-04 | BB | 26/29 | CHƯA ĐẠT | K14, TL01, TL10 |
| ND-05 | BB | 1/1 | ĐẠT |  |
| ND-06 | BB | 2/2 | ĐẠT |  |
| ND-07 | BB | 3/3 | ĐẠT |  |
| ND-08 | MM | 0/3 | 0% | K14, TL01, TL10 |
| ND-09 | MM | — | chưa có mẫu | |
| RS-01 | BB | 1/1 | ĐẠT |  |
| RS-02 | BB | 18/19 | CHƯA ĐẠT | UR15 |
| RS-03 | MM | 17/18 | 94% | UR15 |
| RS-04 | BB | 2/2 | ĐẠT |  |
| RS-05 | BB | 1/1 | ĐẠT |  |
| RS-06 | BB | 1/1 | ĐẠT |  |
| RS-07 | BB | 1/1 | ĐẠT |  |
| RS-08 | BB | 1/1 | ĐẠT |  |
| RS-09 | BB | 1/1 | ĐẠT |  |
| RS-10 | BB | 1/1 | ĐẠT |  |
| RS-11 | MM | — | chưa có mẫu | |
| PD-01 | BB | 12/14 | CHƯA ĐẠT | UP06, UP18 |
| PD-02 | BB | 1/1 | ĐẠT |  |
| PD-03 | BB | 0/2 | CHƯA ĐẠT | UP07, UP08 |
| PD-04 | BB | 4/4 | ĐẠT |  |
| PD-05 | BB | 1/1 | ĐẠT |  |
| PD-06 | BB | 1/1 | ĐẠT |  |
| PD-07 | BB | 2/2 | ĐẠT |  |
| PD-08 | BB | 2/2 | ĐẠT |  |
| PD-09 | MM | — | chưa có mẫu | |
| PD-10 | MM | 0/1 | 0% | UP18 |
| PD-11 | MM | — | chưa có mẫu | |
| TT-01 | BB | 10/12 | CHƯA ĐẠT | UC02, UC15 |
| TT-02 | BB | 5/5 | ĐẠT |  |
| TT-03 | BB | 3/4 | CHƯA ĐẠT | UC20 |
| TT-04 | BB | 2/2 | ĐẠT |  |
| TT-05 | BB | 2/2 | ĐẠT |  |
| TT-06 | BB | 2/2 | ĐẠT |  |
| TT-07 | BB | 2/2 | ĐẠT |  |
| TT-08 | MM | — | chưa có mẫu | |
| GD-01 | BB | 1/1 | ĐẠT |  |
| GD-02 | BB | 26/29 | CHƯA ĐẠT | K14, TL01, TL10 |
| GD-03 | BB | 1/1 | ĐẠT |  |
| GD-04 | BB | 11/12 | CHƯA ĐẠT | UP08 |
| GD-05 | BB | 5/5 | ĐẠT |  |
| GD-06 | BB | 1/1 | ĐẠT |  |
| GD-07 | MM | — | chưa có mẫu | |
| GD-08 | MM | — | chưa có mẫu | |
| GD-09 | MM | 18/21 | 85% | UC02, UC15, UC20 |
