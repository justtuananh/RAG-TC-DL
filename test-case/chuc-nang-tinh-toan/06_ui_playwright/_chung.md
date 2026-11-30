# Phần chung cho 4 kịch bản Playwright MCP

Kịch bản dùng các công cụ Playwright MCP: `browser_navigate`, `browser_snapshot`, `browser_click`, `browser_type`, `browser_select_option`, `browser_file_upload`, `browser_evaluate`, `browser_take_screenshot`, `browser_wait_for`.

Mọi phần tử được tìm bằng **nhãn tiếng Việt hoặc aria-label** đọc từ `browser_snapshot`, không dùng toạ độ.

## Input

1. **`inputs/moi_truong.local.json`**: chứa `url` và `tai_khoan.<vai_trò>` = `{ten, mat_khau}`. Vai trò nào để `null` nghĩa là chưa có tài khoản. Mẫu cần vai trò đó ghi `dat: null`, `ly_do_khong_dat: "khong_chay: thiếu tài khoản <vai trò>"`.
2. **File mẫu của chức năng** (`bo_20_mau/0x_.../mau.json`): đọc nguyên file, chạy từng phần tử trong `mau` **theo thứ tự**.

## Output

Mọi kết quả ghi vào `test-case/chuc-nang-tinh-toan/ket_qua/<lần chạy>/`, trong đó `<lần chạy>` là ngày giờ **Việt Nam** lúc bắt đầu, dạng `YYYY-MM-DD_HHMM`. Lấy bằng lệnh `TZ=Asia/Ho_Chi_Minh date +%Y-%m-%d_%H%M` (máy chủ chạy giờ UTC).

- Được giao nhiều kịch bản trong một lệnh (ví dụ KB1 → KB4): dùng **chung một** thư mục, lấy giờ bắt đầu kịch bản đầu tiên.
- Không ghi đè thư mục của lần chạy cũ. Nếu trùng tên, thêm hậu tố `_2`, `_3`.

```
ket_qua/2026-11-30_1130/
  kb1_nhan_dien.json     bản sao mau.json đã điền kết quả
  kb2_ra_soat.json
  kb3_phe_duyet.json
  kb4_tinh_toan.json
  kb5_bo_sung.json
  anh/<id>.png           ảnh chụp khi một bước thất bại
  tong_hop.md            bảng tóm tắt từng kịch bản đã chạy
```

Sao chép file mẫu thành `<lần chạy>/<tên kịch bản>.json`. Với mỗi mẫu, chỉ điền các trường sau, giữ nguyên mọi trường khác:

- `ket_qua_thuc_te`
- `dat` (true/false/null)
- `ly_do_khong_dat`
- `danh_gia` (nếu có)

Thêm vào gốc file:

```json
"lan_chay": {"thoi_diem": "...", "url": "...", "tai_khoan": "...",
             "tong": {"dat": 0, "khong_dat": 0, "khong_chay": 0},
             "theo_muc": {"de": "x/5", "trung_binh": "x/5", "kho": "x/5", "rat_kho": "x/5", "tai_lieu": "x/10 (chỉ KB1)"}}
```

KB5 có 21 mẫu, chia 4 mức không đều; ghi `theo_muc` theo số mẫu thực tế của từng mức.

Cuối mỗi kịch bản, in bảng tóm tắt `id | mức | tiêu chí | đạt | lý do` và **ghi thêm** vào `<lần chạy>/tong_hop.md` dưới tiêu đề `## KBx: <chức năng>`. Tạo file nếu chưa có, không xoá phần của kịch bản khác. Phần của mỗi kịch bản gồm:

1. Bảng từng mẫu, kèm dòng tổng và theo mức.
2. **Bảng theo tiêu chí.** Mỗi mẫu có trường `tieu_chi` (mã trong `TIEU_CHI.md`). Gom các mẫu theo mã:
   `mã | BB/MM | số mẫu đạt / số mẫu đã chạy | kết luận`.
   - BB: ĐẠT khi mọi mẫu mang mã đó đều đạt. Có mẫu `khong_chay` thì ghi "chưa đủ dữ liệu".
   - MM: ghi tỷ lệ; ngưỡng lấy theo cột "Ngưỡng" của `TIEU_CHI.md` nếu có.
   - RS-03 là tỷ lệ gợi ý đúng trên các mẫu có `gold.bieu_thuc` khác null.
3. **Kết luận chức năng**: ĐẠT / CHƯA ĐẠT / CHƯA ĐỦ DỮ LIỆU. Chỉ kết luận ĐẠT khi mọi tiêu chí BB của chức năng đó trong `TIEU_CHI.md` đều đã được kiểm và đạt; tiêu chí BB không có mẫu nào thì liệt kê là "chưa kiểm bằng giao diện" (xem mục "Phạm vi kịch bản UI" của `TIEU_CHI.md`).

**Không bao giờ ghi mật khẩu vào file kết quả.**

## Thao tác dùng chung

### DANG_NHAP(vai_trò)

1. Nếu đang đăng nhập tài khoản khác: mở menu tài khoản, bấm **Đăng xuất**.
2. `browser_navigate(url)`.
3. Gõ tên vào ô **Tên đăng nhập**, gõ mật khẩu vào ô **Mật khẩu**.
4. Bấm **Đăng nhập**.
5. Chờ tới khi thấy mục **Tài liệu** ở thanh bên.

### MO_TAI_LIEU(ten_tai_lieu, file_tai_len)

1. Bấm **Tài liệu**.
2. Gõ `ten_tai_lieu` vào ô **Tìm kiếm…**.
3. Chỉ coi là khớp khi tên tài liệu **trùng hoàn toàn** với `ten_tai_lieu` (vd tìm "T06" sẽ ra cả "T06_Gioi_han_phat_hien_LOD_LOQ", đó không phải T06). Nếu không có tài liệu khớp:
   1. Bấm **Tải lên**, rồi `browser_file_upload` với đường dẫn tuyệt đối của `file_tai_len` (tính từ gốc repo).
   2. Chờ trạng thái "Sẵn sàng": `browser_snapshot` mỗi 15 giây, tối đa 5 phút.
4. Mở tài liệu, bấm tab **Công thức và phê duyệt**.
5. Chờ **Danh sách công thức** xuất hiện.

### MO_CONG_THUC(fid)

1. Chờ cho tới khi dòng "Đang tải công thức…" biến mất **và** tiêu đề "Công thức (n)" có số. Nếu chọn bộ lọc trong lúc danh sách còn đang tải, lựa chọn sẽ bị ghi đè.
2. Nếu có ô **Lọc trạng thái công thức**, chọn lựa chọn bắt đầu bằng "Tất cả".
3. Gõ `fid` vào ô **Tìm theo mã hoặc tên**.
4. Trong **Danh sách công thức**, tìm nút (button) có chữ chứa `fid`:
   - `aria-expanded="false"`: bấm để mở rộng.
   - `aria-expanded="true"`: **không bấm**, vì dòng đó đã mở sẵn và bấm lại sẽ thu gọn.
5. Chờ nút này có `aria-expanded="true"`.

### DOC_LATEX()

Lấy mã TeX gốc của công thức đang mở bằng `browser_evaluate`:

```js
() => [...document.querySelectorAll('[aria-label="Danh sách công thức"] li:has(> button[aria-expanded="true"]) annotation[encoding="application/x-tex"]')].map(a => a.textContent)
```

Phần tử đầu tiên là công thức nguồn. Nếu kết quả rỗng, chụp snapshot và đọc vùng công thức dưới dòng đang mở.

### Ghi chú giao diện (đã kiểm chứng 30/11/2026)

- **Tính thử** chỉ có ở công thức **Đã duyệt**. Bản nháp chờ duyệt không có nút này.
- **Mở tài liệu gốc** là **liên kết** (role link), không phải button.
- **✎ Chỉnh sửa**, **Duyệt**, **Từ chối**, **Lưu thay đổi** và **Hủy** đều là button.
- Các ô **Biểu thức tính**, **Tên công thức** và **Nhận xét và căn cứ** tìm được theo nhãn.
- Mục **Nâng cao** là `<details>`, cần bấm để mở.

### LOI_HIEN_THI()

Lấy mọi thông báo lỗi hoặc cảnh báo đang hiện trong khung công thức đang mở (chữ màu đỏ/cam, role="alert"), dạng danh sách chuỗi.

## Khi một bước thất bại

Nếu chờ 10 giây mà không thấy phần tử cần thấy:

1. Chụp màn hình vào `ket_qua/<lần chạy>/anh/<id>.png`.
2. Ghi `dat: false`, `ly_do_khong_dat` mô tả ngắn.
3. **Chạy tiếp mẫu sau.** Không dừng cả kịch bản, trừ khi mẫu ghi rõ là lỗi nghiêm trọng.

## Giới hạn

- Không xoá tài liệu. Ngoại lệ duy nhất: KB5 mẫu UB20 xoá tài liệu test T09.
- Không đổi mật khẩu.
- Không duyệt công thức ngoài các mẫu được giao.
- Chỉ chạy trên các file test (`D01`–`R20`, `T01`–`T10`).
- Xong một lượt (kể cả khi dừng giữa chừng) phải làm sạch kho: xoá tài liệu test và công thức của chúng (`don_du_lieu.py --thuc-hien`). Mọi thứ cần để phân tích phải nằm trong `ket_qua/<lần chạy>/` trước khi dọn.
- Trước một lượt chạy mới từ KB1, người chạy phải dọn dữ liệu cũ: `python3 test-case/chuc-nang-tinh-toan/don_du_lieu.py --thuc-hien`. Nếu thấy tài liệu test đã có sẵn ở KB1 (tức chưa dọn), dừng và báo lại, không chạy tiếp.
