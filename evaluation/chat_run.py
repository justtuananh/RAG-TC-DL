"""Gửi một bộ câu hỏi qua ``/api/chat/stream`` và ghi câu trả lời ra JSONL (chạy tiếp được).

    python -m evaluation.chat_run --cases evaluation/paraphrase_set.jsonl --out out.jsonl [--repeat 5] [--url U]

``--token-file`` chứa token đăng nhập (bỏ qua khi ``auth.enabled=false``). Không chấm đúng/sai:
chỉ ghi ``{row, rep, q, gold, answer, route, family, elapsed_s}`` và đếm câu đổi câu trả lời giữa các lần.
"""

from __future__ import annotations

import argparse
import json
import time
from collections.abc import Callable, Iterable
from pathlib import Path

import requests


def done_event(lines: Iterable[bytes]) -> dict:
    """Sự kiện ``done`` của một luồng SSE; sự kiện ``error`` ném RuntimeError."""
    for raw in lines:
        if not raw.startswith(b"data:"):
            continue
        event = json.loads(raw[5:].decode("utf-8"))
        if event.get("type") == "error":
            raise RuntimeError(event.get("text", "lỗi không rõ"))
        if event.get("type") == "done":
            return event
    raise RuntimeError("Không nhận được sự kiện done")


def http_ask(url: str, token: str | None = None) -> Callable[[str], dict]:
    headers = {"Authorization": f"Bearer {token}"} if token else {}

    def ask(question: str) -> dict:
        body = {"message": question, "history": [], "mode": "auto"}
        with requests.post(
            f"{url}/api/chat/stream", json=body, headers=headers, stream=True, timeout=900
        ) as resp:
            resp.raise_for_status()
            return done_event(resp.iter_lines())

    return ask


def run(cases: list[dict], out: Path, *, repeat: int, ask: Callable[[str], dict]) -> list:
    """Hỏi từng câu ``repeat`` lượt (bỏ lượt đã ghi trong ``out``); trả các ``row`` có câu trả lời khác nhau."""
    records = []
    if out.exists():
        records = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    done = {(r["row"], r["rep"]) for r in records if "error" not in r}
    for rep in range(repeat):
        for i, case in enumerate(cases, 1):
            if (case["row"], rep) in done:
                continue
            record = {"row": case["row"], "rep": rep, "q": case["q"], "gold": case.get("gold")}
            started = time.monotonic()
            try:
                event = ask(case["q"])
                record.update(
                    answer=event.get("answer"),
                    route=event.get("route"),
                    family=event.get("family"),
                )
            except (RuntimeError, requests.RequestException) as exc:
                record["error"] = str(exc)
            record["elapsed_s"] = round(time.monotonic() - started, 1)
            records.append(record)
            with out.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            print(f"[{rep + 1}/{repeat}] {i}/{len(cases)} row {case['row']} {record['elapsed_s']}s")
    answers: dict = {}
    for record in records:
        if "error" not in record:
            answers.setdefault(record["row"], set()).add(record["answer"])
    return [case["row"] for case in cases if len(answers.get(case["row"], ())) > 1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cases", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--token-file", type=Path)
    args = ap.parse_args()
    token = args.token_file.read_text().strip() if args.token_file else None
    lines = args.cases.read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip()]
    ask = http_ask(args.url, token)
    unstable = run(cases, args.out, repeat=args.repeat, ask=ask)
    if args.repeat > 1:
        print(f"Câu không ổn định: {len(unstable)}/{len(cases)} {unstable}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
