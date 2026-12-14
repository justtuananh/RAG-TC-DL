"""Cổng nghiệm thu bảng tri thức: chấm tất định theo mã dòng (không cần LLM, Ollama hay embedding).

    python -m evaluation.kb_eval [--repeat 5] [--cases F ...] [--answers O]

Mỗi câu của ``evaluation/kb_*.jsonl``: ``{q, expect: "fact"|"ask"|"pass", fact_ids, must_contain?}``.
``khớp nhầm`` = trả lời bằng dòng ngoài ``fact_ids``, trả lời khi ``expect=pass``, hỏi lại thay vì trả lời
sai ô, hoặc thiếu chuỗi bắt buộc; ``phủ`` = số câu ``fact`` được trả đúng. ``pass`` (để nhánh sau) không
bao giờ là khớp nhầm. Chạy thêm các câu kiểm thử của chính bảng (``kb_test``).

``--answers``: chấm các câu trả lời đã ghi sẵn (``{q, ids, behavior, answer}``) thay vì hỏi bảng, để so
với một bản mã khác.
"""

from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

from core.settings_loader import REPO_ROOT, get_settings, overridden
from query import kb_answer

CASE_FILES = ("kb_regression.jsonl", "kb_adversarial.jsonl", "kb_heldout.jsonl")


def expected_behavior(text: str) -> str:
    t = text.lower()
    if t.startswith("hỏi lại"):
        return "ask"
    if "ngoài phạm vi" in t:
        return "out_of_range"
    if t.startswith("tra"):
        return "answer"
    return "pass"  # chuyển biểu mẫu công thức / không dùng bảng: nhánh sau xử lý


def grade(case: dict, got: dict | None) -> str:
    """``dung`` | ``khop_nham`` | ``bo_qua`` (đáng trả lời nhưng để nhánh sau) cho một câu."""
    if got is None:
        return "dung" if case["expect"] == "pass" else "bo_qua"
    expect = case["expect"]
    if expect == "pass" or not set(got["ids"]) <= set(case["fact_ids"]):
        return "khop_nham"
    if got["behavior"] == "ask":
        return "dung" if expect == "ask" else "bo_qua"  # hỏi lại: không nói sai, nhưng chưa trả lời
    if expect == "ask" or case.get("must_contain", "") not in got["answer"]:
        return "khop_nham"
    return "dung"


def ask_table(question: str) -> dict | None:
    a = kb_answer.try_kb_answer(question)
    if a is None:
        return None
    body = a.text.split("\n\nNguồn")[0]
    return {"ids": a.fact_ids, "behavior": a.behavior, "answer": body, "text": a.text}


def run_cases(name: str, cases: list[dict], ask, repeat: int) -> int:
    """In kết quả một bộ; trả số câu khớp nhầm cộng số câu không ổn định."""
    counts = {"dung": 0, "khop_nham": 0, "bo_qua": 0}
    wrong, unstable, slowest, answered, covered = [], 0, 0.0, 0, 0
    for case in cases:
        started = time.monotonic()
        got = ask(case["q"])
        slowest = max(slowest, time.monotonic() - started)
        unstable += any(ask(case["q"]) != got for _ in range(repeat - 1))
        answered += got is not None
        result = grade(case, got)
        counts[result] += 1
        covered += result == "dung" and case["expect"] != "pass"
        if result == "khop_nham":
            wrong.append((case, got))
    table = sum(c["expect"] != "pass" for c in cases)
    print(
        f"\n{name}: {len(cases)} câu | dùng bảng {answered} | khớp nhầm {len(wrong)} | "
        f"phủ {covered}/{table} | không ổn định {unstable} | chậm nhất {slowest * 1000:.0f} ms"
    )
    for case, got in wrong:
        print(f"  NHẦM {got['ids']} (mong {case['expect']} {case['fact_ids']}) | {case['q']}")
    return len(wrong) + unstable


def run_kb_tests(repeat: int) -> tuple[int, int]:
    bundles = (
        kb_answer._bundles_from_db()
        if get_settings().kb.source == "db"
        else kb_answer._bundles_from_files()
    )
    tests = [t for b in bundles for t in b.get("tests", [])]
    ok = 0
    for t in tests:
        got = ask_table(t["question"])
        behavior = got["behavior"] if got else "pass"
        want = expected_behavior(t["behavior"])
        codes = set(re.findall(r"\d{4}-\d{2}", t["codes"]))
        good = behavior == want and (want == "pass" or set(got["ids"]) <= codes)
        good = good and all(ask_table(t["question"]) == got for _ in range(repeat - 1))
        ok += good
        if not good:
            print(f"  kb_test {t['tt']:>2} [{want}->{behavior}] | {t['question']}")
    return ok, len(tests)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=5)
    ap.add_argument("--cases", type=Path, nargs="*")
    ap.add_argument("--answers", type=Path)
    args = ap.parse_args()
    paths = args.cases or [REPO_ROOT / "evaluation" / f for f in CASE_FILES]
    ask = ask_table
    if args.answers:
        recorded = {}
        for line in args.answers.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            recorded[r["q"]] = {k: r[k] for k in ("ids", "behavior", "answer")}
        ask = recorded.get
    # Đo bảng kể cả khi chat đang tắt nó (kb.enabled=false). Độ tương đồng chỉ ghi nhật ký, không đổi câu
    # trả lời: thay bằng 0 để bộ đo không cần dịch vụ nhúng.
    similarities = kb_answer._similarities
    kb_answer._similarities = lambda text, phrases: [0.0] * len(phrases)
    try:
        with overridden({"kb.enabled": True}):
            kb_answer.load_kb.cache_clear()
            kb = kb_answer.load_kb()
            print(f"Dòng dùng được: {len(kb.facts)}; lỗi kiểm tra lúc nạp: {len(kb.problems)}")
            for p in kb.problems:
                print("  -", p)
            failures = 0
            for path in paths:
                if not path.exists():
                    continue
                lines = path.read_text(encoding="utf-8").splitlines()
                cases = [json.loads(x) for x in lines if x.strip()]
                failures += run_cases(path.name, cases, ask, args.repeat)
            if args.answers:
                return 1 if failures else 0
            ok, total = run_kb_tests(args.repeat)
            print(f"\nkb_test: {ok}/{total}")
    finally:
        kb_answer._similarities = similarities
        kb_answer.load_kb.cache_clear()
    print(f"Cổng: {'ĐẠT' if not failures and ok == total else 'CHƯA ĐẠT'}")
    return 1 if failures or ok != total else 0


if __name__ == "__main__":
    raise SystemExit(main())
