"""Kiểm máy công thức nháp (M1–M6), danh sách chặn và thứ nguyên."""

import copy
import json

import pytest

from formula_registry import dimension, machine_check
from formula_registry.store import Conflict, Registry

LATEX = r'\Delta P_{cd} = P_{m} - P_{cd}'
CONTEXT = (
    'Sai số của áp suất chỉnh đặt được xác định theo công thức sau:\n\n| ⟦F001⟧ |\n\n'
    'trong đó:\n\n⟦F002⟧ - sai số của áp suất chỉnh đặt, Pa;\n\n⟦F003⟧ - áp suất chỉnh đặt, Pa;\n\n'
    '⟦F004⟧ - áp suất mở van, Pa.\n'
)
MARKDOWN = f'Công thức: $ {LATEX} $ hết.'


def record(**over):
    proposal = {
        'title': 'F001 — Sai số áp suất chỉnh đặt',
        'expression': 'pm-pcd',
        'unit': 'Pa',
        'variables': [
            {'key': 'pm', 'label': 'Áp suất mở van', 'unit': 'Pa'},
            {'key': 'pcd', 'label': 'Áp suất chỉnh đặt', 'unit': 'Pa'},
        ],
        'conditions': [{'key': 'applicability', 'label': ''}],
        'test_cases': [],
    }
    base = {
        'id': 'r1',
        'revision': 1,
        'status': 'pending_review',
        'source': {
            'fid': 'F001',
            'latex': LATEX,
            'context': CONTEXT,
            'document_id': 'DOC_1',
            'file': 'DOC_1.docx',
            'sha256': 'x',
        },
        'proposal': proposal,
    }
    base.update(over)
    return base


def run(rec, fresh=True, markdown=MARKDOWN):
    return machine_check.run(rec, fresh=fresh, markdown=markdown, siblings={'F001': LATEX})


def failed(result):
    return {r['check'] for r in result['results'] if r['ok'] is False}


def test_a_document_derived_formula_passes():
    result = run(record())
    assert result['passed'], result['results']
    assert (
        next(r for r in result['results'] if r['check'] == 'M5')['ok'] is None
    )  # không có ví dụ, không trượt


@pytest.mark.parametrize(
    'edit, code',
    [
        (lambda r: r['proposal'].update(expression='pm+pcd'), 'M2'),  # sửa tay: cấu trúc khác
        (lambda r: r['proposal']['variables'][0].update(label='Nhãn tự đặt'), 'M3'),
        (lambda r: r['proposal']['variables'][0].update(unit='N.m'), 'M3'),  # đơn vị tự gõ
        (lambda r: r['proposal'].update(unit=''), 'M3'),
        (
            lambda r: r['proposal']['variables'][1].update(unit='kPa'),
            'M3',
        ),  # đơn vị không theo tài liệu
    ],
)
def test_hand_edits_fail(edit, code):
    rec = record()
    edit(rec)
    assert code in failed(run(rec))


def test_source_must_be_intact_and_verbatim():
    assert 'M1' in failed(run(record(), fresh=False))
    assert 'M1' in failed(run(record(), markdown='không có công thức'))
    assert 'M1' in failed(run(record(), markdown=None))


def test_failing_example_fails_and_passing_example_passes():
    rec = record()
    case = {
        'inputs': {'pm': {'value': '5', 'unit': 'Pa'}, 'pcd': {'value': '3', 'unit': 'Pa'}},
        'expected': '2',
        'unit': 'Pa',
    }
    rec['proposal']['test_cases'] = [case]
    assert run(rec)['passed']
    bad = copy.deepcopy(rec)
    bad['proposal']['test_cases'][0]['expected'] = '9'
    assert 'M5' in failed(run(bad))


def test_rejected_or_stale_never_passes():
    assert 'M6' in failed(run(record(status='rejected')))
    assert 'M6' in failed(run(record(status='stale')))


def test_blocklist_has_26_distinct_formulas_and_blocks_by_content(monkeypatch):
    entries = json.loads(machine_check.BLOCKLIST.read_text(encoding='utf-8'))
    assert len(entries) == 26 and len({e['key'] for e in entries}) == 26
    assert all(e['reason'] and e['document_id'] and e['fid'] for e in entries)
    # khoá theo (tài liệu, LaTeX chuẩn hoá): khoảng trắng và \left \right không đổi khoá
    assert machine_check.block_key('D', r'a = \left( b \right)') == machine_check.block_key(
        'D', 'a=(b)'
    )
    monkeypatch.setattr(
        machine_check,
        'blocklist',
        lambda: {machine_check.block_key('DOC_1', LATEX): {'reason': 'nghi sai'}},
    )
    result = run(record())
    assert 'M6' in failed(result) and not result['passed']
    # id bản ghi đổi theo hash tài liệu nhưng khoá vẫn khớp
    assert 'M6' in failed(run(record(id='khac')))


def test_digest_changes_with_proposal_and_checker_version(monkeypatch):
    rec = record()
    first = machine_check.digest(rec)
    rec['proposal']['title'] = 'Tên khác'
    assert machine_check.digest(rec) != first
    saved = run(record())
    rec2 = record()
    rec2['machine_check'] = saved
    assert machine_check.is_valid(rec2)
    rec2['proposal']['expression'] = 'pcd-pm'
    assert not machine_check.is_valid(rec2)
    rec3 = record()
    rec3['machine_check'] = saved
    monkeypatch.setattr(machine_check, 'CHECKER_VERSION', 'mc-next')
    assert not machine_check.is_valid(rec3)


@pytest.mark.parametrize(
    'expression, units, result',
    [
        ('rho*g*h', {'rho': 'kg/m3', 'g': 'm/s2', 'h': 'm'}, 'Pa'),
        ('rho*g*h/1000', {'rho': 'kg/m3', 'g': 'm/s2', 'h': 'mm'}, 'Pa'),
        ('rho*9.80665*h', {'rho': 'kg/m3', 'h': 'm'}, 'Pa'),
        ('a/b*100', {'a': 'bar', 'b': 'bar'}, '%'),
        ('p*r/100', {'p': 'Pa', 'r': '%'}, 'Pa'),
        ('sqrt(a*b)', {'a': 'Pa', 'b': 'Pa'}, 'Pa'),
        ('mean(x)', {'x': 'mm'}, 'mm'),
    ],
)
def test_consistent_expressions_pass(expression, units, result):
    dimension.check(expression, units, result)


@pytest.mark.parametrize(
    'expression, units, result',
    [
        ('a/b', {'a': 'cSt', 'b': 'mm2/s'}, '1'),  # cùng loại độ nhớt động học, hệ số khớp
        ('x', {'x': 'cm3'}, 'mL'),  # 1 cm³ = 1 mL
        ('x', {'x': 'mbar'}, 'hPa'),
        ('k*m*d', {'k': '1/°C', 'm': '°C', 'd': '°C'}, '°C'),
        ('g*1000', {'g': 'g/cm3'}, 'kg/m3'),
    ],
)
def test_document_units_dimensions_are_consistent(expression, units, result):
    dimension.check(expression, units, result)


@pytest.mark.parametrize(
    'expression, units, result',
    [
        ('x', {'x': 'cSt'}, 'Pa.s'),  # độ nhớt động học khác độ nhớt động lực
        ('a/b', {'a': 'L/min', 'b': 'L/h'}, '1'),  # thiếu hệ số 60
        ('x', {'x': '1/°C'}, '°C'),  # nghịch đảo nhiệt độ khác nhiệt độ
    ],
)
def test_new_document_units_still_reject_wrong_dimension(expression, units, result):
    with pytest.raises(dimension.Mismatch):
        dimension.check(expression, units, result)


@pytest.mark.parametrize(
    'expression, units, result, why',
    [
        (
            'rho*g*h',
            {'rho': 'kg/m3', 'g': 'm/s2', 'h': 'mm'},
            'Pa',
            'hệ số thang',
        ),  # h theo mm, kết quả Pa
        ('a/b', {'a': 'bar', 'b': 'bar'}, '%', 'hệ số thang'),  # % đòi hệ số 100
        ('a-b', {'a': 'Pa', 'b': 'bar'}, 'Pa', 'khác đơn vị'),
        ('a+b', {'a': 'Pa', 'b': 'm'}, 'Pa', 'khác thứ nguyên'),
        ('a*b', {'a': 'Pa', 'b': 'Pa'}, 'Pa', 'thứ nguyên'),
        ('3.4844*p', {'p': 'Pa'}, 'kg/m3', 'đơn vị ẩn'),  # hằng số thực nghiệm
        ('x', {'x': 'N.m'}, 'Pa', 'bảng quy đổi'),
    ],
)
def test_inconsistent_expressions_fail(expression, units, result, why):
    with pytest.raises(dimension.Mismatch, match=why):
        dimension.check(expression, units, result)


@pytest.fixture
def registry(tmp_path, monkeypatch):
    monkeypatch.setenv('FORMULA_REGISTRY_DB', str(tmp_path / 'registry.sqlite3'))
    monkeypatch.setattr(Registry, '_fresh', staticmethod(lambda r: True))
    monkeypatch.setattr(Registry, '_markdown', staticmethod(lambda doc: MARKDOWN))
    reg = Registry()
    rec = record(id='r1')
    rec.update(
        _source_path='x',
        _approved_digest=None,
        history=[],
        review=None,
        warnings=[],
        created_at='t',
    )
    with reg.connection() as db:
        reg._write(db, rec)
    return reg


def test_machine_checked_is_separate_from_approved(registry):
    assert registry.machine_checked() == []  # chưa kiểm
    assert registry.check_machine() == (1, 1)
    assert [r['id'] for r in registry.machine_checked()] == ['r1']
    assert registry.approved() == []
    with pytest.raises(Conflict, match='chưa được'):
        registry.compute('r1', 1, {}, {})  # compute vẫn chỉ nhận công thức đã duyệt
    result = registry.compute_unreviewed(
        'r1',
        1,
        {'pm': {'value': '10.2', 'unit': 'bar'}, 'pcd': {'value': '10', 'unit': 'bar'}},
        {'applicability': True},
    )
    assert result['unreviewed'] is True and result['value'] == '20000.0'


def test_edit_or_block_invalidates_the_check(registry, monkeypatch):
    registry.check_machine()
    draft = registry.get('r1')
    proposal = copy.deepcopy(draft['proposal'])
    proposal['title'] = 'Tên khác'
    registry.update('r1', draft['revision'], proposal)
    assert registry.get('r1')['machine_check_valid'] is False
    assert registry.machine_checked() == []
    registry.check_machine()
    assert len(registry.machine_checked()) == 1
    monkeypatch.setattr(
        machine_check,
        'blocklist',
        lambda: {machine_check.block_key('DOC_1', LATEX): {'reason': 'x'}},
    )
    assert registry.machine_checked() == []
    with pytest.raises(Conflict):
        registry.compute_unreviewed('r1', 1, {}, {})
