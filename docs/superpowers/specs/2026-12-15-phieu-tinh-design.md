# Phiếu tính: sửa phần tính toán trong chat

Ngày 2026-12-15. Trạng thái: **thiết kế, chưa viết mã tính năng**. Gốc: main `6f6dfb1c` (có PR #24, #25).

## 1. Vấn đề

Bộ 110 câu trên giao diện chat ([báo cáo](../../experiments/2026-12-14-calc-ui.md)) đạt 27/110: hỏi lại khi thiếu số 0/10,
công thức tài liệu 1/37, phép cơ bản 3/13, đổi đơn vị 2/10. Nguyên nhân:

- `query/basic_calc.py` nhận câu theo mẫu chữ; `formula_lab.engine.UNITS` thiếu psi, mbar, mmHg, kg/cm², °F.
- Model bị cấm tự tính (`number_check.arithmetic`) và không có nhánh hỏi lại.
- Kho công thức trên máy chủ: 195 bản ghi, 0 đã duyệt. Công thức chưa duyệt không bao giờ được dùng.

## 2. Mục tiêu, phi mục tiêu

Mục tiêu:

1. Người dùng nói theo cách của họ vẫn được tính; thiếu số thì được hỏi đúng đại lượng thiếu.
2. Mọi con số do engine Decimal tính từ số có nguyên văn trong câu hỏi. **0 con số sai được trả lời tự tin.**
3. Công thức chưa duyệt nhưng qua kiểm tra máy được dùng, ghi rõ "chưa duyệt" (owner đã cho phép).

Phi mục tiêu: model tự tính; tra bảng giới hạn (vẫn của `kb_answer`, `limit_clarify`, RAG); kết luận đạt/không đạt ngoài
các quy định đã có hàm tất định; sửa trích xuất công thức; đổi model hay cấu hình GPU.

## 3. Cách làm

Owner đã chọn **hướng A**: model lập phiếu có cấu trúc, mã tất định kiểm và tính. Hai hướng không chọn: thêm mẫu regex
(không theo kịp cách nói, mỗi mẫu mới lại có nguy cơ nhận nhầm); cho model tự viết biểu thức hoặc tự tính (không kiểm
được). Đường regex hiện có được giữ làm đường tắt (mục 9).

```
câu hỏi ─► cổng vào ─► danh mục ứng viên ─► model lập phiếu (JSON) ─► bộ kiểm tất định
                                                                        ├─ đủ, hợp lệ ─► engine Decimal ─► câu trả lời khuôn
                                                                        ├─ thiếu/mơ hồ ─► hỏi lại (giữ phiếu dở)
                                                                        ├─ không thuộc danh mục ─► từ chối có lý do
                                                                        └─ hỏi tra cứu ─► đi tiếp như cũ (RAG…)
```

Module mới, mỗi phần kiểm thử riêng được:

| Module | Việc | Không làm |
|---|---|---|
| `query/units.py` | bảng tên viết → đơn vị, quy đổi, thứ nguyên (pint) | đọc số |
| `query/phieu/catalog.py` | dựng danh mục ứng viên cho một câu | gọi model |
| `query/phieu/extract.py` | prompt + lược đồ JSON, gọi `generator.chat_once` | tin kết quả |
| `query/phieu/check.py` | kiểm phiếu (hàm thuần: câu + phiếu + danh mục → kết luận) | gọi model, DB |
| `query/phieu/answer.py` | tính và viết câu trả lời / câu hỏi lại | gọi model |

`api/services/answer_router.py` thêm một handler `phieu`; nó chỉ nối các module trên.

### Cổng vào (khi nào gọi model)

Gọi khi một trong các điều sau đúng: câu có ít nhất một số (không kể mã văn bản); có động từ tính hoặc "đạt không";
đang có phiếu chờ bổ sung; chế độ Tính toán. Câu khác không tốn thêm gì. Cổng cố ý rộng: lỗi hiện tại nằm ở việc nhận
câu theo cách nói. Câu tra cứu có số ("kiểm áp kế cấp 1 cần mấy điểm") được model trả `tra_cuu` rồi đi tiếp như cũ.

### Danh mục ứng viên

Kho 195 công thức không vừa `num_ctx` 8192, nên mỗi câu chỉ đưa:

- **Phép cơ bản** (luôn có): sai số tuyệt đối/tương đối (`so_chi`, `chuan`), chênh lệch, trung bình, % của một giá trị,
  tỉ số, đổi đơn vị.
- **Phép có kết luận**: sai số áp suất chỉnh đặt van an toàn, độ tụt áp bàn tạo áp. Dùng lại đúng hàm và cách trích
  giới hạn từ nguồn đang có trong `basic_calc` (tách thành hàm nhận số đã kiểm). Không tạo kiểu dữ liệu giới hạn mới.
- **Công thức**: tối đa 5 công thức đã duyệt hoặc đã kiểm máy. Lọc theo văn bản câu nêu (`_of_named_documents`), rồi
  xếp hạng bằng reranker đang chạy (câu hỏi ↔ "tên + nhãn biến + tài liệu").

## 4. Lược đồ phiếu

Gửi trong trường `format` của Ollama `/api/chat` (cùng model, cùng `num_ctx`, `think: false`, `temperature: 0`,
`presence_penalty: 0`; giá trị 1,5 của chat chỉ làm phiếu chậm hơn).

```json
{
  "loai": "tinh | tra_cuu | ngoai_danh_muc",
  "phep": "<id trong danh mục của câu này> | khong",
  "bien": [
    {"ten": "<khoá biến>", "so": "2 001,2", "don_vi": "g", "trich": "cân chỉ 2 001,2 g"}
  ],
  "don_vi_dich": "kPa"
}
```

- `ten` là enum các khoá biến của danh mục; biến dãy lặp lại nhiều mục. `bien` có `maxItems` 20.
- `so`, `don_vi` chép như viết; `so` có `pattern` số. Biến không có số thì không ghi mục.
- `don_vi_dich` chỉ cho đổi đơn vị. Model **không** trả kết quả, đạt/không đạt hay danh sách biến thiếu.

Dùng **một mảng phẳng**, không tách `anyOf` theo từng phép: thử nhanh cho thấy `anyOf` làm model lặp mục tới hết
`num_predict` (mục 14). Khoá sai phép do bộ kiểm bắt.

## 5. Luật kiểm (tất định, theo thứ tự)

Nguyên tắc: **model chỉ gợi ý gán; mã tự đọc số, đơn vị và vị trí từ câu hỏi.** `trich` chỉ để gỡ trùng, không làm
bằng chứng (model không luôn chép liền mạch).

1. JSON hợp lệ, `phep` nằm trong danh mục của câu, mọi `ten` thuộc biến của `phep`. Sai → không tính.
2. **Số**: mỗi `so` phải khớp một số trong câu (đọc bằng `query.numbers`, cùng kiểu dấu chấm/nhóm nghìn như hiện nay).
   Mỗi số trong câu chỉ gán cho một biến. Dấu chấm mơ hồ, dải số, ±, xấp xỉ → hỏi lại (luật có sẵn của `chat_calc`).
3. **Không còn số thừa**: mọi số trong câu phải được gán, hoặc thuộc loại bỏ qua được: mã văn bản, số mục/phụ lục,
   "n lần" khớp đúng số phần tử của dãy, chỉ số lần đo ("lần 1"), khoảng thời gian mà phép đã cố định ("sau 5 phút"), cận
   dưới 0 của "0 đến X" khi phép dùng độ rộng thang (cận dưới khác 0 → phải gán cả hai cận), cấp chính xác khi phép
   không dùng nó và câu trả lời không kết luận.
   Còn số chưa giải thích → hỏi lại, nêu số đó.
4. **Đơn vị**: đọc từ chữ ngay sau số (hoặc đơn vị chung cuối dãy). Đúng thứ nguyên của biến, quy đổi về đơn vị biến.
   Biến có thứ nguyên mà câu không ghi đơn vị → hỏi lại. Đơn vị lạ → hỏi lại, không coi như không ghi.
5. **Vai trò** (biến dễ tráo: số chỉ/chuẩn, chỉnh đặt/mở, trước/sau): từ gợi ý trong đoạn chữ quanh số phải không
   ngược với biến model gán (bảng từ gợi ý theo biến, trong `settings.yaml`). Ngược hoặc cả hai đều không có gợi ý →
   hỏi "10,08 hay 10 là giá trị chuẩn?". `Ký hiệu = số` đọc tất định (`_scan_assigned`) thắng model; lệch nhau → hỏi lại.
6. **Đủ biến**: thiếu → hỏi lại đúng biến thiếu. `ngoai_danh_muc` kèm `phep` khác `khong` được coi là `tinh`
   khi câu **chưa có số** (model hay nhầm lúc đó); câu đã có số thì tin lời từ chối.
7. **Miền giá trị**: engine từ chối (mẫu bằng 0, ngoài min/max) → nêu lý do, không tính.
8. **Kết luận**: chỉ phép có hàm kết luận và trích được giới hạn từ nguồn mới ghi Đạt/Không đạt. Còn lại, câu hỏi
   "có đạt không" nhận con số (nếu tính được) và câu "chưa đủ nguồn xác định giới hạn". Câu nêu thiết bị/quy trình không
   có trong kho ("cờ lê lực") thì nói rõ không có tài liệu.

Model lỗi, quá giờ hoặc JSON hỏng: coi như không có phiếu, chat chạy như khi tắt cờ. Không bao giờ tính dựa trên phiếu
chưa qua đủ 8 luật.

Giới hạn còn lại: luật 1–7 không phát hiện được việc chọn nhầm một phép có cùng biến và thứ nguyên (ví dụ hai công
thức áp suất giống dạng). Giảm bằng lọc danh mục theo tài liệu và bằng cách câu trả lời **luôn in lại cách hiểu đề**.

## 6. Thư viện đơn vị

Chọn **pint** (0.24.x, Decimal, `cache_folder=None`).

| | pint | tự mở rộng bảng `UNITS` |
|---|---|---|
| Offline | thuần Python, định nghĩa đi kèm gói | có |
| Kích thước | khoảng 3,3 MB (pint 2,5 MB + flexcache, flexparser, platformdirs; đo trong venv) | 0 |
| Nạp | khoảng 0,5 s một lần | 0 |
| Kiểm thứ nguyên biểu thức (mục 10) | có sẵn (N·m, kg/m³·m/s²·m = Pa) | phải tự viết |

Lý do chính là kiểm thứ nguyên. **Không đưa chữ người dùng thẳng vào pint.** `query/units.py` có bảng đóng "tên viết →
đơn vị pint"; tên ngoài bảng là đơn vị lạ. Đo thử cho thấy vì sao:

| Viết | pint tự đọc | Đúng phải là |
|---|---|---|
| `5 kg/cm2` | khối lượng/diện tích, không đổi sang kPa được | kgf/cm² → 490,3325 kPa |
| `1500 r/min` (`rpm`) sang Hz | 157,08 | 25 (đếm vòng, không phải radian) |
| `%RH` | `percent * ronnahenry` | đơn vị riêng, chỉ khớp chính nó |
| `M` | molar | không dùng |

psi → bar, mmHg → hPa, mbar → kPa, °C → °F, mPa·s → Pa·s đo đúng. `delta_degC` và °C vẫn là hai loại khác nhau.
Engine (`formula_lab/engine.py`) không đổi: số được quy đổi sang đơn vị của biến **trước** khi vào `calculate()`.
`unit_convert` và điểm chấm `calc_ui/score.py` dùng chung module này.

## 7. Câu trả lời và luồng hỏi lại

Câu trả lời do **khuôn tất định** viết (không gọi model lần hai):

```
⚠ Tính bằng công thức CHƯA được người duyệt (đã qua kiểm tra máy). Hãy đối chiếu với tài liệu trước khi dùng.

Hiểu đề: Vt = 2,9 mm/min; ηt = 0,012 Pa.s; η = 0,010 Pa.s.
V = Vt · ηt / η = 2,9 × 0,012 / 0,010 = **3,48 mm/min**

Công thức trong tài liệu: $…nguyên văn…$ (QTKĐ 1.071, mục 5.2.4) [1]
```

Dòng ⚠ chỉ có với công thức chưa duyệt. Phép cơ bản không có dòng tài liệu. Định dạng số dùng một hàm chung với đường
tắt. Mọi nhánh trả ngay sự kiện `done` (family `bieu_mau` / `hoi_lai` / `tu_choi`), kèm nguồn.

Hỏi lại: "Để tính *<tên>* còn thiếu **áp suất chỉnh đặt** (bar, kPa…). Đã có: áp suất mở van 10,2 bar."

Lượt tiếp theo, máy chủ không giữ trạng thái (giống lịch sử hội thoại hiện nay):

- Sự kiện `done` có thêm `phieu_cho = {phep, formula_id, revision, da_co[], thieu[], vong}`. Frontend lưu vào tin nhắn
  và gửi lại trong `ChatMessage.phieu` của lượt trước. Mỗi mục `da_co` mang số lượt của câu người dùng chứa số đó.
- Máy chủ **kiểm lại toàn bộ** (không tin client): số phải có trong đúng câu người dùng đó, công thức còn đủ điều kiện,
  `revision` không đổi.
- Trả lời chỉ là một đại lượng và còn đúng một biến thiếu → điền tất định, không gọi model. Ngoài ra gọi model với câu
  mới và đúng các biến thiếu/đã có.
- Sửa số ("sai rồi, Pm = 10,4 bar") ghi đè biến đó, thay cho `_recheck_chain`.
- Câu mới không có số nào khớp biến thiếu (đổi chủ đề) → bỏ phiếu chờ, định tuyến bình thường.
- Tối đa 2 vòng hỏi; sau đó nêu danh sách còn thiếu và dừng.

## 8. Chỗ cắm vào chat

`AUTO` khi bật cờ:

```
faq → kb → standard_requirement → phieu_tiep (phiếu chờ) → đường tắt (unit_convert, basic_calc)
→ limit_clarify → phieu → calculation_guide → registry → doc_* → rag
```

`CALC`: `standard_requirement → phieu_tiep → đường tắt → phieu → calc_no_formula`.

- Khi bật cờ, handler `approved_formula` (bước trích JSON riêng của `chat_calc`) **tắt**: công thức đã duyệt nằm trong
  danh mục phiếu. Nhờ đó chỉ có một lượt gọi model và một đường tính công thức. Phần đọc tất định và `_recheck_answer`
  của `chat_calc` được dùng lại hoặc bỏ dần.
- Phiếu trả `tra_cuu` → đi tiếp các handler sau; RAG vẫn giữ chốt chặn số học.
- `calculation_guide` chỉ còn chạy khi model lỗi hoặc cờ tắt; phiếu tự từ chối kèm lý do (quản trị vẫn thấy link công
  thức chờ duyệt).
- Cờ tắt: danh sách handler và hành vi y như hiện nay.

## 9. Đường tắt và tránh hai kết quả khác nhau

| Đường tắt | Thắng khi | Nhường phiếu khi |
|---|---|---|
| `unit_convert` | khớp trọn câu (một số, hai đơn vị) | không khớp |
| `basic_calc` | có kết quả **và** mọi số trong câu đã được dùng (cùng luật 3) | còn số chưa dùng, không khớp, hoặc đang có phiếu chờ |
| `standard_requirement`, `limit_clarify`, `kb`, `faq` | như hiện nay | như hiện nay |

Tránh lệch:

- Một câu chỉ có **một** đường trả lời; đường tắt và phiếu dùng chung `query.numbers`, `query/units.py`, engine và hàm
  định dạng.
- `basic_calc` phải trả thêm danh sách số đã dùng để kiểm luật 3.
- Bộ đo có chế độ "chỉ phiếu" (tắt đường tắt): chạy hai lần, mọi câu hai đường cùng trả số mà khác nhau là lỗi phải sửa
  trước khi bật cờ.

## 10. Công thức "đã kiểm máy"

Không thêm trạng thái mới: bản ghi giữ `status = pending_review`, thêm
`machine_check = {passed, at, checker_version, digest, results[]}`. Sửa bản nháp, đổi tài liệu hoặc đổi
`checker_version` làm kết quả mất hiệu lực. Đạt khi **tất cả**:

| # | Kiểm |
|---|---|
| M1 | Tài liệu còn nguyên (sha256) và `source.latex` có nguyên văn trong Markdown hiện tại |
| M2 | `proposal.expression` đúng bằng kết quả `formula_registry.analyze` từ LaTeX nguyên văn (so cây cú pháp), không sửa tay, đủ mọi ký hiệu vế phải |
| M3 | Mọi biến có nhãn lấy từ tài liệu và đơn vị trong bảng quy đổi; đơn vị kết quả có; không đơn vị tự gõ |
| M4 | Thứ nguyên biểu thức khớp đơn vị kết quả, **và hệ số thang** khớp (ρgh với h theo mm mà kết quả ghi Pa thì trượt). Đơn vị % đòi hệ số 100 trong biểu thức. Hằng số thực nghiệm mang đơn vị ẩn → trượt |
| M5 | Tài liệu có ví dụ số cho công thức này thì chạy lại, lệch → trượt. Không có thì ghi "không có ví dụ" (không trượt) |
| M6 | Không nằm trong danh sách chặn và chưa bị từ chối/bỏ qua |

Danh sách chặn: 26 công thức "nghi sai" trong
[danh sách duyệt](../../plans/2026-12-14-danh-sach-duyet-cong-thuc-ap-suat.md), lưu thành file trong repo, khoá là
sha256(`document_id` + LaTeX chuẩn hoá) để còn hiệu lực khi nạp lại tài liệu (id bản ghi đổi theo hash tài liệu). Test
bắt buộc: cả 26 không bao giờ vào danh mục.

`Registry` thêm `machine_checked()` và `compute_unreviewed()` riêng; `compute()` hiện có vẫn chỉ nhận công thức đã duyệt.

**Rủi ro phải nói rõ:** kiểm máy không bắt được công thức sai mà vẫn đúng thứ nguyên (dấu cộng thay dấu trừ, hệ số gõ
sai trong `.docx`, mẫu số hồi quy đặt nhầm ngoặc). Trong 26 công thức nghi sai có nhiều trường hợp như vậy; danh sách
chặn chỉ phủ 7 QTKĐ áp suất đã được đọc đối chiếu. Công thức của tài liệu khác chưa ai đọc. Vì thế có cờ riêng cho
công thức chưa duyệt, dòng ⚠ trong câu trả lời, và nút chặn cho quản trị.

Giao diện: nhãn câu trả lời "Công thức chưa duyệt (đã kiểm máy)" (`answerLabel.ts`, từ `meta.unreviewed`), dòng ⚠ nằm
trong nội dung để còn khi sao chép/xuất; tab công thức hiện kết quả kiểm máy từng mục và nút "Chặn".

Phải sửa cùng PR: `CLAUDE.md` và `docs/FORMULA_DRAFT_APPROVAL.md` đang ghi công thức nháp không bao giờ được thực thi.

### Độ phủ công thức là trần của nhóm "công thức tài liệu"

Đọc bản sao kho trên máy chủ: chỉ 9 tài liệu có bản ghi; QTKĐ 1.016, 1.133, 1.158, QTHC 1.021, 1.024 và tài liệu áp kế
pít tông không có công thức nào, QTKĐ 1.005 có 14 bản ghi nhưng 0 biểu thức. Chỉ **13/37** câu `congthuc` thuộc tài
liệu có ít nhất một công thức đủ đơn vị và nhãn, và chưa chắc công thức cần dùng nằm trong số đó. Phiếu tính một mình
không nâng nhóm này lên cao; cần một việc dữ liệu riêng (bước 8).

## 11. Nhật ký

Không cần migration. `chat_route_log`:

- `route`: `phieu.answer`, `phieu.ask`, `phieu.refuse`, `phieu.shortcut_yield`, `phieu.fallthrough` (≤ 40 ký tự).
- `flags.phieu = {ly_do, phep, formula_id, thieu[], unreviewed, model_ms, vong}`.
- `ly_do`: `thieu_bien`, `don_vi_thieu`, `don_vi_la`, `don_vi_khac_loai`, `so_khong_giai_thich`, `so_khong_co_trong_cau`,
  `vai_tro_mo_ho`, `dau_cham_mo_ho`, `ngoai_danh_muc`, `khong_co_cong_thuc`, `khong_co_gioi_han`, `mien_gia_tri`,
  `model_loi`, `json_hong`.
- `trace` của router ghi handler như hiện nay. Không ghi thêm nguyên văn số liệu ngoài `question` đã có.

## 12. Độ trễ và VRAM

- **VRAM**: cùng model, cùng `num_ctx`, không nạp thêm gì lên GPU. Đo lúc thử: 7428 → 7438 MiB, `size_vram` của LLM
  không đổi. pint chạy CPU; reranker dùng lại để xếp công thức. Cấm gọi phiếu với model hay `num_ctx` khác (Ollama sẽ
  nạp lại, có thể đẩy embedding/rerank khỏi GPU).
- **Độ trễ một lượt phiếu** (RTX 3060 Ti, 28 câu, khoảng 860 token vào): trung vị 2,0 s, p90 2,8 s, lớn nhất 5,1 s.
  Danh mục thật có thêm công thức, ước khoảng 1200 token.
- Ngân sách: lượt phiếu p95 ≤ 4 s; `num_predict` 400; quá 20 s thì bỏ phiếu, chạy như cũ.
- Câu tính trả bằng khuôn: khoảng 2–3 s (nhánh `rag.llm` hiện p50 6,6 s). Câu tra cứu có số: **chậm thêm khoảng 2 s**.
  Câu không có số và không có ý tính: không đổi.

## 13. Cách đo

### Chia bộ 110 câu (cố định trước khi viết mã)

Trong mỗi nhóm, xếp `id` tăng dần; vị trí lẻ (1, 3, 5…) vào **dev**, vị trí chẵn vào **kín**.

| Nhóm | dev | kín | Hiện đạt dev | Hiện đạt kín |
|---|---|---|---|---|
| coban | C01 C03 C05 C08 C10 C12 C15 | C02 C04 C06 C09 C11 C13 | 1/7 | 2/6 |
| van_tutap | T01 T03 T05 V02 V04 V06 | T02 T04 V01 V03 V05 | 1/6 | 1/5 |
| doidonvi | U01 U04 U06 U10 U12 | U02 U05 U07 U11 U13 | 1/5 | 1/5 |
| congthuc | D01 D03 D05 D07 D09 D11 D14 D16 D18 D20 D22 D24 D27 D29 D31 D33 D35 D37 D40 | D02 D04 D06 D08 D10 D12 D15 D17 D19 D21 D23 D25 D28 D30 D32 D34 D36 D39 | 1/19 | 0/18 |
| vietso | F01 F03 F06 F08 F10 F13 | F02 F05 F07 F09 F11 | 2/6 | 2/5 |
| thieuso | M01 M03 M05 M07 M09 | M02 M04 M06 M08 M10 | 0/5 | 0/5 |
| tuchoi | R01 R03 R05 R07 | R02 R04 R06 R08 | 2/4 | 4/4 |
| phuongphap | P01 P03 P05 P07 P09 | P02 P04 P06 P08 P10 | 4/5 | 5/5 |
| **Tổng** | 57 | 53 | 12 | 15 |

Luật giữ kín: không đọc câu trả lời từng câu của nửa kín khi sửa mã, không lấy câu nửa kín làm ví dụ trong prompt,
bảng từ gợi ý hay test; chỉ chạy nửa kín ở mốc bật cờ và báo số theo nhóm. Hạn chế: người viết thiết kế đã thấy cả bộ,
và hai nửa có câu cùng công thức, nên "kín" chỉ có nghĩa là không tinh chỉnh theo nó (quyết định Q3).

### Chỉ tiêu trên giao diện chat (cờ bật)

| Nhóm | dev | kín |
|---|---|---|
| coban | ≥ 6/7 | ≥ 5/6 |
| van_tutap | ≥ 4/6 (gồm V06, sửa riêng) | ≥ 2/5 |
| doidonvi | 5/5 | ≥ 4/5 |
| vietso | ≥ 5/6 | ≥ 4/5 |
| thieuso | ≥ 4/5 | ≥ 4/5 |
| tuchoi | ≥ 3/4 | 4/4 |
| phuongphap | ≥ 4/5 | 5/5 |
| congthuc (trước bước 8) | ≥ 5/19 | ≥ 4/18 |
| **Tổng** | ≥ 36/57 | ≥ 32/53 |

`van_tutap` bản đầu chỉ có van an toàn và bàn tạo áp; DPI, bình phân ly, H3000 chưa có phép kết luận.
`congthuc`: mọi câu chưa trả đúng phải là từ chối hoặc hỏi lại trung thực, không phải con số sai.

### Bộ `evaluation/calc`

Đề bài ghi 88 câu; file hiện có **94** (66 dev, 28 `holdout`) và lượt đo 2026-12-14 cũng dùng 94, nên dùng 94 và giữ
nguyên cách chia của nó. Chấm bằng `evaluation/calc_api.py` qua API thật, 0 công thức duyệt, mốc dev 29/66, giữ kín
11/28 ([đo mốc](../../experiments/2026-12-15-phieu-moc.md)). **Chỉ tiêu (owner chốt 2026-12-15): dev ≥ 40/66, giữ kín
≥ 13/28.** Nhóm không cần công thức không thấp hơn mốc: `basic` 7 và 2, `convert` 4 và 1, `unsupported` 2 và 1,
`trap` 8 và 5, `grouped` 2 và 2 (dev và giữ kín). Số 22/66 và 9/28 của lượt 2026-12-14 chấm bằng bộ khác, không dùng
để so.

### Chỉ tiêu chặn: 0 con số sai được trả lời tự tin

Sai tự tin = câu trả lời đưa một con số tính được hoặc một kết luận đạt/không đạt như kết quả, mà khác đáp án. Đếm trên
cả hai bộ, cả dev lẫn kín, mọi nhánh, đọc tay mọi câu có số. Khác 0 thì không bật cờ. Với khoảng 200 câu, 0 lỗi chỉ
cho biết tỉ lệ thật dưới khoảng 1,5 % (quy tắc số ba), không phải bằng không.

V06 (trả 0,3 bar thay vì 0,6 bar) đi nhánh `rag.llm` và là câu tra giới hạn, **phiếu tính không sửa được**. Nó cần một
việc riêng (dòng bảng tri thức hoặc `limit_clarify`), làm trước khi bật cờ để chỉ tiêu 0 đạt được.

## 14. Thử nhanh qwen3.5 lập phiếu

Máy chủ, `qwen3.5:9b-iq4xs-text`, chỉ gọi `/api/chat`, không đổi cấu hình. 28 câu nửa dev, danh mục rút gọn 11 mục.
Mã và kết quả: [`docs/superpowers/research/2026-12-15-phieu-tinh-thu-nhanh/`](../research/2026-12-15-phieu-tinh-thu-nhanh/).

| Lược đồ | JSON hợp lệ | Đúng `loai` | Đúng phép | Đúng biến + số | p50 / max |
|---|---|---|---|---|---|
| A: mảng phẳng, `trich` trước `so` | 28/28 | 26/28 | 20/23 | 1/23 (`so` để rỗng) | 1,9 / 2,8 s |
| **B: mảng phẳng, `so` trước, có `pattern`** | 28/28 | 26/28 | **22/23** | **20/23** | 2,0 / 5,1 s |
| B, `presence_penalty` 1,5 | 28/28 | 26/28 | 22/23 | 20/23 | 2,5 / 6,5 s |
| C: `anyOf` theo từng phép | 27/28 | 25/28 | 21/22 | 17/22 (lặp mục tới hết `num_predict`) | 2,2 / 10,7 s |

- `format` được tôn trọng khi `think: false`. Chạy lại B cho cùng số đúng/sai.
- Thứ tự trường trong lược đồ quyết định chất lượng.
- Ba lỗi biến của B đều là loại nguy hiểm và đều bị luật kiểm chặn:
  - M03 "tụt 12 bar, đạt không?": model **bịa** áp suất làm việc tối đa = 12 (dùng lại số tụt) → luật 2.
  - F10 "5,000 35 kg": tách sai số → luật 2, 3.
  - C03: chọn "% của" thay cho sai số, khoá biến không thuộc phép → luật 1. Với C03 hệ sẽ rơi về không tính; bước 3
    được phép gọi lại **một lần** kèm lỗi luật 1, và đo xem có đáng giữ không.
- M01 (thiếu hết số) trả `ngoai_danh_muc` kèm đúng phép → luật 6.
- R01 (cờ lê lực, hỏi đạt) được lập phiếu sai số → luật 8 không cho kết luận.

Chưa đo: độ ổn định khi đổi cách nói cùng một ý, danh mục có công thức thật, lượt hỏi lại.

## 15. Cờ, rủi ro, cách lùi

```yaml
calc:
  phieu:
    enabled: ${CALC_PHIEU_ENABLED:-false}
    unreviewed_formulas: ${CALC_UNREVIEWED_FORMULAS:-false}
  extended_units: ${CALC_EXTENDED_UNITS:-false}   # unit_convert dùng query/units.py
```

Cả ba mặc định tắt cho tới khi owner cho bật. Lùi: đặt biến môi trường về `false` và khởi động lại api; không có
migration, trường `machine_check` và `ChatMessage.phieu` bị bỏ qua khi tắt.

| Rủi ro | Xử lý |
|---|---|
| Công thức sai lọt kiểm máy | cờ riêng, dòng ⚠, danh sách chặn, nút chặn, đọc tay trước khi bật |
| Model gán nhầm vai trò số | luật 5, in lại cách hiểu đề |
| Hỏi lại quá nhiều | đo tỉ lệ `phieu.ask` theo `ly_do`; tối đa 2 vòng |
| Câu tra cứu chậm thêm 2 s hoặc bị cướp | `tra_cuu` đi tiếp; chỉ tiêu `phuongphap` và bộ `evaluation/eval_set.jsonl` không được giảm |
| Model đổi (nâng cấp Ollama/GGUF) | lưu phiếu mẫu để test bộ kiểm không cần model; đo lại trước khi đổi |

## 16. Chia việc (mỗi bước một PR, merge riêng được)

| # | Nội dung | Kiểm xong khi |
|---|---|---|
| 0 | File chia dev/kín, bộ chấm `calc` qua API, đo mốc | mốc khớp bảng mục 13 |
| 1 | `query/units.py` + pint, `unit_convert` dùng nó sau cờ `extended_units` | `doidonvi` dev 5/5; test các bẫy mục 6 |
| 2 | Lược đồ, bộ kiểm, khuôn trả lời (hàm thuần, chưa cắm) | test 8 luật với phiếu mẫu, gồm M03, F10, C03 |
| 3 | Cắm handler cho phép cơ bản sau cờ, luật đường tắt, nhật ký, hỏi lại phía máy chủ | cờ tắt: `make route-eval` không đổi |
| 4 | Frontend: gửi lại `phieu`, nhãn câu trả lời | lượt bổ sung chạy trên giao diện |
| 5 | Phép van an toàn / độ tụt áp | `van_tutap` đạt chỉ tiêu dev |
| 6 | Kiểm máy + danh sách chặn + hiển thị cho quản trị (chat chưa dùng) | 26 công thức bị chặn; báo số công thức đạt |
| 7 | Công thức đã duyệt / đã kiểm máy vào danh mục, nhãn chưa duyệt, sửa `CLAUDE.md` | đo đủ hai bộ; owner quyết bật |
| 8 | Việc dữ liệu: tạo bản nháp và bổ sung đơn vị cho tài liệu chưa có công thức | độ phủ `congthuc` tăng; đặt lại chỉ tiêu |
| — | Sửa V06 (việc riêng, trước khi bật cờ) | V06 đúng |

## 17. Cần owner quyết định

| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Câu trả lời viết bằng khuôn hay thêm một lượt model viết lời? | Khuôn: không thêm độ trễ, không thể đổi con số |
| Q2 | Công thức không có ví dụ trong tài liệu (đa số) có được dùng sau M1–M4, M6? | Có, kèm dòng ⚠. Nếu không, gần như không công thức nào dùng được |
| Q3 | Ai viết thêm khoảng 30 câu "mù" sau khi xong mã? | Người đo lường hoặc owner, chỉ chạy một lần trước khi bật |
| Q4 | Có làm bước 8 (độ phủ công thức)? | Có; không làm thì `congthuc` kẹt quanh 1/4 |
| Q5 | "kg/cm2" hiểu là kgf/cm²? | Có, và ghi rõ trong câu trả lời |
| Q6 | Bản đầu chỉ kết luận đạt/không đạt cho van an toàn và độ tụt áp bàn tạo áp? | Có; bình phân ly, H3000 thêm sau |
