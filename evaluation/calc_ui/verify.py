"""Kiểm lại đáp án tính tay trong cases.jsonl bằng engine Decimal của hệ.

python -m evaluation.calc_ui.verify
"""

import json
import sys
from decimal import Decimal
from pathlib import Path

from formula_lab.engine import expression, number

CASES = Path(__file__).with_name('cases.jsonl')


def main():
    cases = [json.loads(line) for line in CASES.read_text(encoding='utf-8').splitlines()]
    ids = [c['id'] for c in cases]
    bad = [f'trùng id {i}' for i in set(ids) if ids.count(i) > 1]
    checks = 0
    for case in cases:
        for check in case['check']:
            checks += 1
            got = expression(check['expr'], {k: number(v) for k, v in check['inputs'].items()})
            want = Decimal(check['expected'])
            # Đáp án tính tay được làm tròn tới số chữ số đã ghi.
            if abs(got - want) > Decimal(5).scaleb(want.as_tuple().exponent - 1):
                bad.append(f"{case['id']}: tính tay {want}, engine {got}")
    print(f'{len(cases)} câu, {checks} phép kiểm, {len(bad)} lỗi')
    print('\n'.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
