"""python3 show.py <row> [...]: in đầy đủ câu trả lời của 3 model."""
import json, re, sys
from pathlib import Path
H = Path(__file__).parent
for row in sys.argv[1:]:
    seen = []
    for f in ("q25_7b", "iq4xs_tai_song_song", "q4km"):
        r = next(x for x in map(json.loads, (H / f"{f}.jsonl").open(encoding="utf-8")) if x["row"] == row)
        t = re.sub(r"\n+", " / ", re.split(r"\n\s*(?:\*\*)?Nguồn:", r["answer"])[0])
        print(f"##{row} {f[:6]}: " + ("(như trên)" if t in seen else t[:1800]))
        seen.append(t)
