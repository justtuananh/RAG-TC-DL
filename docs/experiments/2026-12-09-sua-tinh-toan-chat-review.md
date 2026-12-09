# Duyệt độc lập: sửa tính toán trong chat (nhánh `fix/tinh-toan-chat`)

Ngày 2026-12-09. Người duyệt độc lập, không tham gia cài đặt. Không sửa code hay test.

- Phạm vi: `git diff a0c0b1b7..aedf1ff6`, bỏ qua file plan. Code đổi: `query/chat_calc.py`, `query/basic_calc.py`, một câu trong `CLAUDE.md`. Test đổi: `tests/unit/query/test_chat_calc.py`, `tests/unit/query/test_basic_calc.py`, `tests/unit/api/test_chat_stream.py`.
- Đối chiếu với: phần "Chẩn đoán", "Global Constraints" và "Review Focus" của `docs/superpowers/plans/2026-12-09-sua-tinh-toan-chat.md`; hai lỗi gốc (γ = 0,1 %; trung bình = 10,24).
- Cách thử: script trong scratchpad (không commit) chạy trong `qtkd-app:local`, repo mount chỉ đọc, `QTKD_LOAD_DOTENV=0`. `try_calc` dùng registry giả có `approved()`, `pending()` = [] và `compute()` tính hiệu bằng Decimal, có kiểm loại đơn vị. `llm.generator.chat_once` bị thay bằng hàm ném lỗi (để thấy nhánh tất định), hoặc hàm trả JSON giống LLM thật (`unit: null`). `try_basic_calc` chạy với `retrieve` ném lỗi.
- Các biến thể được viết TRƯỚC khi đọc test của nhánh.

## Kết luận

**Không chấp nhận.** Hai câu gốc của khách đều ra đúng: γ = 0,1 % (không gọi LLM), trung bình = 10,24. Tuy vậy có 27/84 biến thể ra số sai mà không báo gì. Lỗi nặng nhất là ở `basic_calc._mean`: câu nào có chữ "trung bình" và một dãy số cũng bị trả về một số trung bình, kể cả câu không hỏi tính, và câu trả lời đó chặn luôn RAG.

| Nhóm | Đạt | Sai số (im lặng) | Hỏi lại / từ chối / rơi về hành vi cũ | Tổng |
|---|---|---|---|---|
| Lỗi 1: ký hiệu Hy Lạp (`try_calc`) | 19 | 6 | 11 | 36 |
| Lỗi 2: trung bình (`try_basic_calc`) | 21 | 21 | 6 | 48 |
| **Tổng** | **40** | **27** | **17** | **84** |

## Phát hiện theo mức nghiêm trọng

### Cao

**C1. `_mean` chặn cả câu không hỏi tính.** `query/basic_calc.py:159`, `:173-192`, `:214`.
`_mean` chạy khi gặp chữ `trung binh|binh quan` và đúng một dãy số. Nó không cần câu có ý định tính. Nó cũng không kiểm tra "trung bình" có phải là đại lượng được hỏi hay không. `basic_calc` lại chạy trước mọi nhánh khác của chat, chỉ sau FAQ (`api/services/chat_stream.py:447`), nên câu trả lời "Trung bình cộng … **x**" thay luôn RAG.
Ví dụ: "Sai số trung bình cho phép tại 20, 40, 60 % thang đo là bao nhiêu?" → **40 %**. "Áp kế cấp chính xác trung bình 1, 1,5 và 2,5 dùng chuẩn nào?" → **1,6667**. "Giá trị trung bình x̄ trong công thức (3), mục 6.2 và 6.3, nghĩa là gì?" → **6,25**. "Độ lệch chuẩn σ của 10.2, 10.3, 10.4 so với trung bình" → **10,3**. "Chênh lệch giữa giá trị trung bình 10,24 và 10,4" → **10,32** (đúng là 0,16).
Có 10 biến thể thuộc lỗi này (B2-39 … B2-48).

**C2. Dấu trừ Unicode (− U+2212, – U+2013) bị bỏ. Số âm thành số dương, hoặc mất luôn một giá trị.**
- `query/basic_calc.py:16` (`_NUM = [+-]?NUMBER`): "Trung bình cộng của −1,5; −2,5 và 1" → **1,75** từ 2 giá trị (2,5; 1). Đúng là −1. `NUMBER` có lookbehind `(?<![\d.,])`, nên chuỗi "−1,5" không khớp được như một giá trị: dấu "−" không nằm trong `[+-]`, rồi "1,5" bị mất khỏi dãy.
- `query/chat_calc.py:40` (`_NUMBER` chỉ nhận `-` ASCII) cộng với `_verbatim` (`:148-158`, lật dấu khi chỉ có số dương trong câu): "Tính γ khi δmax = −0,15 % và δmin = −0,35 %". LLM trích đúng "-0.15"/"-0.35", nhưng `_verbatim` đổi chúng thành 0,15/0,35, nên kết quả là **γ = −0,2 %**. Đúng là 0,2 %.
  Logic lật dấu có từ trước nhánh này. Trên `a0c0b1b7` cùng câu trả `None` (công thức γ không được chọn). Nhánh mở đường cho lỗi qua hai việc: nhận ký hiệu Hy Lạp, và mặc định đơn vị `%`. Ở công thức của khách, dấu "−" kiểu Word/MathType rất hay gặp.

**C3. Vế phải là khoảng hay biểu thức nhưng chỉ số đầu được đọc.**
- `query/chat_calc.py:185-188` (`_ASSIGN`): lookahead chỉ chặn `/ ^ × * ± + -` ASCII. Thiếu `–` (en dash), `−` (U+2212), `÷` (cách người Việt hay viết khoảng, "20 ÷ 25 °C") và `~`. "Cho δmax = 0,2 – 0,3; δmin = 0,1. Tính γ" → **0,1 %**, tính với δmax = 0,2 mà không hỏi. `÷` và `−` cũng cho kết quả như vậy. Đây là mục "en dash không bị chặn" đã hoãn: **có ra số sai**.
- `query/basic_calc.py:169-170` (`_MEAN_ITEM`/`_MEAN_LIST`) không có bộ chặn nào kiểu như trong `_ASSIGN`. "Trung bình của 10,5 ± 0,1; 10,6 ± 0,1" → **5,35** (lấy 0,1 và 10,6). "5, 7, 1/2" → **4,3333**. "5, 7, 2^3" → **4,6667**. "dải 5 – 10 bar và 6, 7, 8" → **7,75 bar** (tính cả số 10).

### Trung bình

**T1. `_DOCUMENT_CODE` xoá số liệu đầu dãy.** `query/basic_calc.py:162-165`, nhánh đầu `(?:\d+\.\d+|\d{4,})\s*:\s*\d{4}\b`. Nhánh này không cần tên loại văn bản đứng trước. Vì vậy "Năm 2023: 1000, 1200, 1100", "Lần 1.5: 1000, …" và "Mẫu 1234: 1000, …" đều mất số 1000 và ra **1150**; đúng là 1100. Đây là mục "Năm 2023 / Lần 1.5" đã hoãn: **có ra số sai**. Trường hợp "Lần 2: …" thì đúng.

**T2. Một khoá biến được gán hai lần thì lấy lần cuối, không hỏi lại.** `query/chat_calc.py:197-206`. "Cho lần 1: δmax=0.2; lần 2: δmax=0.3; δmin=0.1. Tính γ" → **0,2 %**.

**T3. Dãy số trộn hai cách viết dấu chấm.** `query/numbers.py` (quy ước có sẵn: `d.ddd` là phân cách nghìn) áp vào `_mean` mà không kiểm tra dãy có nhất quán không. "Trung bình của 10.25, 10.300, 10.4" → **3440,2167**. "Trung bình của 20.125, 20.250, 20.375 °C" → **20250 °C**. Đọc như vậy đúng với Global Constraints, nhưng câu gốc của khách lại dùng dấu chấm thập phân ("10.2"). Với nhiệt độ thì 20.125 gần như chắc chắn là 20,125. Ít nhất dãy trộn cách viết phải bị từ chối.

**T4. Không đối chiếu số lần đo người dùng nêu với số giá trị.** "Trung bình của 3 lần đo, mỗi lần 10, 20 s" → **15 s** (2 giá trị). Mức thấp, nhưng tính là trượt.

### Thấp

**L1. Đơn vị của một số áp cho cả dãy.** `query/basic_calc.py:181-184`. "Trung bình của 10 bar, 20, 30" → 20 bar. Con số không sai, nhưng hệ thống đã gán bar cho các số không ghi đơn vị. Điều này đi ngược tinh thần ràng buộc "không đoán đơn vị cho đại lượng có thứ nguyên" (mục đã hoãn "10 bar, 20"). **Không ra số sai.**

**L2. Gộp chữ hoa và chữ thường (Δ/δ) rồi mặc định `%`.** `query/chat_calc.py:75-78` (`_fold` hạ chữ thường trước khi đổi chữ Hy Lạp sang tên). "Cho Δmax=0.2; Δmin=0.1. Tính γ" → 0,1 %. Trong đo lường, Δ thường là sai số tuyệt đối (có thứ nguyên), δ là sai số tương đối (%). Hành vi này đúng thiết kế của Task 1 (khoá biến không phân biệt hoa thường), nhưng việc mặc định `%` có thể gán sai đơn vị. Không tính là sai số.

**L3. Chuỗi câu sửa (`_extract_lines`) giờ hỏi lại thay vì trả `None`.** `query/chat_calc.py:488`, `:573`. Hỏi lại là chấp nhận được, không ra số sai (mục đã hoãn). Thêm một điểm: nhánh chuỗi sửa không dùng `_assigned`. Câu sửa cho câu ký hiệu Hy Lạp vì thế vẫn phụ thuộc LLM: LLM lỗi thì `None`, chat trả `CALCULATION_GUIDE`.

**L4. `compute()` ném lỗi khác `Invalid` khi đã đủ biến thì chat hỏi lại cả hai biến.** `query/chat_calc.py:573`. Ví dụ: công thức hết hiệu lực trong lúc chat. Khi mọi biến đã được gán tất định thì `llm = {}`, nên điều kiện `cands[0]["id"] not in llm` đúng, và chat hỏi lại cả hai số dù người dùng đã đưa đủ. Phát hiện này rút ra từ đọc mã, chưa chạy thử. Không ra số sai.

### Đối chiếu Global Constraints và Review Focus

| Mục | Kết quả |
|---|---|
| Chỉ sửa `chat_calc.py`, `basic_calc.py`, test, một câu `CLAUDE.md` | Đạt (diff đúng phạm vi). |
| Nháp không bao giờ thực thi | Đạt (chỉ dùng `approved()`; `pending()` chỉ để báo). |
| Số NGUYÊN VĂN, giữ dấu âm | **Trượt** với dấu trừ Unicode (C2). |
| Không đoán đơn vị cho đại lượng có thứ nguyên | Đạt trong `chat_calc` (RF3 hỏi lại). Lệch tinh thần trong `_mean` (L1). |
| Tiếng Việt, dấu phẩy thập phân | Đạt. |
| RF1 "δ max", "δ_max", NBSP, U+3000 | Đạt. |
| RF2 số hiệu tài liệu, "5 lần đo" | Đạt cho QTKĐ/TCVN/ĐLVN/ISO có và không có `:năm`. **Trượt** khi "Năm/Lần/Mẫu dddd:" đứng trước dãy (T1). |
| RF3 "Pcd = 40, Pm = 42" | Đạt: hỏi lại (khi LLM trả `unit: null`). Khi LLM bị cấm thì `None`, chat trả hướng dẫn. |
| RF4 "σ=0.2; τ=0.1. Tính γ" | Đạt (không chọn γ). |
| RF5 "10 bar, 1 MPa" | Đạt (từ chối tất định). |

## Bảng biến thể

Ký hiệu: **Đạt** = đúng số hoặc đúng hành vi; **SAI** = ra số sai mà không báo; **Hỏi/TC** = hỏi lại, từ chối, hoặc trả `None` rồi rơi về hành vi cũ (hướng dẫn hoặc LLM).

### Lỗi 1: `try_calc` với công thức γ = δmax − δmin (đơn vị %)

"LLM cấm" nghĩa là `chat_once` ném lỗi. "LLM thật" nghĩa là `chat_once` trả JSON đúng số với `unit: null`.

| # | Câu | Kỳ vọng | Thực tế | KQ |
|---|---|---|---|---|
| B1-1 | `Cho δ_max = 0,2; δ_min = 0,1. Tính γ` | 0,1 % | 0,1 %, không gọi LLM | Đạt |
| B1-2 | `Cho δ max = 0,2 %, δ min = 0,1 %. Tính γ` | 0,1 % | 0,1 % | Đạt |
| B1-3 | `δ max = 0,2` viết bằng NBSP | 0,1 % | 0,1 % | Đạt |
| B1-4 | `δ max = 0,2` có dấu cách toàn khổ U+3000 | 0,1 % | 0,1 % | Đạt |
| B1-5 | `Cho δmin=0,1; δmax=0,2. Tính γ` | 0,1 % | 0,1 % | Đạt |
| B1-6 | `Tính γ khi δmax = -0,1 và δmin = -0,3` | 0,2 % | 0,2 % | Đạt |
| B1-7 | `Tính γ khi δmax = −0,1 và δmin = −0,3` (U+2212), LLM cấm | 0,2 % hoặc hỏi lại | `None` → hướng dẫn | Hỏi/TC |
| B1-8 | như B1-7, LLM thật trả "-0.1"/"-0.3" | 0,2 % | **−0,2 %** (δmax=0,1; δmin=0,3) | **SAI** |
| B1-9 | `Tính γ khi δmax = −0,15 % và δmin = −0,35 %`, LLM thật | 0,2 % | **−0,2 %** | **SAI** |
| B1-10 | `Theo QTKĐ 1.042:2015, cho δmax = 0,25 %; δmin = 0,05 %. Tính độ lặp lại γ` | 0,2 % | 0,2 % | Đạt |
| B1-11 | `Cho Δmax=0.2; Δmin=0.1. Tính γ` | 0,1 % (rủi ro L2) | 0,1 % | Đạt |
| B1-12 | `Cho ΔMAX=0.2; ΔMIN=0.1. Tính γ` | 0,1 % (rủi ro L2) | 0,1 % | Đạt |
| B1-13 | `Cho δmax = 0,2 – 0,3; δmin = 0,1. Tính γ` | hỏi lại hoặc từ chối | **0,1 %** (δmax=0,2) | **SAI** |
| B1-14 | `Cho δmax = 0,2 ÷ 0,3; δmin = 0,1. Tính γ` | hỏi lại hoặc từ chối | **0,1 %** | **SAI** |
| B1-15 | `Cho δmax = 0,2 − 0,05; δmin = 0,1. Tính γ` | hỏi lại hoặc từ chối | **0,1 %** | **SAI** |
| B1-16 | `Cho δmax = 0,2 mm; δmin = 0,1 mm. Tính γ` | từ chối | "Không tính được… đơn vị" | Hỏi/TC |
| B1-17 | `Cho δmax = 0,2 bar; δmin = 0,1 bar. Tính γ` | từ chối | "Không tính được… đơn vị" | Hỏi/TC |
| B1-18 | `Cho δmax: 0,2; δmin: 0,1. Tính γ` | 0,1 % | 0,1 % | Đạt |
| B1-19 | `Cho δmax＝0,2; δmin＝0,1. Tính γ` (dấu = toàn khổ), LLM cấm | 0,1 % hoặc hỏi lại | `None` → hướng dẫn | Hỏi/TC |
| B1-20 | `Cho δmax=0.2. Tính γ` | hỏi δmin | `None` (không chọn được công thức) → hướng dẫn | Hỏi/TC |
| B1-21 | `Cho σ=0.2; τ=0.1. Tính γ` | không chọn γ | `None` | Đạt |
| B1-22 | `Cho δmax=1.500; δmin=1.400. Tính γ` | 100 % theo quy ước `1.400` | 100 % | Đạt (quy ước) |
| B1-23 | `Cho δmax = 0.200; δmin = 0.100. Tính γ` | 0,1 % | 0,1 % | Đạt |
| B1-24 | `Cho δmax = 0,2 x 10; δmin = 0,1. Tính γ`, LLM cấm | không lấy 0,2 | `None` | Hỏi/TC |
| B1-25 | `Cho δmax = 2/3; δmin = 0,1. Tính γ`, LLM cấm | không lấy 2 | `None` | Hỏi/TC |
| B1-26 | `γ là gì? δmax=0.2, δmin=0.1` | không tính (hỏi khái niệm) | `None` | Đạt |
| B1-27 | `Tính γ khi sai số lớn nhất là 0,2 và sai số nhỏ nhất là 0,1`, LLM thật | 0,1 % | 0,1 % | Đạt |
| B1-28 | `Cho lần 1: δmax=0.2; lần 2: δmax=0.3; δmin=0.1. Tính γ` | hỏi lại (hai giá trị δmax) | **0,2 %** (lấy 0,3) | **SAI** |
| B1-29 | `Cho δmax 1 = 0,2; δmin = 0,1. Tính γ`, LLM cấm | hỏi lại hoặc `None` | `None` | Hỏi/TC |
| B1-30 | `Cho δmax=0.2; δmin=?. Tính γ`, LLM trả `{}` | hỏi δmin | hỏi lại | Hỏi/TC |
| B1-31 | `Kết quả đo: δmax = 0,2; δmin = 0,1. Tính γ` | 0,1 % | 0,1 % | Đạt |
| B1-32 | Lượt trước là câu gốc, lượt này `Sai rồi, δmax = 0,3`, LLM thật | 0,2 % | 0,2 % (LLM cấm → `None`) | Đạt |
| B1-33 | `Tính sai số áp suất mở van khi Pcd = 40, Pm = 42` (biến Pa), LLM thật | hỏi lại | hỏi lại | Hỏi/TC |
| B1-34 | `… Pcd = 40 bar, Pm = 42` | hỏi lại Pm | hỏi lại | Hỏi/TC |
| B1-35 | `… P cd = 40 bar, P m = 42 bar` | 5 % | 5 % | Đạt |
| B1-36 | Câu gốc, kho có cả công thức van và công thức γ | 0,1 % | 0,1 % | Đạt |

### Lỗi 2: `try_basic_calc` (trung bình)

| # | Câu | Kỳ vọng | Thực tế | KQ |
|---|---|---|---|---|
| B2-1 | Câu gốc của khách | 10,24 | 10,24 | Đạt |
| B2-2 | `Nhiệt độ trung bình của 10,2; 10,3; 10,4; 10,2; 10,1 °C là bao nhiêu?` | 10,24 °C | 10,24 °C | Đạt |
| B2-3 | `… 10,2 °C; 10,3 °C; 10,4 °C …` | 10,3 °C | 10,3 °C | Đạt |
| B2-4 | `Giá trị trung bình: 10,2, 10,3, 10,4` | 10,3 | 10,3 | Đạt |
| B2-5 | `Trung bình cộng của -1,5; -2,5 và 1` | −1 | −1 | Đạt |
| B2-6 | `Trung bình cộng của −1,5; −2,5 và 1` (U+2212) | −1 | **1,75** | **SAI** |
| B2-7 | `Trung bình cộng của –1,5; –2,5 và 1` (en dash) | −1 hoặc từ chối | **1,75** | **SAI** |
| B2-8 | `Theo ĐLVN 255:2015, 5 lần đo được 20.1, …, 20.5. Giá trị trung bình?` | 20,3 | 20,3 | Đạt |
| B2-9 | `Theo TCVN 6165, giá trị trung bình của 3 lần đo: 1,1; 1,2; 1,3` | 1,2 | 1,2 | Đạt |
| B2-10 | `Theo ISO/IEC 17025:2017 tính trung bình 4, 5, 6` | 5 | 5 | Đạt |
| B2-11 | `Theo quy trình 1.021, nhiệt độ trung bình của 10.2, 10.3, 10.4 …` | 10,3 | 10,3 | Đạt |
| B2-12 | `QTKĐ số 1.021:2014: giá trị trung bình của 10.2, 10.3, 10.4?` | 10,3 | 10,3 | Đạt |
| B2-13 | `Năm 2023: 1000, 1200, 1100. Trung bình là bao nhiêu?` | 1100 | **1150** | **SAI** |
| B2-14 | `Lần 1.5: 1000, 1200, 1100. Trung bình là bao nhiêu?` | 1100 | **1150** | **SAI** |
| B2-15 | `Lần 2: 1000, 1200, 1100. …` | 1100 | 1100 | Đạt |
| B2-16 | `Mẫu 1234: 1000, 1200, 1100. …` | 1100 | **1150** | **SAI** |
| B2-17 | `Trung bình của 10 bar, 20, 30` | 20 (rủi ro L1) | 20 bar | Đạt |
| B2-18 | `Trung bình của 10, 20, 30 bar` | 20 bar | 20 bar | Đạt |
| B2-19 | `Trung bình của 10 bar, 1 MPa` | từ chối | "không cùng đơn vị" | Hỏi/TC |
| B2-20 | `Trung bình của 10 bar, 20 kPa, 30 bar` | từ chối | "không cùng đơn vị" | Hỏi/TC |
| B2-21 | `Áp suất trung bình khi đo từ 5 đến 10 bar, các lần đo 6, 7, 8 bar` | 7 bar | 7 bar | Đạt |
| B2-22 | `Trung bình của dải 5 – 10 bar và 6, 7, 8` | từ chối hoặc 7 | **7,75 bar** | **SAI** |
| B2-23 | `Nhiệt độ môi trường 20 ± 2 °C, giá trị trung bình của 10.1, 10.2, 10.3?` | 10,2 | 10,2 | Đạt |
| B2-24 | `Ở nhiệt độ 20 °C, 3 lần đo 10.1, 10.2, 10.3, trung bình là bao nhiêu?` | 10,2 | `None` (hai "dãy") → LLM | Hỏi/TC |
| B2-25 | `Trung bình của 1 400, 1 500 và 1 600 bar` | 1500 bar | 1500 bar | Đạt |
| B2-26 | `Trung bình của 1.400; 1.500; 1.600` | 1500 | 1500 | Đạt |
| B2-27 | `Trung bình của 20.125, 20.250, 20.375 °C` | 20,25 °C hoặc hỏi lại | **20250 °C** | **SAI** |
| B2-28 | `Trung bình của 10.25, 10.300, 10.4` | từ chối (trộn cách viết) | **3440,2167** | **SAI** |
| B2-29 | `Trung bình của 1, 2, …, 20` (20 số) | 10,5 | 10,5 | Đạt |
| B2-30 | `Trung bình của 0,1 0,2 0,3` | 0,2 hoặc `None` | `None` | Hỏi/TC |
| B2-31 | `Trung bình của 10.2,10.3,10.4` | 10,3 hoặc `None` | `None` | Hỏi/TC |
| B2-32 | `Lần 1: 10.2, lần 2: 10.3, lần 3: 10.4. Trung bình?` | 10,3 hoặc `None` | `None` | Hỏi/TC |
| B2-33 | `Bình quân 3 lần đo 99,8 % và 100,2 % và 100,0 %` | 100 % | 100 % | Đạt |
| B2-34 | `TRUNG BÌNH CỦA 5, 7` | 6 | 6 | Đạt |
| B2-35 | `Trung bình của 5, 7, 1/2` | từ chối hoặc `None` | **4,3333** | **SAI** |
| B2-36 | `Trung bình của 5, 7, 2^3` | từ chối hoặc `None` | **4,6667** | **SAI** |
| B2-37 | `Trung bình của 10,5 ± 0,1; 10,6 ± 0,1` | 10,55 hoặc từ chối | **5,35** | **SAI** |
| B2-38 | `Trung bình của 3 lần đo, mỗi lần 10, 20 s` | hỏi lại (3 lần, 2 số) | **15 s** | **SAI** (nhẹ) |
| B2-39 | `Theo QTKĐ 1.021, ở các điểm 0, 50, 100 °C thì sai số trung bình cho phép là bao nhiêu?` | `None` (để RAG) | **50 °C** | **SAI** |
| B2-40 | `Nhiệt độ trung bình ngày của các tháng 1, 2, 3 được ghi ở mục nào?` | `None` | **2** | **SAI** |
| B2-41 | `Sai số trung bình cho phép tại 20, 40, 60 % thang đo là bao nhiêu?` | `None` | **40 %** | **SAI** |
| B2-42 | `Áp kế cấp chính xác trung bình 1, 1,5 và 2,5 dùng chuẩn nào?` | `None` | **1,6667** | **SAI** |
| B2-43 | `Cách tính giá trị trung bình theo QTKĐ 1.021 với 5 lần đo là gì?` | `None` | `None` | Đạt |
| B2-44 | `Độ lệch chuẩn σ của 10.2, 10.3, 10.4 so với trung bình là bao nhiêu?` | `None` (hỏi σ) | **10,3** | **SAI** |
| B2-45 | `Giá trị trung bình x̄ trong công thức (3), mục 6.2 và 6.3, nghĩa là gì?` | `None` | **6,25** | **SAI** |
| B2-46 | `Kiểm tra tại các điểm 20 %, 50 % và 80 % thang đo, lấy giá trị trung bình của 3 lần đo phải không?` | `None` | **50 %** | **SAI** |
| B2-47 | `Chênh lệch giữa giá trị trung bình 10,24 và 10,4 là bao nhiêu?` | 0,16 hoặc `None` | **10,32** | **SAI** |
| B2-48 | `Δ trung bình của các điểm 1, 2, 3?` | `None` (1, 2, 3 là tên điểm) | **2** | **SAI** |

## Mục đã hoãn ở lượt duyệt từng task

| Mục | Ra số sai? |
|---|---|
| "Năm 2023: 1000, 1200" / "Lần 1.5: 1000, 1200" mất số đầu | **Có** (B2-13, B2-14, B2-16; xem T1). |
| En dash "5 – 10" không bị `_assigned` chặn | **Có** (B1-13; tương tự với `÷` và `−` ở B1-14, B1-15; xem C3). |
| "10 bar, 20" bị coi cả dãy là bar | Không. Con số đúng, chỉ đơn vị bị gán (L1). |
| Chuỗi câu sửa giờ hỏi lại thay vì `None` | Không (L3). |

## Cổng (chạy lại độc lập)

- `ruff check --no-cache` trên `LINT_PATHS` (ruff 0.17.6): `All checks passed!`
- `ruff format --check --no-cache` trên `LINT_PATHS`: `267 files already formatted`.
- `python -m pytest -p no:cacheprovider -rA -m unit tests/unit`: **1539 PASSED, 3 FAILED, 0 ERROR**. Bốn dòng `ERROR` trong output là log được bắt lại, không phải test lỗi. Ba test FAILED:
  - `tests/unit/ingestion/test_corpus_ingest_gate.py::test_legacy_formats_converted_by_spike_a[G01]`
  - `tests/unit/ingestion/test_corpus_ingest_gate.py::test_legacy_formats_converted_by_spike_a[G02]`
  - `tests/unit/intent_training/test_intent_training.py::test_smoothed_loss_ignores_padded_option_slots`

  Đã chạy lại ba test này trên bản `git archive a0c0b1b7`: cả ba cũng FAILED. Đây đúng là ba lỗi môi trường đã biết (mount chỉ đọc; thiếu torch), không có lỗi nào mới.

## Test đề xuất cho các biến thể trượt

Mỗi test dưới đây trả về task sở hữu code (Task 3 cho `basic_calc`, Task 1 và 2 cho `chat_calc`).

```python
# tests/unit/query/test_basic_calc.py  (Task 3)
@pytest.mark.parametrize("q, expected", [
    ("Trung bình cộng của −1,5; −2,5 và 1", "**-1**"),            # B2-6, U+2212
    ("Năm 2023: 1000, 1200, 1100. Trung bình là bao nhiêu?", "**1100**"),   # B2-13
    ("Lần 1.5: 1000, 1200, 1100. Trung bình là bao nhiêu?", "**1100**"),    # B2-14
    ("Mẫu 1234: 1000, 1200, 1100. Trung bình là bao nhiêu?", "**1100**"),   # B2-16
])
def test_mean_keeps_every_value(q, expected):
    assert expected in try_basic_calc(q, lambda q: [])[0]


@pytest.mark.parametrize("q, wrong", [
    ("Trung bình cộng của –1,5; –2,5 và 1", "**1,75**"),           # B2-7: −1 hoặc từ chối
    ("Trung bình của dải 5 – 10 bar và 6, 7, 8", "**7,75 bar**"),  # B2-22
    ("Trung bình của 20.125, 20.250, 20.375 °C", "20250"),         # B2-27: 20,25 °C hoặc hỏi lại
    ("Trung bình của 10.25, 10.300, 10.4", "3440"),                # B2-28: từ chối
    ("Trung bình của 5, 7, 1/2", "4,3333"),                        # B2-35
    ("Trung bình của 5, 7, 2^3", "4,6667"),                        # B2-36
    ("Trung bình của 10,5 ± 0,1; 10,6 ± 0,1", "5,35"),             # B2-37: 10,55 hoặc từ chối
    ("Trung bình của 3 lần đo, mỗi lần 10, 20 s", "**15 s**"),     # B2-38: hỏi lại
    ("Chênh lệch giữa giá trị trung bình 10,24 và 10,4 là bao nhiêu?", "10,32"),  # B2-47: 0,16 hoặc None
])
def test_mean_never_gives_a_silently_wrong_number(q, wrong):
    out = try_basic_calc(q, lambda q: [])
    assert out is None or wrong not in out[0]


@pytest.mark.parametrize("q", [
    "Theo QTKĐ 1.021, ở các điểm 0, 50, 100 °C thì sai số trung bình cho phép là bao nhiêu?",  # B2-39
    "Nhiệt độ trung bình ngày của các tháng 1, 2, 3 được ghi ở mục nào?",                      # B2-40
    "Sai số trung bình cho phép tại 20, 40, 60 % thang đo là bao nhiêu?",                      # B2-41
    "Áp kế cấp chính xác trung bình 1, 1,5 và 2,5 dùng chuẩn nào?",                            # B2-42
    "Độ lệch chuẩn σ của 10.2, 10.3, 10.4 so với trung bình là bao nhiêu?",                    # B2-44
    "Giá trị trung bình x̄ trong công thức (3), mục 6.2 và 6.3, nghĩa là gì?",                  # B2-45
    "Kiểm tra tại các điểm 20 %, 50 % và 80 % thang đo, lấy giá trị trung bình của 3 lần đo phải không?",  # B2-46
    "Δ trung bình của các điểm 1, 2, 3?",                                                      # B2-48
])
def test_non_mean_questions_are_left_to_rag(q):
    assert try_basic_calc(q, lambda q: []) is None
```

```python
# tests/unit/query/test_chat_calc.py  (Task 1/2; GammaRegistry + _gamma() như file hiện có)
@pytest.mark.parametrize("q", [
    "Cho δmax = 0,2 – 0,3; δmin = 0,1. Tính γ",   # B1-13
    "Cho δmax = 0,2 ÷ 0,3; δmin = 0,1. Tính γ",   # B1-14
    "Cho δmax = 0,2 − 0,05; δmin = 0,1. Tính γ",  # B1-15
    "Cho lần 1: δmax=0.2; lần 2: δmax=0.3; δmin=0.1. Tính γ",  # B1-28
])
def test_range_expression_or_repeated_symbol_is_not_computed(monkeypatch, q):
    monkeypatch.setattr(generator, "chat_once", lambda *a, **k: (_ for _ in ()).throw(RuntimeError()))
    out = chat_calc.try_calc(q, registry=GammaRegistry([_gamma()]))
    assert out is None or out.kind != "answer"   # hỏi lại hoặc rơi về hướng dẫn, không tính với 0,2/0,3


@pytest.mark.parametrize("q, llm", [
    ("Tính γ khi δmax = −0,1 và δmin = −0,3", ("-0.1", "-0.3")),         # B1-8
    ("Tính γ khi δmax = −0,15 % và δmin = −0,35 %", ("-0.15", "-0.35")),  # B1-9
])
def test_unicode_minus_keeps_the_sign(monkeypatch, q, llm):
    raw = json.dumps({"F1": {"delta_max": {"value": llm[0], "unit": None},
                             "delta_min": {"value": llm[1], "unit": None}}})
    monkeypatch.setattr(generator, "chat_once", lambda *a, **k: raw)
    out = chat_calc.try_calc(q, registry=GammaRegistry([_gamma()]))
    assert out is None or out.kind != "answer" or "-0,2 %" not in out.summary  # đúng là 0,2 %
```

Gợi ý hướng sửa, để task sở hữu tự quyết:
- Coi `−` (U+2212) và `–` đứng ngay trước số như dấu trừ ở cả `query/numbers.py`, `basic_calc._NUM` và `chat_calc._NUMBER`.
- Thêm `–`, `−`, `÷`, `~` vào lookahead của `_ASSIGN`, và dùng cùng bộ chặn đó cho từng mục của `_MEAN_LIST`. Mục nào có toán tử hoặc `±` ngay trước hay sau thì từ chối cả dãy.
- `_DOCUMENT_CODE`: chỉ bỏ nhánh `mã:năm` khi mã có dạng `d.ddd` thật (`\d\.\d{3}`), hoặc khi có tên loại văn bản đứng trước.
- `_mean`: chỉ chạy khi câu có ý định tính (`tính`, `bằng bao nhiêu`, `là bao nhiêu`) và "trung bình" là đại lượng được hỏi (không đứng trong "sai số trung bình cho phép", "cấp chính xác trung bình", "độ lệch … so với trung bình"). Từ chối dãy trộn cách viết dấu chấm, và từ chối khi "N lần đo" khác số giá trị.
- `_assigned`: một khoá gặp hai lần với hai giá trị khác nhau thì bỏ khoá đó để hỏi lại.
