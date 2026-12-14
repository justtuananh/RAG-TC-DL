"""Gửi một bộ câu hỏi qua ``/api/chat/stream`` và ghi câu trả lời ra JSONL (chạy tiếp được).

    python -m evaluation.chat_run --cases evaluation/paraphrase_set.jsonl --out out.jsonl [--repeat 5] [--url U]
    python -m evaluation.chat_run --cases tests/unit/api/route_cases.jsonl --out routes.jsonl --check-routes

``--token-file`` chứa token đăng nhập (bỏ qua khi ``auth.enabled=false``). Không chấm đúng/sai:
chỉ ghi ``{row, rep, q, gold, answer, route, family, elapsed_s}`` và đếm câu đổi câu trả lời giữa các lần.

``--check-routes`` so nhánh máy chủ đã đi với ``route`` của từng câu; câu có ``stub`` (nhánh cần dữ liệu giả,
chỉ kiểm được ở ``tests/unit/api/test_answer_router.py``) được bỏ qua.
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

    def ask(question: str, mode: str = "auto") -> dict:
        body = {"message": question, "history": [], "mode": mode}
        with requests.post(
            f"{url}/api/chat/stream", json=body, headers=headers, stream=True, timeout=900
        ) as resp:
            resp.raise_for_status()
            return done_event(resp.iter_lines())

    return ask


def _numbered(cases: list[dict]) -> list[dict]:
    """Câu không có ``row`` lấy số thứ tự trong tệp."""
    return [{"row": i, **case} for i, case in enumerate(cases, 1)]


def check_routes(cases: list[dict], out: Path) -> tuple[list[tuple], int]:
    """(các câu đi sai nhánh: ``(row, mong đợi, thực tế)``, số câu đã so). "rag" nhận mọi nhánh phụ ``rag.*``."""
    got = {}
    for line in out.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        if "error" not in record:
            got[record["row"]] = record.get("route")
    wrong, checked = [], 0
    for case in _numbered(cases):
        if case.get("stub") or not case.get("route"):
            continue
        checked += 1
        actual = got.get(case["row"])
        family = actual.split(".")[0] if case["route"] == "rag" and actual else actual
        if family != case["route"]:
            wrong.append((case["row"], case["route"], actual))
    return wrong, checked


def run(cases: list[dict], out: Path, *, repeat: int, ask: Callable[[str], dict]) -> list:
    """Hỏi từng câu ``repeat`` lượt (bỏ lượt đã ghi trong ``out``); trả các ``row`` có câu trả lời khác nhau."""
    records = []
    if out.exists():
        records = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    done = {(r["row"], r["rep"]) for r in records if "error" not in r}
    cases = _numbered(cases)
    for rep in range(repeat):
        for i, case in enumerate(cases, 1):
            if (case["row"], rep) in done:
                continue
            record = {"row": case["row"], "rep": rep, "q": case["q"], "gold": case.get("gold")}
            started = time.monotonic()
            try:
                mode = case.get("mode", "auto")
                event = ask(case["q"]) if mode == "auto" else ask(case["q"], mode)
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
    ap.add_argument("--check-routes", action="store_true")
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
    if args.check_routes:
        wrong, checked = check_routes(cases, args.out)
        print(f"Đúng nhánh: {checked - len(wrong)}/{checked} (sai: {wrong})")
        return 1 if wrong else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
