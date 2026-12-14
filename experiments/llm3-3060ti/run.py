"""Hỏi cases.jsonl qua /api/chat/stream (API thật), ghi câu trả lời, nguồn, thời gian; chạy tiếp được.

python run.py <url> <token-file> <out.jsonl>
"""
import json, sys, time
from pathlib import Path

import requests

url, token, out = sys.argv[1], Path(sys.argv[2]).read_text().strip(), Path(sys.argv[3])
cases = [json.loads(x) for x in (Path(__file__).parent / "cases.jsonl").read_text(encoding="utf-8").splitlines()]
done = set()
if out.exists():
    done = {r["row"] for r in map(json.loads, out.read_text(encoding="utf-8").splitlines()) if "error" not in r}
for i, c in enumerate(cases, 1):
    if c["row"] in done:
        continue
    rec, start = {"row": c["row"], "start": time.time()}, time.monotonic()
    try:
        with requests.post(f"{url}/api/chat/stream", json={"message": c["q"], "history": [], "mode": "auto"},
                           headers={"Authorization": f"Bearer {token}"}, stream=True, timeout=900) as resp:
            resp.raise_for_status()
            for raw in resp.iter_lines():
                if not raw.startswith(b"data:"):
                    continue
                ev = json.loads(raw[5:])
                if ev.get("type") == "delta":
                    rec.setdefault("ttft_s", round(time.monotonic() - start, 2))
                elif ev.get("type") == "error":
                    raise RuntimeError(ev.get("text"))
                elif ev.get("type") == "done":
                    rec["answer"] = ev.get("answer")
                    rec["sources"] = [{k: s.get(k) for k in ("index", "file_stem", "section_path", "parent_text")} for s in ev.get("sources") or []]
                    rec.update({k: ev[k] for k in ("route", "family") if k in ev})
        if "answer" not in rec:
            raise RuntimeError("không có sự kiện done")
    except (RuntimeError, requests.RequestException) as exc:
        rec["error"] = str(exc)
    rec["elapsed_s"] = round(time.monotonic() - start, 2)
    with out.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"{i}/{len(cases)} {c['row']} {rec['elapsed_s']}s {rec.get('error', '')}", flush=True)
