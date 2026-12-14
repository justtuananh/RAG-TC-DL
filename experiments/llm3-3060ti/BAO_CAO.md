# So sánh 3 LLM trên máy chủ thật (RTX 3060 Ti 8 GB, stack PR #15), 2026-12-14

## Kết luận

**Giữ `qwen3.5:9b-iq4xs-text`.** Ba model ngang nhau trong sai số (đúng 264 / 267 / 269 trên 278 câu trong phạm vi).

- So với **Q4_K_M**: IQ4_XS từ chối nhầm thêm 3 câu (p67, p105, g121) và đúng hơn 1 câu (p26, Q4 đưa số sai). Q4_K_M không vừa cùng embedding + reranker trên GPU: embedding phải xuống CPU.
- So với **qwen2.5:7b**: 9B hơn 7 câu, thua 4. Khác biệt đáng kể là kiểu lỗi: 7B đưa **câu sai trông như đúng** ở 3 câu do LLM (p3, p26, b63), IQ4_XS 0 câu (nó từ chối), Q4_K_M 1 câu.
- Điểm yếu của IQ4_XS: từ chối nhầm nhiều nhất (6 so với 3 và 2).

## Chất lượng (284 câu, qua `/api/chat/stream`, vai viewer)

| | qwen2.5:7b | 9B IQ4_XS | 9B Q4_K_M |
|---|---|---|---|
| Đúng | 264 | 267 | 269 |
| Một phần | 7 | 3 | 3 |
| Sai | 5 | 2 | 3 |
| Từ chối nhầm | 2 | 6 | 3 |
| Từ chối đúng (6 câu ngoài phạm vi / không tính được) | 6 | 6 | 6 |
| Số liệu vàng có trong câu trả lời (trung bình) | 0,952 | 0,960 | 0,966 |

| Đúng theo bộ | qwen2.5:7b | IQ4_XS | Q4_K_M |
|---|---|---|---|
| 100 câu diễn đạt lại | 96 | 98 | 99 |
| gold33 (đúng + từ chối đúng) | 31 | 30 | 31 |
| 150 câu của bộ 500 | 142 | 144 | 144 |
| "Câu 121" (dòng 121 bộ 500; câu id 121 của gold33 là `g121` bên dưới) | đúng | đúng | đúng |

## Câu khác nhau và lý do

D đúng, P một phần, S sai, R từ chối nhầm. Thứ tự: 7B / IQ4_XS / Q4_K_M.

| Câu | Nội dung | Điểm | Lý do |
|---|---|---|---|
| p26 | DN 50–65, > 63 bar, thử thủy tĩnh bao lâu (đúng: 4 phút) | S D S | 7B nói 2 phút; Q4 chỉ đọc cột 40–63 bar của Bảng 3 |
| p3 | Ba chế độ kiểm định | S D D | 7B liệt kê 3 bước kiểm tra |
| p67 | Mức tăng áp tối đa (20 %) | P R D | 7B đúng số nhưng gán sai tài liệu, chép đoạn lạc đề; IQ4 từ chối |
| p105 | Mức sụt áp sau 5 phút (5 %) | D R D | IQ4 từ chối |
| g121 | "Van lò hơi loại nhỏ nhất giữ áp bao lâu" (2 phút) | D R D | IQ4 từ chối câu hỏi nói đời thường |
| p111 | Dải đo áp kế pít tông khí | P D D | 7B thiếu áp suất tương đối |
| g112 | Độ kín, sai số, độ chênh áp | P D D | 7B bỏ mức chung 7 % |
| b115 | Độ tụt áp tính từ gì | P D D | 7B thiếu "áp suất kiểm tra" |
| b200 | Yêu cầu bộ phận chỉ thị | P D D | 7B thiếu nét chữ, mặt kính, kim |
| b274 | Sai số phép đo thời gian quay tự do (± 10 s) | R D D | 7B nói tài liệu không nêu |
| b63 | Yêu cầu phòng kiểm định | S R R | 7B trả lời lạc đề, 9B từ chối |
| g133 | Cách tính diện tích hiệu dụng (công thức 10) | D P P | 9B trình bày công thức áp suất chuẩn thay vì công thức (10) |
| b168 | ĐKĐBĐ kiểu A | D R R | chỉ 7B đưa được công thức |

### Lỗi chung của cả ba (do đường ống, không do LLM)

| Câu | Lỗi |
|---|---|
| b175 "Chu kỳ kiểm định của áp kế pít tông" | nhánh tất định trả riêng H3000 (01 năm); bộ đề chờ 02 năm (1.159). Câu hỏi mơ hồ, đáng ra nêu cả hai |
| b199 "Kiểm tra bên ngoài áp kế chuẩn gồm gì" | nhánh liệt kê danh mục bắt nhầm, trả danh sách 7 tài liệu |
| g113 | in mục 5 nguyên văn, thiếu vế thời gian thử 2 phút |
| b169 "hệ số phủ k" | đổ công thức của nhiều tài liệu, không nêu k = 2 cho ĐKĐBĐ mở rộng |
| b5 "Cơ quan nào biên soạn 1.061" | cả ba từ chối: truy hồi không lấy được dòng đó |

## VRAM và thời gian

| | qwen2.5:7b | IQ4_XS | Q4_K_M |
|---|---|---|---|
| LLM (MiB, 100 % GPU) | 4890 | 4844 | 5282 |
| Embedding | GPU (1372) | GPU (1292) | **CPU** (không đủ 1536 MiB trống) |
| Reranker | GPU | GPU | GPU |
| VRAM đỉnh (MiB / 8192) | 7554 | 7508 | 6806 |
| Mọi câu: trung vị / p90 (s) | 3,4 / 7,6 | 3,5 / 8,1 | 3,9 / 8,4 |
| 195 câu có LLM sinh: trung vị / p90 (s) | 3,5 / 9,2 | 3,8 / 9,6 | 4,4 / 10,3 |
| Token đầu tiên, trung vị (s) | 1,6 | 1,9 | 2,4 |

"Câu có LLM sinh" = câu có ít nhất hai model trả lời khác chữ. Câu đầu mỗi lượt mất 71–92 s (nạp lười sau khi dựng lại container), không do model.
Không lượt nào có cảnh báo prompt sát `num_ctx`; không câu nào lỗi.

## Cách đo và giới hạn

- Đổi model bằng `OLLAMA_MODEL`, dựng lại theo thứ tự Ollama, reranker, embedding, api (`swap.sh`). Embedding, reranker, index, config, seed giữ nguyên, nên 7B cũng chạy với `presence_penalty` 1,5 (cấu hình hiện tại, khác lúc 7B còn triển khai).
- Đo qua một API phụ (`qtkd-eval-api`, cùng image/env/mount, chỉ mở `127.0.0.1:8098`, khoá JWT riêng, tài khoản `test_viewer`); đã xoá sau khi đo. Image trùng mã PR.
- Lịch sử hội thoại rỗng; mỗi câu một lượt.
- Lượt IQ4_XS dùng cho bảng này chạy lúc máy rảnh. Lượt đầu chạy song song với worker Bước 2 (`iq4xs_tai_song_song.jsonl`): 22/284 câu khác chữ dù nguồn trích giống hệt, seed và temperature 0. Vậy **seed cố định không bảo đảm câu trả lời lặp lại** khi có tải song song; các câu đã chấm tay không đổi điểm.
- Lượt 7B và Q4 chạy sau khi các container `qtkd-route-*` đã xoá. Máy vẫn có tải CPU của dịch vụ khác (load ~3 trên 16 nhân).
- Chấm: tự động theo số liệu và từ khoá vàng, rồi **chấm tay mọi câu có ít nhất một model không đạt** (`grades.tsv`). Câu cả ba đạt tự động không đọc lại, nên có thể còn lỗi thừa ý chưa thấy.
- Chấm tay do Claude, không phải kiểm định viên. Chênh vài câu trên 278 không có ý nghĩa thống kê.
- Model phân loại Quyet không có trong `models/` (giống stack thật).

## Tệp
`cases.jsonl`, `run.py`, `swap.sh`, `measure.sh`, `score.py`, `perf.py`, `show.py`, `grades.tsv`, `diem.txt`; câu trả lời thô `*.jsonl`, `vram_*.csv`, `ps_*.txt` (để cục bộ).

## Thử giao diện thật (`:3000`, Playwright, model IQ4_XS)

| Bước | Kết quả |
|---|---|
| Đăng nhập viewer và admin | Được |
| Tra bảng (DN ≤ 50, đến 40 bar) | Đúng: 2 phút, có trích nguồn |
| RAG (van an toàn là gì; chu kỳ 1.159) | Đúng, có trích nguồn |
| "Chênh lệch giữa 10,2 bar và 10 bar là bao nhiêu" | Đúng: 0,2 bar (admin thấy thêm link công thức chờ duyệt) |
| Nút "Tính toán": trung bình cộng 3 số | Đúng: 10,3 bar |
| "Sai số giữa 10,2 bar và 10 bar" | **Không tính**: hỏi thường thì trả "không tìm thấy" kèm một ý về H3000; thêm chữ "Tính" thì trả hướng dẫn mở bộ tính |
| Admin tải PDF thử 1 trang, xử lý, hỏi lại, xoá | Được: sẵn sàng, trả lời đúng "37 min", xoá sạch |
| VRAM lúc xử lý PDF | đỉnh 7428 MiB, LLM vẫn 100 % GPU, không CUDA OOM, không lỗi 500 ở embedding |

- **Lỗi đã sửa (`frontend/nginx.conf`)**: sau khi container `api` được tạo lại và đổi IP, giao diện trả **502** tới khi khởi động lại frontend (nginx giữ IP cũ). Đã kiểm bằng cách ép đổi IP: còn 200. Image `qtkd-frontend:local` đã dựng lại và triển khai; image cũ là `qtkd-frontend:pre-nginx-fix`.
- **Chưa sửa (có từ trước PR #15)**: cách hỏi "sai số giữa A và B" không nằm trong phép tính tất định (`query/basic_calc.py` chỉ nhận "chênh lệch", "hiệu").
- **PDF rất chậm**: 1 trang cần OCR mất **413 s** vì Marker chạy trên CPU (container `api` không có GPU). Không tranh VRAM, nhưng PDF nhiều trang sẽ mất hàng giờ.
- Thử VRAM mới ở mức 1 trang (vài chunk). Mức nặng hơn đã đo khi triển khai: index 2494 chunk song song 6 câu hỏi, đỉnh 7682 MiB (`docs/GPU_8GB.md`).
- Dọn dẹp: kho tệp giống hệt trước khi thử (md5), Qdrant 2494 điểm, 17 tài liệu, sổ công thức 195. Hai tài khoản `zz-test-admin`, `zz-test-viewer` đã xoá khỏi DB, kèm 3 dòng `audit_log` của chính lượt thử (khoá ngoại).

Ảnh chụp: `ui/01…20.png` (để cục bộ).
