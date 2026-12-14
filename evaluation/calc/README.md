# Bộ đánh giá tính toán theo công thức

| File | Nội dung |
|---|---|
| `formulas.json` | công thức chuẩn: `key, doc` (file_stem), `section`, `latex` (nguyên văn trong Markdown; rỗng = quy định bằng lời), `title, expression` (cú pháp `formula_lab.engine`), `unit, variables` |
| `cases.jsonl` | mỗi dòng: `id, split` (`dev`/`holdout`), `cat, formula` (khoá công thức, `null` = phép cơ bản / quy đổi / bẫy), `type` (`value, ask, invalid, unsupported, none`), `q, inputs` ({biến: [số, đơn vị]}), `expected` (tính tay, theo đơn vị của công thức; phép cơ bản theo đơn vị người hỏi), `history` |

```bash
# công thức tài liệu -> bản nháp của hệ (không cần dịch vụ)
python -m evaluation.calc_eval extraction --docs build/spike_a
# câu hỏi có số liệu -> luồng chat thật (cần Ollama cho bước trích số; --cache để đo lại nhanh)
python -m evaluation.calc_eval chat --cache /tmp/llm.json --out /tmp/kq.jsonl [--split holdout] [--ids D01,D02]
```

Kết quả chung của một câu: `dung`, `hoi_lai`, `bo_sot` (cần tính mà rơi về tài liệu / hướng dẫn),
`khop_nham`, `thua_cong_thuc` (đúng nhưng tính thêm công thức khác), `khong_nguon` (đúng số, không có công thức và
nguồn), `sai`.

Không chỉnh mẫu nhận diện theo câu `holdout`. Thêm công thức: chép `latex` nguyên văn từ Markdown, tính tay đáp án.
