"""Chạy các câu kiểm thử của bảng tri thức (kho ``kb.source``) với bge-m3 thật (dịch vụ embedding phải chạy).

    python -m evaluation.kb_eval [--repeat 5]

Mỗi câu: hành vi (tra bảng / hỏi lại / ngoài phạm vi / để nhánh sau) và mã dòng dùng phải đúng như Sheet,
và câu trả lời giống hệt nhau qua các lần hỏi lặp. In thêm các lỗi kiểm tra lúc nạp của bảng.
"""

from __future__ import annotations

import argparse
import re

from core.settings_loader import get_settings, overridden
from query import kb_answer


def expected_behavior(text: str) -> str:
    t = text.lower()
    if t.startswith("hỏi lại"):
        return "ask"
    if "ngoài phạm vi" in t:
        return "out_of_range"
    if t.startswith("tra"):
        return "answer"
    return "pass"  # chuyển biểu mẫu công thức / không dùng bảng: nhánh sau xử lý


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=5)
    args = ap.parse_args()
    # Đo bảng kể cả khi chat đang tắt nó (kb.enabled=false).
    with overridden({"kb.enabled": True}):
        return run(args.repeat)


def run(repeat: int) -> int:
    kb_answer.load_kb.cache_clear()
    kb = kb_answer.load_kb()
    print(f"Dòng dùng được: {len(kb.facts)}; lỗi kiểm tra lúc nạp: {len(kb.problems)}")
    for p in kb.problems:
        print("  -", p)
    ok_all = 0
    bundles = (
        kb_answer._bundles_from_db()
        if get_settings().kb.source == "db"
        else kb_answer._bundles_from_files()
    )
    tests = [t for b in bundles for t in b.get("tests", [])]
    for t in tests:
        answers = [kb_answer.try_kb_answer(t["question"]) for _ in range(repeat)]
        a = answers[0]
        got = a.behavior if a else "pass"
        want = expected_behavior(t["behavior"])
        codes = set(re.findall(r"\d{4}-\d{2}", t["codes"]))
        ids_ok = want == "pass" or (a is not None and set(a.fact_ids) <= codes)
        stable = len({x.text if x else None for x in answers}) == 1
        ok = got == want and ids_ok and stable
        ok_all += ok
        ids = a.fact_ids if a else "-"
        print(
            f"{'ĐÚNG' if ok else 'SAI '} {t['tt']:>2} [{want}->{got}] {ids} ổn định={stable} | {t['question']}"
        )
        if not ok and a:
            print("      " + a.text.replace("\n", "\n      "))
    print(f"Kết quả: {ok_all}/{len(tests)}")
    return 0 if ok_all == len(tests) else 1


if __name__ == "__main__":
    raise SystemExit(main())
