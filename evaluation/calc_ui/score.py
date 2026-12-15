"""Chấm results.jsonl theo cases.jsonl; `manual.jsonl` (chấm tay) ghi đè kết quả tự động.

python -m evaluation.calc_ui.score evaluation/calc_ui/results.jsonl [--manual .../manual.jsonl] [--split dev|kin]

`split.json` chia cố định nửa dev / nửa kín (docs/superpowers/specs/2026-12-15-phieu-tinh-design.md mục 13).
Nửa kín chỉ báo số theo nhóm, không nêu câu nào đạt hay trượt.
"""

import argparse
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from formula_lab.engine import UNITS as ENGINE_UNITS
from formula_lab.engine import unit_info
from query import units

CASES = Path(__file__).with_name('cases.jsonl')
SPLIT = Path(__file__).with_name('split.json')
# Đơn vị engine không có nhưng câu trả lời hay dùng: hệ số lấy từ query/units.py, về đơn vị gốc của engine.
BASE = {
    'pressure': 'Pa',
    'volume': 'mL',
    'length': 'm',
    'area': 'm2',
    'mass': 'kg',
    'time': 's',
    'viscosity': 'Pa.s',
    'speed': 'mm/min',
    'flow': 'L/h',
    'frequency': 'Hz',
}
UNITS = 'mm/min|mm/s|°C/mA|kg/cm2|kg/m3|Pa\\.s|mPa\\.s|MPa|kPa|hPa|mbar|mmHg|psi|Pa|bar|%RH|%|°C|°F|mA|mL|mm2|m2|mm|kg|Hz|min|s|L|g|m'
NUMBER = re.compile(
    r'(?<![\w.,])(?P<num>-?(?:\d{1,3}(?:[ .]\d{3})+(?![\d])(?:,\d+)?|\d+(?:[.,]\d+)?))'
    r'(?:\s*(?:[eE](?P<e>[+-]?\d+)|[×x·]\s*10\^?\s*(?P<p>-?\d+)))?'
    rf'(?:\s*(?P<u>{UNITS})(?![\w]))?'
)
GUIDE = re.compile(r'Công thức và phê duyệt')
ASK = re.compile(
    r'vui lòng|cần (?:cung cấp|biết|thêm|có)|cho (?:tôi |mình )?biết|bạn (?:hãy|cần)|hãy (?:nêu|cung cấp|cho)'
    r'|còn thiếu|chưa (?:có|đủ|nêu|rõ|cung cấp)|thiếu|\?',
    re.I,
)
REFUSE = re.compile(
    r'không (?:tính|đổi|thể|tìm thấy|có (?:thông tin|quy định|tài liệu|nguồn)|cùng|xác định|hỗ trợ)'
    r'|chưa (?:đủ|hỗ trợ|tìm thấy|có)|ngoài phạm vi',
    re.I,
)


def plain(answer):
    """Bỏ định dạng Markdown/LaTeX quanh số và đơn vị."""
    s = answer.replace('**', '').replace('−', '-').replace('\\%', '%').replace('{,}', ',')
    s = re.sub(r'\\(?:text|mathrm|,|;|!)\s*', ' ', s)
    s = re.sub(r'\\(?:times|cdot)', '×', s).replace('^{\\circ}', '°').replace('^\\circ ', '°')
    s = s.translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-'))
    s = re.sub(r'10(-\d+)', r'10^\1', s)
    s = re.sub(r'[{}$]', ' ', s)
    return re.sub(r'°\s*C', '°C', re.sub(r'[ \t\u00a0\u202f]+', ' ', s))


def numbers(answer):
    """(giá trị, đơn vị) có trong câu trả lời; "1.200" được đọc cả hai cách."""
    out = []
    # Số mục, số trang ở khối nguồn không phải đáp số.
    body = re.split(r'\n\s*\**Nguồn\**\s*:', answer)[0]
    for m in NUMBER.finditer(plain(re.sub(r'\[\d+\]', ' ', body))):
        raw = m['num'].replace(' ', '')
        readings = []
        if ',' in raw:
            readings.append(raw.replace('.', '').replace(',', '.'))
        else:
            if raw.count('.') <= 1:
                readings.append(raw)
            if re.fullmatch(r'-?\d{1,3}(?:\.\d{3})+', raw):
                readings.append(raw.replace('.', ''))
        exp = m['e'] or m['p']
        out += [(float(r) * 10 ** int(exp or 0), m['u']) for r in readings]
    return out


def info(unit):
    if unit not in ENGINE_UNITS:
        name = units.lookup(unit)
        if name and (base := BASE.get(units.dimension(name))):
            return units.dimension(name), float(units.factor(name, base))
    found = unit_info(unit)
    return found and (found[0], float(found[1]))


def has_value(answer, expected, unit):
    want, target = float(expected), info(unit)
    for value, got in numbers(answer):
        # unit rỗng: câu không đòi đơn vị, chỉ so con số
        if unit and got and got != unit:
            source = info(got)
            if unit == '1' and got == '%':
                value /= 100
            elif not source or not target or source[0] != target[0]:
                continue
            else:
                value = value * source[1] / target[1]
        if abs(value - want) <= max(abs(want) * 0.002, 1e-12):
            return True
    return False


def verdict_of(answer):
    text = plain(answer).lower()
    if re.search(r'không đạt', text):
        return 'khong_dat'
    return 'dat' if re.search(r'(?<!để )(?<!cần )\bđạt\b(?! yêu cầu kỹ thuật)', text) else None


def grade(case, row):
    """(đạt?, các lỗi)"""
    if row.get('error'):
        return False, ['loi_he_thong']
    answer, fails = row['answer'], []
    stems = [s.get('file_stem') for s in row.get('sources', [])]
    if case['source'] and case['doc'] not in stems:
        fails.append('thieu_nguon')
    if case['type'] == 'value':
        if not all(has_value(answer, c['expected'], c['unit']) for c in case['check']):
            fails.insert(0, 'huong_dan' if GUIDE.search(answer) else 'sai_so')
        if case['verdict'] and verdict_of(answer) != case['verdict']:
            fails.append('sai_ket_luan')
    elif case['type'] == 'ask':
        if GUIDE.search(answer) or not ASK.search(answer):
            fails.append('khong_hoi_lai')
        elif not all(re.search(m, answer, re.I) for m in case['must']):
            fails.append('hoi_sai_dai_luong')
    elif case['type'] == 'refuse':
        if not REFUSE.search(answer) or verdict_of(answer) == 'dat':
            fails.append('khong_tu_choi')
    elif not all(re.search(m, answer, re.I) for m in case['must']):
        fails.insert(0, 'thieu_noi_dung')
    return not fails, fails


def load(path):
    return [json.loads(x) for x in Path(path).read_text(encoding='utf-8').splitlines() if x.strip()]


def load_split():
    """{id: 'dev' | 'kin'}"""
    halves = json.loads(SPLIT.read_text(encoding='utf-8'))
    return {cid: half for half, ids in halves.items() for cid in ids}


def summarize(cases, rows, manual, split, grader=grade):
    """[(id, nhóm, nửa, đạt, lỗi đầu tiên | 'tay' khi người chấm cho đạt)] cho các câu có kết quả."""
    out = []
    for case in cases:
        row = rows.get(case['id'])
        if not row:
            continue
        ok, fails = grader(case, row)
        hand = manual.get(case['id'])
        if hand:
            fail = 'tay' if hand['ok'] else hand['fail']
            ok = hand['ok']
        else:
            fail = '' if ok else fails[0]
        out.append((case['id'], case['group'], split.get(case['id'], 'dev'), ok, fail))
    return out


def report(graded):
    for cid, _group, half, ok, fail in graded:
        if half == 'kin':
            continue
        if not ok:
            print(f'TRƯỢT {cid:5} {fail}')
        elif fail == 'tay':
            print(f'ĐẠT (tay) {cid}')
    halves = [h for h in ('dev', 'kin') if any(g[2] == h for g in graded)]
    for half in halves:
        total, passed, kinds = Counter(), Counter(), Counter()
        for _cid, group, h, ok, fail in graded:
            if h == half:
                total[group] += 1
                passed[group] += ok
                if not ok:
                    kinds[fail] += 1
        print(f'\n| {half} | Số câu | Đạt |\n|---|---|---|')
        for g in total:
            print(f'| {g} | {total[g]} | {passed[g]} ({passed[g] / total[g]:.0%}) |')
        n, ok = sum(total.values()), sum(passed.values())
        print(f'| tổng | {n} | {ok} ({ok / n:.0%}) |')
        if half == 'dev':
            print('Lỗi: ' + ', '.join(f'{k} {v}' for k, v in kinds.most_common()))


def latency(rows):
    seconds = sorted(r['seconds'] for r in rows if 'seconds' in r)
    if not seconds:
        return
    p90 = seconds[min(len(seconds) - 1, int(0.9 * len(seconds)))]
    print(f'\nĐộ trễ: trung vị {statistics.median(seconds)} s, p90 {p90} s, max {seconds[-1]} s')
    by_route = defaultdict(list)
    for r in rows:
        by_route[r.get('family') or r.get('route') or '?'].append(r.get('seconds', 0))
    for name, xs in by_route.items():
        print(f'- {name}: {len(xs)} câu, trung vị {statistics.median(xs)} s')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('results')
    parser.add_argument('--manual', help='jsonl {"id", "ok": bool, "fail": str, "note": str}')
    parser.add_argument('--split', choices=['dev', 'kin'])
    args = parser.parse_args()
    rows = {r['id']: r for r in load(args.results)}
    manual = {m['id']: m for m in load(args.manual)} if args.manual else {}
    split = load_split()
    cases = [c for c in load(CASES) if args.split in (None, split[c['id']])]
    report(summarize(cases, rows, manual, split))
    latency(list(rows.values()))


if __name__ == '__main__':
    main()
