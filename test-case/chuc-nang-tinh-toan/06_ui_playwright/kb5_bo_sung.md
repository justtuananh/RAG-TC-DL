# KB5: Bổ sung các tiêu chí BB còn thiếu

- **Input:** `inputs/moi_truong.local.json` + `bo_20_mau/05_bo_sung/mau.json`. Đọc thêm `_chung.md`.
- **Tiền điều kiện:** đã chạy KB1 → KB4 trên cùng dữ liệu, chưa dọn.
- **Output:** `ket_qua/<lần chạy>/kb5_bo_sung.json` (xem mục Output trong `_chung.md`).
- **Cảnh báo:** UB20 **xoá tài liệu test T09** trên hệ thống thật. Đây là ngoại lệ duy nhất của quy tắc "Không xoá tài liệu" trong `_chung.md`. Không xoá tài liệu nào khác.

```
Chạy test-case/chuc-nang-tinh-toan/06_ui_playwright/kb5_bo_sung.md
```

Chạy đúng thứ tự UB01 → UB21. Mỗi mẫu có `buoc` (các bước) và `gold` (kết quả mong đợi). Trường `cach` cho biết mẫu làm qua giao diện (`ui`), qua API (`api`) hay cả hai.

## Gọi API

Dùng `browser_evaluate` trong trang đã đăng nhập. Token admin nằm ở `localStorage["qtkd.auth.token"]`. Mẫu cần tài khoản khác (UB09 viewer, UB10 technician) thì lấy token bằng cách gọi `POST /api/auth/login` với mật khẩu trong `moi_truong.local.json`, **không đăng xuất admin trên giao diện**.

```js
async () => {
  const T = localStorage.getItem("qtkd.auth.token");
  const goi = async (method, url, body, token = T) => {
    const r = await fetch(url, { method, headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
                                 body: body === undefined ? undefined : JSON.stringify(body) });
    const text = await r.text();
    let data = null; try { data = JSON.parse(text); } catch { data = text; }
    return { ma: r.status, data };
  };
  // ví dụ: return await goi("GET", "/api/documents/T06_Gioi_han_phat_hien_LOD_LOQ/formula-drafts");
}
```

- `API_GET /api/documents/<tài liệu>/formula-drafts` trả `{drafts: [...]}`. Mỗi bản nháp có `id`, `revision`, `status`, `source.fid`, `source.latex`, `proposal`, `validation_errors`.
- Bản nháp "F002 của X" là phần tử có `source.fid == "F002"` và `status != "stale"`.
- `PUT /api/formula-drafts/<id>`: body `{revision, proposal}`. `proposal` phải có đúng 6 trường `title, expression, unit, variables, conditions, test_cases`, lấy nguyên từ GET rồi sửa.
- `POST /api/formula-drafts/<id>/approve`: body `{revision, confirmed: true, note: ""}`. `/reject` cần `note` khác rỗng.
- `POST /api/formula-drafts/<id>/calculate`: body `{revision, inputs: {key: {value, unit}}, confirmations: {<key điều kiện>: true}}`. Lấy key điều kiện từ `proposal.conditions[].key`.
- `POST /api/documents/<tài liệu>/process`, `DELETE /api/documents/<tài liệu>`.

Ghi vào `ket_qua_thuc_te` mã HTTP và phần dữ liệu cần so (không chép cả bản nháp). **Không ghi token hay mật khẩu.**

## Ghi chú từng nhóm

- **UB01:** sau khi gọi `process`, hỏi `GET /api/documents` mỗi 10 giây cho tới khi tài liệu có `status` = `ready` (hoặc `error` → không đạt).
- **UB02:** đạt khi thông báo chứa "trùng nội dung", số bản nháp của T08 vẫn là 3 và không có tài liệu `T08_…_2`. Nếu hệ thống nhận tệp thành tài liệu mới thì không đạt.
- **UB03–UB05:** tải lên qua giao diện như `MO_TAI_LIEU` bước 3. UB05 chứng minh hàng đợi vẫn chạy sau hai tệp lỗi.
- **UB07:** dài nhất. Làm từng công thức trong `gold.can_dien` như KB3 bước 3 (điền định nghĩa), bấm **Lưu thay đổi**, ghi `LOI_HIEN_THI()`. **Không bấm Duyệt.** Ghi `ket_qua_thuc_te.theo_cong_thuc = {mã: [lỗi…]}`. Đạt khi cả 7 rỗng và 12 công thức `gold.da_duyet_kb3` đều Đã duyệt.
- **UB13–UB17 (Tính thử trên giao diện):** bấm **Tính thử** ở công thức đã duyệt, nhập theo ô `Tính <key>` và chọn đơn vị ở ô `Đơn vị tính <key>`, tick mọi điều kiện, bấm nút tính. Kết quả hiện dạng `<giá trị> <đơn vị> - <tệp nguồn> - người duyệt: <tên>`. So số như KB4 (làm tròn gold theo số chữ số hiển thị).
- **UB20:** ghi id và revision trước khi xoá. Sau khi xoá, lấy lại revision từ GET (trạng thái stale làm revision tăng).
- **UB21:** mở hội thoại mới như KB4.

## Chấm

Theo `quy_tac_dat` và `gold` của từng mẫu. Thất bại ở một bước thì làm như mục "Khi một bước thất bại" trong `_chung.md` rồi chạy tiếp mẫu sau, **trừ UB20**: nếu không xoá được T09 thì đánh dấu UB20, UB21 là không đạt và dừng.
