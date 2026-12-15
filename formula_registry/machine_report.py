"""Kiểm máy cả kho công thức và in số đạt theo tài liệu và theo luật. Không đổi trạng thái duyệt.

python -m formula_registry.machine_report [--document ID] [--json FILE]
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from .store import Registry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--document')
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    registry = Registry()
    passed, total = registry.check_machine(args.document)
    rows = []
    with registry.connection() as db:
        for (raw,) in db.execute('SELECT record FROM formulas'):
            rows.append(json.loads(raw))
    docs = {}
    for r in rows:
        mc = r.get('machine_check')
        if not mc:
            continue
        d = docs.setdefault(r['source']['document_id'], Counter())
        d['tổng'] += 1
        d['đạt'] += mc['passed']
        for item in mc['results']:
            if item['ok'] is False:
                d['trượt ' + item['check']] += 1
    print(f'Đạt kiểm máy: {passed}/{total}')
    for doc, c in sorted(docs.items()):
        print(f'  {doc}: {dict(c)}')
    if args.json:
        args.json.write_text(
            json.dumps({k: dict(v) for k, v in docs.items()}, ensure_ascii=False, indent=1) + '\n'
        )


if __name__ == '__main__':
    main()
