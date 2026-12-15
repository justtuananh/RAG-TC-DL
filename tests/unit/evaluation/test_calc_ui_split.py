from collections import defaultdict

import pytest

from evaluation.calc_ui import score

pytestmark = pytest.mark.unit

CASES = score.load(score.CASES)
ROWS = {r['id']: r for r in score.load(score.CASES.with_name('results.jsonl'))}
MANUAL = {m['id']: m for m in score.load(score.CASES.with_name('manual.jsonl'))}


def test_split_is_the_fixed_alternating_split_by_group():
    groups = defaultdict(list)
    for case in CASES:
        groups[case['group']].append(case['id'])
    expected = {
        cid: 'dev' if i % 2 == 0 else 'kin'
        for ids in groups.values()
        for i, cid in enumerate(sorted(ids))
    }
    split = score.load_split()
    assert split == expected
    assert sorted(split) == sorted(c['id'] for c in CASES)
    assert (list(split.values()).count('dev'), list(split.values()).count('kin')) == (57, 53)


def test_summarize_reproduces_the_2026_12_14_measurement_per_half():
    graded = score.summarize(CASES, ROWS, MANUAL, score.load_split())
    passed = defaultdict(int)
    for _cid, _group, half, ok, _fail in graded:
        passed[half] += ok
    assert dict(passed) == {'dev': 12, 'kin': 15}


def test_report_never_names_a_case_of_the_blind_half(capsys):
    split = score.load_split()
    score.report(score.summarize(CASES, ROWS, MANUAL, split))
    out = capsys.readouterr().out
    named = {
        word
        for line in out.splitlines()
        if line.startswith(('TRƯỢT', 'ĐẠT'))
        for word in line.split()
    }
    assert not named & {cid for cid, half in split.items() if half == 'kin'}
    assert any(cid in named for cid, half in split.items() if half == 'dev')
    assert '| kin |' in out
