"""Gộp bộ câu đo: 100 câu diễn đạt lại + 33 gold + 150 câu của bộ 500 (như BAO_CAO 2026-12-13) + dòng 121 của bộ 500."""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PREV = Path(sys.argv[1])  # experiments/qwen35-8gb/data/questions.jsonl
read = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]

cases = [{"row": f"p{c['row']}", "set": "para100", "q": c["q"], "gold": c["gold"]} for c in read(ROOT / "evaluation/paraphrase_set.jsonl")]
for x in read(PREV):
    key = f"g{x['id']}" if x["set"] == "gold33" else x["id"]
    cases.append({**x, "row": key, "q": x["question"], "gold": x["gold_answer"]})
cases.append({"row": "x121", "set": "cau121", "q": "Sau khi kiểm định không đạt, bình phân ly được xử lý thế nào?",
              "gold": "Cấp Biên bản kiểm định; ghi kết luận vào lý lịch phương tiện đo; xóa bỏ Tem kiểm định cũ (nếu có)."})
assert len({c["row"] for c in cases}) == len(cases)
(HERE / "cases.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
print(len(cases))
