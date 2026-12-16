# Báo cáo rà soát rò rỉ thông tin cá nhân / nội bộ

Ngày: 2026-12-16. Phạm vi: repo `justtuananh/RAG-TC-DL` (đang public), nhánh
`dev` và toàn bộ lịch sử git + các nhánh remote hiện có. Báo cáo chỉ ghi lại loại
thông tin và vị trí (tệp/commit); các giá trị nhạy cảm không được chép nguyên văn
vào tệp mới này để tránh làm lộ thêm lần nữa.

## 1. Tóm tắt

| # | Nhóm rò rỉ | Vị trí chính | Mức | Trạng thái trong PR này |
|---|---|---|---|---|
| 1 | Metadata tác giả trong `.docx`/`.xlsx` (tên người, email Gmail, tên máy/công ty, tên trường) | `TC_DL/*.docx`, 4 tệp `.xlsx` ở gốc repo, tài liệu mẫu/FAQ/test | Trung bình | **Đã xóa khỏi bản hiện tại** (110/158 tệp); lịch sử git vẫn còn |
| 2 | Đường dẫn và username máy nội bộ trong tài liệu/script | `docs/spike_c_ui_setup.md`, `scripts/backup_system.sh`, `docs/superpowers/**` | Thấp | **Đã thay bằng đường dẫn chung / tương đối**; lịch sử git và nhánh cũ vẫn còn |
| 3 | Chuỗi giống mật khẩu/khoá trong mẫu và test | `tests/unit/**`, `api_server.py` (commit cũ), `.env.example` (commit cũ), tài liệu sprint | Không phải khoá thật | Chỉ là dữ liệu giả; **không cần xoay khoá** |
| 4 | Email/tên tác giả trong commit metadata | commit author toàn lịch sử | Thấp–trung bình | Chỉ xử lý được bằng viết lại lịch sử; **chờ chủ dự án quyết định** |
| 5 | Nội dung 4 tệp `.xlsx` ở gốc repo | `QA.xlsx`, `500_cau_hoi_*.xlsx` | Thấp | Không thấy số điện thoại/CCCD/email trong nội dung; đã xóa metadata |

Kết luận nhanh: **không tìm thấy khoá thật, mật khẩu thật hay tệp `.env` nào từng
được track**. Các rò rỉ hiện tại chủ yếu là dữ liệu cá nhân/nội bộ trong metadata
Office và đường dẫn máy phát triển; mức nghiêm trọng thấp–trung bình. Phần lớn đã
được dọn ở bản hiện tại, nhưng **lịch sử git (và các nhánh cũ) vẫn giữ nguyên bản cũ**
cho tới khi có quyết định về việc viết lại lịch sử.

## 2. Chi tiết

### 2.1 Metadata cá nhân trong tệp Office (`.docx`, `.xlsx`)

- Tổng số tệp Office đang được git track: **158** (76 `.docx` trong `TC_DL/`,
  4 `.xlsx` ở gốc repo, 30 `.docx` trong `formula_lab/expanded/corpus/`,
  46 `.docx`/`.xlsx` trong `tests/data/knowledge_corpus/files/`,
  `config/faq/100_cau_hoi_va_dap_an.docx`, `windows/HUONG-DAN-CAI-DAT.docx`, và
  các bản sao `_2` trong `TC_DL/`).
- **110/158 tệp** có trường cá nhân trong `docProps/core.xml` hoặc `docProps/app.xml`:
  - `dc:creator`, `cp:lastModifiedBy`: tên người (nhiều biến thể), tên máy
    (`LENOVO`, `21AK22`), tên trường/người dùng chung (`User`, `Admin`),
    `python-docx`/`openpyxl`; đáng chú ý có các tên giống người như một tài khoản
    cá nhân và một tên viết tắt tiếng Anh.
  - **Một địa chỉ Gmail cá nhân** trong `cp:lastModifiedBy` của
    `TC_DL/QTKĐ 1.107_2018.docx` và bản sao `TC_DL/QTKĐ_1.107_2018_2.docx`
    (`docProps/core.xml`), được thêm từ commit `02164aa1`.
  - `Company`: 44 tệp có giá trị (`Lenovo`, `Microsoft`, `HOME`) — tên máy/tổ chức,
    không phải mật khẩu.
- 4 tệp `.xlsx` ở gốc repo:
  - `QA.xlsx` (thêm ở `defa2418`): `lastModifiedBy` là tên một người; nội dung
    không có số điện thoại/CCCD/email (chỉ có chuỗi số giữ chỗ `000000000000`).
  - `500_cau_hoi_file_docx.xlsx`, `500_cau_hoi_tai_lieu.xlsx`,
    `500_cau_hoi_tai_lieu_kiem_tra.xlsx` (thêm/cập nhật ở `5be7289a`): metadata
    `openpyxl`/LibreOffice, không có tên người; nội dung không phát hiện số điện
    thoại/CCCD/email.
- Tài liệu mẫu/FAQ/test cũng có tên tác giả trong metadata
  (`config/faq/100_cau_hoi_va_dap_an.docx`, `windows/HUONG-DAN-CAI-DAT.docx`,
  `formula_lab/expanded/corpus/D01..D30.docx`, `tests/data/...`); các tệp này đã
  được đưa vào phạm vi dọn.
- Các bản gốc trong lịch sử (những commit trên vẫn chứa metadata cũ) vẫn có thể
  đọc bằng `git show <commit>:<file>` nếu không viết lại lịch sử.

### 2.2 Đường dẫn / username nội bộ

Các chỗ đã tìm thấy trong cây mã nguồn hiện tại (trước khi sửa):

- `docs/spike_c_ui_setup.md`: đường dẫn máy macOS cá nhân dạng `/Users/<user>/Desktop/AI4TA`
  (4 chỗ), có từ commit `78b86229`.
- `scripts/backup_system.sh`: `cd /home/<user>/projects/RAG-TC-DL` (dòng 4), có từ
  commit `16bbc892`.
- `docs/superpowers/accuracy95-report.md`, `accuracy95-continuation-report.md`,
  `accuracy95-b14-report.md`, `accuracy95-b18-report.md`, `accuracy95-d13-report.md`,
  và các kế hoạch `docs/superpowers/plans/2026-11-06-accuracy95.md`,
  `2026-12-09-sua-tinh-toan-chat.md`, `2026-12-10-sua-nhanh-tra-loi-nhanh-bat-nham.md`:
  đường dẫn `/home/<user>/projects/aime-eval/...`, `/home/<user>/stg/...`,
  `/home/<user>/projects/RAG-TC-DL`.
- Lịch sử/nhánh khác còn giữ thêm các đường dẫn tương tự:
  - Nhánh `justtuananh/exp-qwen35-8gb`: `experiments/qwen35-8gb/m.sh` chứa
    `/home/<user>/...` (không có trong `dev`).
  - Nhiều nhánh cũ (`aime/*`, `fix/accuracy95`, `docs/ban-giao`, …): `README.md`
    còn `/Users/<user>/Desktop/AI4TA/RAG_TC_DL`.
  - Tệp đã xóa khỏi `dev` nhưng còn trong lịch sử:
    `docs/evidence/admin-system-chat-history-2026-11-06.md`,
    `docs/superpowers/specs/2026-11-06-admin-system-chat-history-design.md`,
    `test-case/chuc-nang-tinh-toan/README.md`.
- Ngoài ra `origin/main` vẫn chứa toàn bộ các đường dẫn trên (vì `main` chưa được
  cập nhật từ `dev`).

### 2.3 Chuỗi giống mật khẩu / khoá

Đã quét toàn bộ blob văn bản trong lịch sử (không chỉ HEAD):

- Không có private key, token GitHub/HuggingFace/OpenAI/AWS thật, và **chưa từng có
  tệp `.env` nào được track** (chỉ có `.env.example`).
- Các chuỗi dạng mật khẩu/khoá đều là dữ liệu giả hoặc mặc định dev:
  - `tests/unit/auth/test_auth.py`: các hằng mật khẩu test dạng `test_password_*`,
    `wrong_password`.
  - `tests/unit/api/test_auth_routes.py` và các test API cũ: hằng `PASSWORD` giả
    trong test, và một biến mật khẩu tiếng Việt dạng `mat-khau-*`; `api_server.py`
    (trước khi tách thành `api/` ở commit `864b2340`) dùng cùng hằng test giả.
  - `.env.example` cũ từng có `JWT_SECRET_KEY` mặc định dạng `dev-secret-...`
    (đã bỏ; hiện để trống và `core/startup.py` từ chối giá trị này ở production),
    `POSTGRES_PASSWORD` mặc định dev `qtkd_password` (production từ chối),
    `QDRANT_API_KEY` dạng `ci-build-only` trong `.github/workflows/ci.yml` (giá trị CI).
  - Tài liệu sprint cũ: các ví dụ `JWT_SECRET_KEY` dạng `prod-secret-...`,
    `change-in-production!` (ví dụ mẫu, không dùng thật).
  - `docs/spike_c_ui_setup.md`: `OPENAI_API_KEY` dạng `sk-dummy-...` (dummy).
  - `windows/README.md`, `windows/HUONG-DAN-CAI-DAT.md`: mật khẩu ví dụ
    dạng `mat-khau-it-nhat-*`.
- Vì không có khoá thật, **không cần xoay khoá**; chỉ cần tiếp tục giữ `.env` ngoài git.

### 2.4 Email/tên tác giả trong commit metadata

Lịch sử commit (hiển thị công khai trên GitHub) chứa email cá nhân và email tổ chức
của người commit, cùng một hostname nội bộ dạng `root@<host>`. Đây là metadata commit,
không nằm trong nội dung tệp; chỉ có thể xóa/đổi bằng cách viết lại lịch sử git (hoặc
tạo repo mới). Mức độ: thấp–trung bình, vì đây là thông tin liên hệ cá nhân.

## 3. Đã xử lý trong PR này

1. **Thêm script `scripts/strip_office_metadata.py`** và chạy trên toàn bộ
   `.docx`/`.xlsx` đang track:
   - Chỉ sửa `docProps/core.xml`, `docProps/app.xml`, `docProps/custom.xml` bên
     trong ZIP: làm rỗng `dc:creator`, `cp:lastModifiedBy`, `dc:description`,
     `dc:subject`, `cp:keywords`, `cp:category`, `cp:contentStatus`,
     `Company`, `Manager`; xóa property trong `custom.xml`.
   - Kiểm tra XML vẫn hợp lệ; **mọi entry khác của ZIP (document.xml, media,
     OLE `.bin`/WMF công thức…) giữ nguyên từng byte**. Đã đối chiếu lại: 110 tệp
     thay đổi, không có entry nào ngoài `docProps/` khác bản HEAD.
   - `python scripts/strip_office_metadata.py --check` trả mã thành công (0 tệp
     còn metadata cá nhân); `scripts/check_fidelity.py` vẫn 1066/1066 công thức.
2. **Thay đường dẫn/username nội bộ** trong tài liệu và script hiện tại:
   - `scripts/backup_system.sh` tự lấy thư mục repo theo vị trí script
     (`PROJECT_DIR` có thể override), không ghi cứng đường dẫn máy.
   - `docs/spike_c_ui_setup.md`: dùng `~/AI4TA`.
   - Các báo cáo/kế hoạch `docs/superpowers/**`: dùng ký hiệu `<aime-eval>`,
     `<worktree>`, `<repo>`.
3. **Đặt bước phân loại Quyet tắt mặc định** (`QUYET_ENABLED=false` trong
   `config/settings.yaml`, ghi rõ trong `.env.example`, `README.md`,
   `docs/BAN_GIAO.md`, `docs/SYSTEM_DEPENDENCIES.md`, `CLAUDE.md`, tài liệu Windows).

## 4. Cần chủ dự án quyết định (chưa tự làm)

1. **Có viết lại lịch sử git để xóa hẳn email/tên người/đường dẫn nội bộ không?**
   - Viết lại lịch sử (`git filter-repo` hoặc BFG) có thể xóa metadata cũ trong
     blob lịch sử, email tác giả commit nếu thay author/committer, và các đường dẫn
     trong tệp cũ. Hậu quả: **mọi commit hash thay đổi**, phải force-push toàn bộ
     nhánh/tag, người khác phải clone lại, các PR/issue đang mở có thể bị ảnh hưởng;
     một số bản cache/commit trên GitHub hoặc fork vẫn có thể còn.
   - Nếu không viết lại lịch sử, thông tin cũ vẫn tra được qua `git log`/`git show`
     trên repo public; bản hiện tại đã sạch nhưng lịch sử thì không. Với mức độ hiện
     tại (không có khoá/mật khẩu thật), có thể chấp nhận rủi ro và chỉ cần sửa bản
     hiện tại; nếu đây là yêu cầu cứng từ đối tác/đơn vị thì cần lên kế hoạch viết
     lại lịch sử sau khi PR này merge (hoặc tạo repo mới).
2. **Dọn các nhánh remote cũ**: các nhánh như `aime/*`, `fix/accuracy95`,
   `docs/ban-giao`, `backup/*`, `justtuananh/exp-qwen35-8gb` vẫn chứa
   `/Users/<user>/...` hoặc `/home/<user>/...` (và một số nhánh còn trỏ commit cũ).
   Nên xóa các nhánh không còn dùng hoặc viết lại lịch sử cùng lúc với mục 1.
3. **Đưa `dev` sang `main`** vẫn chưa làm theo đúng yêu cầu; PR này chỉ nhắm vào
   `dev`. Nếu viết lại lịch sử, nên quyết định thứ tự: merge/đồng bộ `dev` trước rồi
   mới rewrite toàn bộ, hoặc rewrite rồi cập nhật `main`.
4. **Chặn tái phát**: nên thêm `python scripts/strip_office_metadata.py --check`
   vào `make check`/CI (hiện CI PR vào `main` mới chạy) hoặc quy trình duyệt tài liệu,
   và quy ước không đưa đường dẫn tuyệt đối máy cá nhân vào tài liệu. Quyết định có
   muốn bật bước này trong `make check` hay không.

## 5. Ghi chú kiểm chứng

- Trạng thái cây hiện tại: không còn tệp `.docx`/`.xlsx` được track nào có metadata
  cá nhân (`strip_office_metadata.py --check`), không còn đường dẫn `/home/<user>`
  hay `/Users/<user>` trong tệp track của `dev` (trừ node_modules của dependency).
- Không đụng `main`, không đụng gói bàn giao ngoài repo, không sửa máy chủ thật.
