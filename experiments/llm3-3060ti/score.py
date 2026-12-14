"""Chấm sơ bộ tự động + gộp chấm tay (grades.tsv) cho 3 model; in bảng tổng hợp.

python3 score.py [--review]   # --review: in các câu cần chấm tay
Nhãn: D đúng, P một phần, S sai, R từ chối nhầm, T từ chối đúng.
"""
import json, re, statistics as st, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
SUF = {"iq4xs": "_tai_song_song"} if "--shared" in sys.argv else {}
MODELS = [m for m in ("q25_7b", "iq4xs", "q4km") if (HERE / f"{m}{SUF.get(m, '')}.jsonl").exists()]
REFUSAL = "không tìm thấy thông tin này trong các tài liệu"
STOP = set("là của và các có được trong theo cho khi ở tại với một những này đó thì phải không bao nhiêu nào gì qtkđ qtkd".split())
read = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
cases = read(HERE / "cases.jsonl")
ans = {m: {r["row"]: r for r in read(HERE / f"{m}{SUF.get(m, '')}.jsonl")} for m in MODELS}


def nums(s):
    s = re.sub(r"\[\d+\]|QTK[ĐD]\s*[\d.]+\s*[: ]\s*\d{4}", " ", s)
    s = re.sub(r"(?<=\d)[  ](?=\d{3}\b)", "", s)
    return {x.replace(",", ".") for x in re.findall(r"\d+(?:[.,]\d+)*", s)}


def words(s):
    return {w for w in re.findall(r"[^\W\d_]{2,}", s.lower()) if w not in STOP}


def body(a):
    return re.split(r"\n\s*(?:\*\*)?Nguồn:", a or "")[0].strip()


def auto(case, rec):
    a = rec.get("answer") or ""
    refused = REFUSAL in a.lower()
    if case.get("must_refuse"):
        return ("T" if refused else "S"), None
    g, b = case["gold"], body(a)
    gn, gw = nums(g), words(g)
    nr = len(gn & nums(b)) / len(gn) if gn else None
    if refused and len(b) < 200:
        return "R", nr
    wr = len(gw & words(b)) / len(gw) if gw else 1.0
    if (nr is None or nr == 1) and wr >= 0.6:
        return "D", nr
    return ("P" if wr >= 0.4 or (nr or 0) >= 0.5 else "S"), nr


manual = {}
if (HERE / "grades.tsv").exists():
    for line in (HERE / "grades.tsv").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            row, g, *note = line.split("\t")
            manual[row] = (g, note[0] if note else "")
results = {}
for c in cases:
    out = {}
    for i, m in enumerate(MODELS):
        label, nr = auto(c, ans[m][c["row"]])
        if c["row"] in manual:
            label = manual[c["row"]][0][i]
        out[m] = (label, nr)
    results[c["row"]] = out

if "--review" in sys.argv:
    only = sys.argv[sys.argv.index("--review") + 1:]
    for c in cases:
        r = results[c["row"]]
        texts = [body(ans[m][c["row"]].get("answer")) for m in MODELS]
        need = any(x[0] not in "DT" for x in r.values())
        if need and len(set(texts)) >= 1 and c["row"] not in manual and (not only or c["set"] in only):
            print(f"\n=== {c['row']} [{''.join(r[m][0] for m in MODELS)}] {c['q']}\nVÀNG: {c['gold']}")
            seen = {}
            for m, t in zip(MODELS, texts):
                if t in seen:
                    print(f"-- {m}: như {seen[t]}")
                else:
                    seen[t] = m
                    print(f"-- {m}: {' '.join(t.split())[:420]}")
    sys.exit()

groups = {"para100": ["para100"], "gold33": ["gold33"], "bo500 (150)": ["bo500"], "câu 121": ["cau121"], "TẤT CẢ": ["para100", "gold33", "bo500", "cau121"]}
for name, sets in groups.items():
    rows = [c for c in cases if c["set"] in sets]
    print(f"\n## {name} (n={len(rows)})")
    for m in MODELS:
        k = Counter(results[c["row"]][m][0] for c in rows)
        nr = [results[c["row"]][m][1] for c in rows if results[c["row"]][m][1] is not None]
        print(m, {x: k[x] for x in "DPSRT"}, "số vàng %.3f" % st.mean(nr) if nr else "")
