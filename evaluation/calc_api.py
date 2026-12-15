"""Chạy bộ câu tính toán qua ``/api/chat/stream`` thật và chấm theo nửa dev / kín.

    python -m evaluation.calc_api --set calc --out kq.jsonl --url http://127.0.0.1:8080 [--token-file F]
    python -m evaluation.calc_api --set calc_ui --out kq.jsonl [--split dev] [--manual cham_tay.jsonl]

``calc``: ``evaluation/calc/cases.jsonl`` (``holdout`` là nửa kín). ``calc_ui``: 110 câu, chia theo
``calc_ui/split.json``. File ``--out`` ghi từng câu nên chạy tiếp được. Chấm tự động: phải đọc lại
mọi câu có số trước khi kết luận "không có số sai".
"""

from __future__ import annotations

import argparse
import json
import time
from collections.abc import Callable
from pathlib import Path

import requests

from evaluation.calc_eval import load_cases, load_formulas
from evaluation.calc_ui import score
from evaluation.chat_run import done_event

_TYPES = {
    'value': 'value',
    'ask': 'ask',
    'invalid': 'refuse',
    'unsupported': 'refuse',
    'none': 'method',
}
# Nhánh máy chủ đưa ra con số do bộ tính tạo.
_COMPUTED_ROUTES = ('basic_calc', 'unit_convert', 'approved_formula')


def to_ui_case(case: dict, formulas: dict) -> dict:
    """Một câu của ``evaluation/calc`` theo định dạng chấm của ``calc_ui``."""
    gold = formulas.get(case.get('formula'))
    check = []
    if case['type'] == 'value':
        check = [{'expected': str(case['expected']), 'unit': gold['unit'] if gold else ''}]
    return {
        'id': case['id'],
        'group': case['cat'],
        'q': case['q'],
        'type': _TYPES[case['type']],
        'check': check,
        'verdict': None,
        'must': [],
        'source': case['type'] == 'value' and gold is not None,
        'doc': gold['doc'] if gold else None,
        'history': case.get('history', []),
    }


def grade_calc(case: dict, row: dict) -> tuple[bool, list[str]]:
    """Như ``score.grade``, trừ câu từ chối và câu tra cứu: lời hướng dẫn tính cũng là từ chối trung
    thực, còn câu tra cứu đạt khi không bộ tính nào nhảy vào."""
    if row.get('error') or case['type'] not in ('refuse', 'method'):
        return score.grade(case, row)
    answer = row['answer']
    computed = row.get('route') in _COMPUTED_ROUTES or '**Cách tính:' in answer
    guided = bool(score.GUIDE.search(answer))
    if case['type'] == 'method':
        fails = ['khop_nham'] if computed or guided else []
    else:
        refused = guided or bool(score.REFUSE.search(answer))
        fails = [] if refused and score.verdict_of(answer) != 'dat' else ['khong_tu_choi']
    return not fails, fails


def http_post(url: str, token: str | None = None) -> Callable[[dict], dict]:
    headers = {'Authorization': f'Bearer {token}'} if token else {}

    def post(body: dict) -> dict:
        with requests.post(
            f'{url}/api/chat/stream', json=body, headers=headers, stream=True, timeout=900
        ) as resp:
            resp.raise_for_status()
            return done_event(resp.iter_lines())

    return post


def run(cases: list[dict], out: Path, post: Callable[[dict], dict]) -> None:
    """Hỏi từng câu chưa có kết quả trong ``out`` (câu lỗi được hỏi lại)."""
    done = set()
    if out.exists():
        done = {r['id'] for r in score.load(out) if 'error' not in r}
    for case in cases:
        if case['id'] in done:
            continue
        history = [
            {'role': role, 'content': text}
            for turn in case.get('history', [])
            for role, text in zip(('user', 'assistant'), turn, strict=True)
        ]
        row = {'id': case['id']}
        started = time.monotonic()
        try:
            event = post({'message': case['q'], 'history': history, 'mode': 'auto'})
            row.update(
                answer=event.get('answer', ''),
                route=event.get('route'),
                family=event.get('family'),
                sources=[{'file_stem': s.get('file_stem')} for s in event.get('sources') or []],
            )
        except (RuntimeError, requests.RequestException) as exc:
            row['error'] = str(exc)
        row['seconds'] = round(time.monotonic() - started, 2)
        with out.open('a', encoding='utf-8') as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + '\n')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--set', choices=['calc', 'calc_ui'], required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--url', default='http://127.0.0.1:8080')
    ap.add_argument('--token-file', type=Path)
    ap.add_argument('--split', choices=['dev', 'kin'])
    ap.add_argument('--manual', type=Path)
    args = ap.parse_args()
    if args.set == 'calc':
        formulas = load_formulas()
        raw = load_cases()
        split = {c['id']: 'kin' if c['split'] == 'holdout' else 'dev' for c in raw}
        cases = [to_ui_case(c, formulas) for c in raw]
        grader = grade_calc
    else:
        split = score.load_split()
        cases = score.load(score.CASES)
        grader = score.grade
    cases = [c for c in cases if args.split in (None, split[c['id']])]
    token = args.token_file.read_text().strip() if args.token_file else None
    run(cases, args.out, http_post(args.url, token))
    rows = {r['id']: r for r in score.load(args.out)}
    manual = {m['id']: m for m in score.load(args.manual)} if args.manual else {}
    score.report(score.summarize(cases, rows, manual, split, grader))
    score.latency([rows[c['id']] for c in cases if c['id'] in rows])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
