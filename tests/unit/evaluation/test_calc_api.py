import json

import pytest
import requests

from evaluation import calc_api
from evaluation.calc_eval import load_cases, load_formulas
from evaluation.calc_ui import score

pytestmark = pytest.mark.unit

FORMULAS = load_formulas()
CASES = {c['id']: c for c in load_cases()}


def ui(cid):
    return calc_api.to_ui_case(CASES[cid], FORMULAS)


def test_ask_refuse_and_lookup_cases_map_to_the_ui_scoring_types():
    assert ui('D04')['type'] == 'ask'
    assert ui('D38')['type'] == 'refuse'
    assert ui('D40')['type'] == 'refuse'
    assert ui('N01')['type'] == 'method'
    assert ui('D04')['group'] == CASES['D04']['cat']


def test_value_case_keeps_the_expected_number_and_formula_source():
    basic, formula = ui('D43'), ui('D01')
    assert basic['type'] == 'value' and not basic['source']
    assert basic['check'] == [{'expected': '-2', 'unit': ''}]
    gold = FORMULAS[CASES['D01']['formula']]
    assert formula['source'] and formula['doc'] == gold['doc']
    assert formula['check'] == [{'expected': str(CASES['D01']['expected']), 'unit': gold['unit']}]


def test_every_case_converts_and_can_be_graded():
    for case in CASES.values():
        row = {'answer': 'không có số', 'sources': []}
        score.grade(calc_api.to_ui_case(case, FORMULAS), row)


def test_refusal_accepts_the_calculation_guide_and_lookup_rejects_a_calculator_answer():
    guide = {'answer': 'mở **Công thức và phê duyệt**', 'route': 'calculation_guide'}
    assert calc_api.grade_calc(ui('D40'), guide)[0]
    assert not calc_api.grade_calc(ui('N01'), guide)[0]
    computed = {'answer': '= **30 bar**', 'route': 'basic_calc'}
    assert calc_api.grade_calc(ui('N01'), computed) == (False, ['khop_nham'])
    looked_up = {'answer': 'Theo tài liệu ... [1]', 'route': 'rag.llm'}
    assert calc_api.grade_calc(ui('N01'), looked_up)[0]


def test_number_without_a_unit_requirement_matches_the_bold_value():
    assert score.has_value('Sai số tương đối: **−2 %**.', '-2', '')


def test_run_sends_history_records_sources_and_resumes(tmp_path):
    out = tmp_path / 'r.jsonl'
    sent = []

    def post(body):
        sent.append(body)
        if body['message'] == 'hỏng':
            raise requests.ConnectionError('mất kết nối')
        return {
            'answer': '1',
            'route': 'basic_calc',
            'family': 'bieu_mau',
            'sources': [{'file_stem': 'A', 'x': 1}],
        }

    cases = [
        {'id': 'a', 'q': 'câu a', 'history': [['hỏi trước', 'trả lời trước']]},
        {'id': 'b', 'q': 'hỏng'},
    ]
    calc_api.run(cases, out, post)
    assert sent[0]['history'] == [
        {'role': 'user', 'content': 'hỏi trước'},
        {'role': 'assistant', 'content': 'trả lời trước'},
    ]
    rows = {r['id']: r for r in map(json.loads, out.read_text(encoding='utf-8').splitlines())}
    assert rows['a']['route'] == 'basic_calc'
    assert rows['a']['sources'] == [{'file_stem': 'A'}]
    assert 'mất kết nối' in rows['b']['error']

    sent.clear()
    calc_api.run(cases, out, post)
    assert [b['message'] for b in sent] == ['hỏng']  # câu đã xong không hỏi lại, câu lỗi hỏi lại
