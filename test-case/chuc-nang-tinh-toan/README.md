# Bộ kiểm thử nghiệm thu: Công thức và phê duyệt

Thư mục này kiểm thử 5 chức năng: nhận diện công thức từ file, gợi ý và rà soát bản nháp, phê duyệt, tính toán, giao diện. Tiêu chí đạt của từng chức năng xem ở **[TIEU_CHI.md](TIEU_CHI.md)**.

```
data/omml/            10 docx, 26 công thức OMML + README_nguon.md (đáp án gốc)
data/plain_text/      10 docx, 28 công thức gõ bằng chữ thường + README_nguon.txt
01_nhan_dien/         bo_nhan_dien.json: LaTeX chuẩn từng công thức, kịch bản biên B01–B04
02_ra_soat/           bo_ra_soat.json: biểu thức gợi ý mong đợi, kịch bản rà soát R01–R10 (khác UR01–UR20 của bo_20_mau)
03_phe_duyet/         kich_ban_phe_duyet.json: P01–P15 (khác UP01–UP20 của bo_20_mau)
04_tinh_toan/         bo_tinh_toan.json: định nghĩa đáp án, 24 ca dương, 14 ca âm, 5 ca trạng thái
05_giao_dien/         kich_ban_giao_dien.md: U01–U21, chạy tay
bo_20_mau/            4 bộ × 20 mẫu (dễ → rất khó) cho kiểm thử trên giao diện
                      bo_20_mau/04_tinh_toan/BANG_DAP_AN.md: bảng công thức, tham số, đáp án tính sẵn (sinh từ tao_bo.py)
06_ui_playwright/     _chung.md + kb1..kb4 cho agent Playwright MCP, mỗi kịch bản đọc 1 file mau.json
ket_qua/              kết quả từng lần chạy, mỗi lần một thư mục YYYY-MM-DD_HHMM
_chung.py             tiện ích cho các script chấm tự động (sẽ bổ sung)
don_du_lieu.py        dọn tài liệu + công thức test trên hệ thống
chay_danh_gia.sh      chạy KB1 -> KB5 bằng script rồi tự dọn kho
```

## Bộ 20 mẫu mỗi chức năng (chạy trên giao diện)

| Chức năng | File mẫu | Kịch bản Playwright | Trường chính |
|---|---|---|---|
| Nhận diện | `bo_20_mau/01_nhan_dien/mau.json`: 30 tài liệu (20 docx tổng hợp + T01–T10 trong `data/omml`), bảng đọc nhanh `DANH_SACH_CONG_THUC.md` | `06_ui_playwright/kb1_nhan_dien.md` | ten_tai_lieu, file_tai_len, gold.so_cong_thuc, gold.cong_thuc[fid, ten, latex, muc] |
| Rà soát | `bo_20_mau/02_ra_soat/mau.json` | `kb2_ra_soat.md` | goi_y: latex_nguon → gold.bieu_thuc; sua: dinh_nghia → gold.loi_chua |
| Phê duyệt | `bo_20_mau/03_phe_duyet/mau.json` | `kb3_phe_duyet.md` | tai_khoan, thao_tac, gold.trang_thai_sau / thong_bao_chua / nút |
| Tính toán | `bo_20_mau/04_tinh_toan/mau.json` | `kb4_tinh_toan.md` | cau_hoi, so_lieu, gold.ket_qua + don_vi |
| Bổ sung | `bo_20_mau/05_bo_sung/mau.json` (21 mẫu UB01–UB21, sinh bằng `tao_bo_sung.py`) | `kb5_bo_sung.md` | tieu_chi, cach (ui/api), buoc, gold |

Mỗi bộ có 20 mẫu, chia 4 mức: dễ, trung bình, khó, rất khó (5 mẫu mỗi mức). Bộ nhận diện thêm 10 tài liệu mẫu T01–T10 (mức `tai_lieu`). Mỗi mẫu có `ket_qua_thuc_te` để trống và `dat: null`. Kịch bản điền các trường này và ghi bản sao vào `ket_qua/<YYYY-MM-DD_HHMM>/` (giờ Việt Nam, mỗi lần chạy một thư mục, xem `ket_qua/README.md`).

Sinh lại dữ liệu: `python bo_20_mau/01_nhan_dien/tao_mau.py` và `python bo_20_mau/tao_bo.py`.

Thứ tự chạy: **KB1 → KB2 → KB3 → KB4 → KB5**, vì bước sau dùng dữ liệu của bước trước. KB5 kiểm các tiêu chí BB còn lại (xử lý lại, tệp hỏng, sửa đồng thời, quyền qua API, revision cũ, Tính thử trên giao diện, mã băm, xoá nguồn) và **xoá tài liệu test T09** ở mẫu cuối, nên luôn chạy sau cùng.

Mã mẫu: KB1 dùng tên tài liệu (D01…R20, TL01…TL10), KB2 `UR01–UR20`, KB3 `UP01–UP20`, KB4 `UC01–UC20`, KB5 `UB01–UB21`. Tiền tố U (giao diện) để không nhầm với R01–R10, P01–P15 của bộ 02/03 dẫn trong `TIEU_CHI.md`. Mỗi mẫu có trường `tieu_chi` trỏ tới mã tiêu chí; `tong_hop.md` gom kết quả theo mã đó.

**Làm sạch kho sau mỗi lượt (quy ước chốt 2026-11-30):** tài liệu và công thức test tải lên kho chỉ tồn tại trong lúc chạy. Chạy xong một lượt, kể cả khi lỗi giữa chừng, phải xoá tài liệu test khỏi hệ thống và công thức của chúng khỏi sổ công thức. Phân tích dựa vào `ket_qua/<lần chạy>/`, không dựa vào dữ liệu còn trên hệ thống. Cách chạy chuẩn tự làm việc này (dọn trước, chạy, dọn sau):

```
test-case/chuc-nang-tinh-toan/chay_danh_gia.sh                  # chạy KB1 -> KB5 rồi dọn
test-case/chuc-nang-tinh-toan/chay_danh_gia.sh --giu-du-lieu    # giữ dữ liệu để soi tay, nhớ dọn sau
```

Dọn bằng tay:

```
python3 test-case/chuc-nang-tinh-toan/don_du_lieu.py              # xem sẽ xoá gì
python3 test-case/chuc-nang-tinh-toan/don_du_lieu.py --thuc-hien  # xoá thật
```

Script chỉ xoá tài liệu trùng tên file test (và bản `_2`, `_3`… do upload lại), rồi xoá công thức của chúng trong sổ công thức (có sao lưu). Không đụng tài liệu QTKĐ thật.

## Chạy kịch bản UI

1. **Gắn Playwright MCP (làm một lần, tại gốc repo).** Node trên host là v12, nên chạy qua Docker. Cần `-v` để trình duyệt trong container thấy file docx khi tải lên:
   ```
   claude mcp add playwright -- docker run -i --rm --network host -v /home/hiennt/projects/RAG-TC-DL:/home/hiennt/projects/RAG-TC-DL:ro mcr.microsoft.com/playwright/mcp
   ```
2. **Khai báo tài khoản.** Điền `06_ui_playwright/inputs/moi_truong.local.json`. File này đã nằm trong .gitignore.
   - Mẫu UP19 và UP20 cần tài khoản technician và viewer.
   - Thiếu tài khoản nào thì các mẫu dùng tài khoản đó ghi là "khong_chay".
3. **Ra lệnh trong Claude Code:**
   ```
   Chạy test-case/chuc-nang-tinh-toan/06_ui_playwright/kb1_nhan_dien.md
   ```

KB3 **duyệt thật** trên hệ thống. Chỉ chạy với các file test.
