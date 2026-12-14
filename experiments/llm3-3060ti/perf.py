"""Thời gian (trung vị, p90), VRAM đỉnh, tải máy, độ lặp lại. "Câu dùng LLM" = câu có ít nhất 2 model trả lời khác nhau."""
import json, re, statistics as st
from pathlib import Path
H = Path(__file__).parent
read = lambda f: {r["row"]: r for r in map(json.loads, (H / f"{f}.jsonl").open(encoding="utf-8"))}
runs = {m: read(m) for m in ("q25_7b", "iq4xs", "q4km")}
llm = [k for k in runs["iq4xs"] if len({runs[m][k]["answer"] for m in runs}) > 1]
p90 = lambda xs: sorted(xs)[int(0.9 * (len(xs) - 1))]
print("cau dung LLM", len(llm), "/", len(runs["iq4xs"]))
for m, r in runs.items():
    for name, keys in (("tat ca", list(r)), ("LLM", llm)):
        t = [r[k]["elapsed_s"] for k in keys]
        f = [r[k]["ttft_s"] for k in keys if "ttft_s" in r[k]]
        print(m, name, "med %.1f p90 %.1f max %.1f" % (st.median(t), p90(t), max(t)), "ttft med %.1f" % st.median(f))
    rows = [x.split(",") for x in (H / f"vram_{m}.csv").read_text().split()if x]
    lines = [l.split(",") for l in (H / f"vram_{m}.csv").read_text().splitlines()]
    peak = max(lines, key=lambda l: int(l[1]))
    print(m, "vram peak", peak[1], "procs", peak[4], "load med", st.median(float(l[3]) for l in lines))
old = read("iq4xs_tai_song_song")
diff = [k for k in old if old[k]["answer"] != runs["iq4xs"][k]["answer"]]
print("iq4xs lap lai khac:", len(diff), diff)
