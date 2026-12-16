"""Nạp/làm mới bản nháp công thức từ corpus, không tự duyệt, không ghi đè bản người dùng sửa."""

import hashlib
import json
import sys

from formula_registry.store import Registry
from scripts import backfill_formula_drafts as backfill


def _corpus(tmp_path, context):
    root = tmp_path / 'corpus'
    docs = root / 'build' / 'spike_a'
    tcdl = root / 'TC_DL'
    docs.mkdir(parents=True, exist_ok=True)
    tcdl.mkdir(parents=True, exist_ok=True)
    source = tcdl / 'demo.docx'
    source.write_bytes(b'docx-gia')
    (docs / 'demo.md').write_text('Công thức: $P=a+b$', encoding='utf-8')
    report = {
        'files': [
            {
                'file': 'demo.docx',
                'formula_detail': [
                    {
                        'fid': 'F001',
                        'kind': 'omml',
                        'section': '5',
                        'latex': 'P=a+b',
                        'context': context,
                    }
                ],
            }
        ]
    }
    (docs / 'extraction_report.json').write_text(
        json.dumps(report, ensure_ascii=False), encoding='utf-8'
    )
    return root, source


def test_backfill_creates_refreshes_and_checks_without_approving(tmp_path):
    context = 'trong đó:\nP - áp suất tổng, Pa;\na - áp suất a, Pa;\nb - áp suất b, Pa.'
    root, source = _corpus(tmp_path, context)
    registry_path = tmp_path / 'registry.sqlite3'
    gold = tmp_path / 'gold.json'
    gold.write_text(
        json.dumps(
            [
                {
                    'key': 'demo',
                    'doc': 'demo',
                    'latex': 'P=a+b',
                    'expression': 'a+b',
                    'unit': 'Pa',
                }
            ]
        ),
        encoding='utf-8',
    )
    out = tmp_path / 'report.json'

    def run(*extra):
        sys.argv = [
            'backfill_formula_drafts.py',
            '--registry',
            str(registry_path),
            '--corpus',
            str(root),
            '--gold',
            str(gold),
            '--report',
            str(out),
            *extra,
        ]
        assert backfill.main() == 0
        return json.loads(out.read_text(encoding='utf-8'))

    report = run()
    assert report['totals']['drafts'] == 1
    assert report['totals']['machine_check_passed'] == 1
    assert report['gold']['demo']['status'] == 'passed'
    registry = Registry(registry_path)
    record = registry._all()[0]
    assert record['status'] == 'pending_review' and record['revision'] == 1
    assert record['source']['sha256'] == hashlib.sha256(source.read_bytes()).hexdigest()

    # Chạy lại khi chưa đổi gì: không tăng revision.
    assert run()['run']['refreshed'] == 0
    assert registry._all()[0]['revision'] == 1

    # Đổi ngữ cảnh nguồn: bản nháp do máy tạo được làm mới, vẫn chờ duyệt.
    new_context = context.replace('b - áp suất b, Pa.', 'b - áp suất b mới, Pa.')
    _corpus(tmp_path, new_context)
    refreshed = run()
    assert refreshed['run']['refreshed'] == 1
    record = Registry(registry_path)._all()[0]
    assert record['revision'] == 2
    assert record['history'][-1]['action'] == 'draft_refreshed'
    assert 'áp suất b mới' in record['proposal']['variables'][1]['label'].lower()
    assert record['status'] == 'pending_review'

    # Bản người dùng đã sửa không bị ghi đè.
    draft = Registry(registry_path).get(record['id'])
    proposal = dict(draft['proposal'], title='Tên người dùng đặt')
    Registry(registry_path).update(draft['id'], draft['revision'], proposal)
    _corpus(tmp_path, context.replace('b - áp suất b, Pa.', 'b - áp suất b khác, Pa.'))
    run()
    kept = Registry(registry_path).get(record['id'])
    assert kept['proposal']['title'] == 'Tên người dùng đặt'
    assert kept['revision'] == 3


def test_backfill_report_lists_missing_gold_formula(tmp_path):
    root, _ = _corpus(tmp_path, 'trong đó:\nP - áp suất tổng, Pa;')
    gold = tmp_path / 'gold.json'
    gold.write_text(
        json.dumps([{'key': 'khac', 'doc': 'demo', 'latex': 'Q=c-d'}]), encoding='utf-8'
    )
    out = tmp_path / 'report.json'
    sys.argv = [
        'backfill_formula_drafts.py',
        '--registry',
        str(tmp_path / 'registry.sqlite3'),
        '--corpus',
        str(root),
        '--gold',
        str(gold),
        '--report',
        str(out),
    ]
    assert backfill.main() == 0
    report = json.loads(out.read_text(encoding='utf-8'))
    assert report['gold']['khac']['status'] == 'no_draft'
