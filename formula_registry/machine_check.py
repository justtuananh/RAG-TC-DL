"""Kiểm máy một công thức nháp (M1–M6, spec phiếu tính mục 10). Hàm thuần: không đọc DB, không ghi gì.

Đạt không có nghĩa là đúng: nó không bắt được dấu cộng thay dấu trừ hay hệ số gõ sai ngay trong ``.docx``. Vì vậy công
thức chỉ đã kiểm máy vẫn "chưa duyệt" ở mọi chỗ hiển thị, và bản ghi nằm trong danh sách chặn không bao giờ đạt.
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
import unicodedata
from datetime import UTC, datetime
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from formula_lab.engine import REGISTRY_UNITS as UNITS
from formula_lab.engine import Invalid, calculate

from . import dimension
from .analyze import analyze

CHECKER_VERSION = 'mc-1'
BLOCKLIST = Path(__file__).parent / 'data' / 'blocklist.json'


def normalize_latex(latex: str) -> str:
    """LaTeX bỏ khoảng trắng, \\left \\right \\, : cùng một công thức dù bị trích lại với khoảng trắng khác."""
    text = unicodedata.normalize('NFC', latex or '')
    text = re.sub(r'\\(?:left|right|,|;|:|!|quad|qquad)', '', text)
    return re.sub(r'\s+', '', text)


def block_key(document_id: str, latex: str) -> str:
    return hashlib.sha256((document_id + '\n' + normalize_latex(latex)).encode()).hexdigest()


@lru_cache(maxsize=1)
def blocklist() -> dict[str, dict]:
    """khoá (``block_key``) -> {document_id, fid, reason}: công thức nghi sai, không bao giờ vào danh mục."""
    return {e['key']: e for e in json.loads(BLOCKLIST.read_text(encoding='utf-8'))}


def is_blocked(document_id: str, latex: str) -> dict | None:
    return blocklist().get(block_key(document_id, latex))


def digest(record: dict) -> str:
    """Dấu vết đầu vào của kiểm máy: đổi nguồn, bản nháp hay phiên bản bộ kiểm thì kết quả cũ mất hiệu lực."""
    payload = json.dumps(
        [record['source'], record['proposal'], CHECKER_VERSION], sort_keys=True, ensure_ascii=False
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def _shape(expression: str) -> tuple[str, list[str]]:
    """(cây cú pháp với biến đổi tên theo thứ tự xuất hiện, tên biến theo thứ tự đó).

    Tên biến ("pm" của danh mục, "p_m" của bộ phân tích) không quan trọng; cấu trúc phép tính mới quan trọng."""
    order: list[str] = []

    class Rename(ast.NodeTransformer):
        def visit_Name(self, node):
            if node.id not in ('sqrt', 'abs', 'max', 'mean', 'rss', 'slope'):
                if node.id not in order:
                    order.append(node.id)
                node.id = f'v{order.index(node.id)}'
            return node

    tree = Rename().visit(ast.parse(expression, mode='eval'))
    return ast.dump(tree), order


_WORD = re.compile(r'[^\W\d_]+', re.U)


def _words(text: str) -> set[str]:
    return {w.lower() for w in _WORD.findall(unicodedata.normalize('NFC', text or ''))}


def _item(code: str, ok: bool | None, note: str = '') -> dict:
    return {'check': code, 'ok': ok, 'note': note}


def run(record: dict, *, fresh: bool, markdown: str | None, siblings: dict[str, str]) -> dict:
    """Kết quả ``{passed, at, checker_version, digest, results[]}``; ``ok`` None = không áp dụng (không trượt)."""
    source, proposal = record['source'], record['proposal']
    results = []

    # M1: tài liệu còn nguyên và LaTeX nguyên văn có trong Markdown hiện tại
    if not fresh:
        results.append(_item('M1', False, 'Tài liệu nguồn đã đổi hoặc mất (sha256 không khớp).'))
    elif markdown is None:
        results.append(_item('M1', False, 'Không có Markdown của tài liệu để đối chiếu.'))
    elif source['latex'] not in markdown:
        results.append(_item('M1', False, 'LaTeX nguyên văn không còn trong Markdown hiện tại.'))
    else:
        results.append(_item('M1', True))

    # M2: biểu thức có cùng cấu trúc với kết quả phân tích từ LaTeX nguyên văn (không tính tên biến), không sửa tay
    found = analyze(source['latex'], source.get('context', ''), siblings, document=markdown)
    expression = proposal.get('expression', '')
    align: dict[str, str] = {}  # tên biến trong bản nháp -> tên biến của bộ phân tích
    try:
        if not found['expression']:
            raise ValueError('analyze')
        mine, mine_names = _shape(expression)
        theirs, their_names = _shape(found['expression'])
        same = mine == theirs
        if same:
            align = dict(zip(mine_names, their_names, strict=True))
    except (SyntaxError, ValueError):
        same = False
    results.append(
        _item(
            'M2',
            same,
            ''
            if same
            else 'Biểu thức khác kết quả phân tích từ LaTeX nguyên văn (sửa tay hoặc không phân tích được).',
        )
    )

    # M3: mọi biến có nhãn và đơn vị lấy từ tài liệu, đơn vị trong bảng quy đổi; đơn vị kết quả có; không đơn vị tự gõ
    problems = []
    context_words = _words(source.get('context', ''))
    context_tokens = set(re.findall(r'[^\s,;()$]+', source.get('context', '')))
    doc_vars = {v['key']: v for v in found['variables']}
    for v in proposal.get('variables', []):
        theirs_var = doc_vars.get(align.get(v.get('key'), ''))
        label_words = _words(v.get('label', ''))
        if not label_words or not (
            (theirs_var and theirs_var['label'] == v['label']) or label_words <= context_words
        ):
            problems.append(f'{v.get("key")}: nhãn không lấy từ tài liệu')
        unit = v.get('unit')
        if unit not in UNITS:
            problems.append(f'{v.get("key")}: đơn vị "{unit}" ngoài bảng quy đổi')
        elif not (
            (theirs_var and theirs_var['unit'] == unit)
            or (not (theirs_var and theirs_var['unit']) and unit in context_tokens)
        ):
            problems.append(f'{v.get("key")}: đơn vị không lấy từ tài liệu')
    unit = proposal.get('unit')
    if unit not in UNITS:
        problems.append(f'đơn vị kết quả "{unit}" thiếu hoặc ngoài bảng quy đổi')
    elif not (found['unit'] == unit or (not found['unit'] and unit in context_tokens)):
        problems.append('đơn vị kết quả không lấy từ tài liệu')
    results.append(_item('M3', not problems, '; '.join(problems[:4])))

    # M4: thứ nguyên và hệ số thang (chỉ khi M3 đạt, vì cần đơn vị)
    if problems:
        results.append(_item('M4', False, 'Chưa kiểm được vì M3 trượt.'))
    else:
        try:
            dimension.check(
                expression, {v['key']: v['unit'] for v in proposal['variables']}, proposal['unit']
            )
            results.append(_item('M4', True))
        except dimension.Mismatch as exc:
            results.append(_item('M4', False, str(exc)))

    # M5: ca thử của bản nháp (nếu có) chạy lại phải ra đúng; không có thì ghi, không trượt
    cases = proposal.get('test_cases') or []
    if not cases:
        results.append(_item('M5', None, 'Không có ví dụ số để chạy lại.'))
    else:
        spec = {
            'id': record['id'],
            'revision': str(record['revision']),
            'title': proposal.get('title', ''),
            'expression': expression,
            'unit': proposal['unit'],
            'variables': proposal['variables'],
            'conditions': [c['key'] for c in proposal.get('conditions', [])],
        }
        bad = []
        for case in cases:
            try:
                got = calculate(spec, case['inputs'], {c: True for c in spec['conditions']})
                want = Decimal(str(case['expected']))
                if abs(Decimal(got['value']) - want) > abs(want) * Decimal('1e-9'):
                    bad.append(f'{case.get("name", "")}: ra {got["value"]}, mong đợi {want}')
            except (Invalid, KeyError, ArithmeticError, ValueError) as exc:
                bad.append(f'{case.get("name", "")}: {exc}')
        results.append(_item('M5', not bad, '; '.join(bad[:3])))

    # M6: không nằm trong danh sách chặn và chưa bị từ chối / bỏ qua
    blocked = is_blocked(source['document_id'], source['latex'])
    if blocked:
        results.append(
            _item('M6', False, 'Trong danh sách chặn (nghi sai): ' + blocked.get('reason', ''))
        )
    elif record['status'] in ('rejected', 'stale'):
        results.append(_item('M6', False, 'Bản nháp đã bị từ chối, bỏ qua hoặc hết hiệu lực.'))
    else:
        results.append(_item('M6', True))

    return {
        'passed': all(r['ok'] is not False for r in results),
        'at': datetime.now(UTC).isoformat(),
        'checker_version': CHECKER_VERSION,
        'digest': digest(record),
        'results': results,
    }


def is_valid(record: dict) -> bool:
    """Kết quả đã lưu còn hiệu lực với bản ghi hiện tại và đã đạt (chưa kể trạng thái hiện tại: xem ``Registry``)."""
    saved = record.get('machine_check')
    return bool(
        saved
        and saved.get('passed')
        and saved.get('checker_version') == CHECKER_VERSION
        and saved.get('digest') == digest(record)
    )
