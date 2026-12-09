"""Phép tính phổ thông trong chat; giới hạn nghiệp vụ phải lấy từ nguồn truy hồi.

Không phê duyệt hay thực thi công thức nháp. Chỉ đổi đơn vị, hiệu và tỷ lệ
bằng Decimal; không cho mô hình ngôn ngữ tự tính hay tự chọn ngưỡng.
"""

from __future__ import annotations

import re
import unicodedata
from decimal import Decimal

from formula_lab.engine import UNITS, Invalid, expression, number
from query.numbers import NUMBER, normalize, normalize_minus

_NUM = rf"[+-]?{NUMBER}"
_UNITS = {u.lower(): u for u in UNITS}
_QTY = re.compile(rf"({_NUM})\s*(MPa|kPa|Pa|bar|mL|L|mm|m|kg|g|s|min)(?![\w/])", re.I)


def _fold(s):
    return ''.join(
        c
        for c in unicodedata.normalize('NFD', s.lower().replace('đ', 'd'))
        if unicodedata.category(c) != 'Mn'
    )


def _fmt(v):
    return (
        format(v, 'f').rstrip('0').rstrip('.').replace('.', ',')
        if '.' in format(v, 'f')
        else format(v, 'f')
    )


_ROUND = Decimal('0.0001')
_UNIT_TOKEN = '|'.join(re.escape(u) for u in sorted(_UNITS, key=len, reverse=True) if u.isalpha())
_MEASURED = r'(?:chi thi|chi|do duoc|doc duoc|so chi|gia tri do)'
_REFERENCE = r'(?:gia tri chuan|gia tri that|gia tri thuc|gia tri dung|chuan)'


_LIMIT = rf'±\s*({_NUM})\s*%\s*(gia tri doc|gia tri do|gia tri chuan)'
_BASIS_LABEL = {
    'gia tri doc': 'giá trị đọc',
    'gia tri do': 'giá trị đo',
    'gia tri chuan': 'giá trị chuẩn',
}


def _labeled_number(text, labels):
    # "(?<!chuan )": trong "hệ thống chuẩn chỉ 197" số 197 là của giá trị chuẩn, không phải số chỉ.
    return re.search(
        rf'(?<!chuan )\b{labels}\b\s*(?:chi\s+|la\s+|bang\s+|[=:]\s*)?({_NUM})'
        rf'(?:\s*({_UNIT_TOKEN})(?![\w/]))?',
        text,
    )


def _reading_pair(text):
    """(số chỉ, giá trị chuẩn, đơn vị chung) người dùng đưa; None nếu thiếu hoặc lệch đơn vị."""
    measured, reference = _labeled_number(text, _MEASURED), _labeled_number(text, _REFERENCE)
    if not measured or not reference:
        return None
    units = {m[2] for m in (measured, reference) if m[2]}
    if len(units) > 1:
        return None
    unit = f' {_UNITS[units.pop()]}' if units else ''
    return number(normalize(measured[1])), number(normalize(reference[1])), unit


def _reading_error(text):
    """Sai số tuyệt đối/tương đối giữa số chỉ và giá trị chuẩn người dùng đưa, đơn vị là tùy chọn.

    Δ = số chỉ − giá trị chuẩn; δ = Δ / giá trị chuẩn × 100 (cùng cách tính với công thức trong QTKĐ).
    """
    if (
        'sai so' not in text
        or 'van an toan' in text
        or not re.search(r'tuyet doi|tuong doi|phan tram', text)
    ):
        return None
    pair = _reading_pair(text)
    if not pair:
        return None
    measured, reference, unit = pair
    diff = expression('a-b', {'a': measured, 'b': reference})
    percent = expression('d/p*100', {'d': diff, 'p': reference})
    percent = percent.quantize(_ROUND) or Decimal(0)
    return (
        f"Sai số tuyệt đối: **{_fmt(diff)}{unit}**.\n\nSai số tương đối: **{_fmt(percent)} %**.\n\n"
        'Δ = số chỉ − giá trị chuẩn; δ = Δ / giá trị chuẩn × 100.',
        [],
    )


def _reading_compliance(text, question, retrieve):
    """Đạt/không đạt cho số chỉ so với giá trị chuẩn; giới hạn "± X % giá trị đọc/chuẩn" phải lấy từ nguồn."""
    if 'sai so' not in text or 'van an toan' in text or not re.search(r'\bdat\b', text):
        return None
    pair = _reading_pair(text)
    if not pair:
        return None
    measured, reference, unit = pair
    diff = expression('a-b', {'a': measured, 'b': reference})
    answer = f'Sai số Δ = số chỉ − giá trị chuẩn = **{_fmt(diff)}{unit}**.'
    rule, refs = _rule(question, retrieve, _LIMIT)
    if not rule:
        return (
            answer + '\n\nChưa đủ nguồn xác định giới hạn cho phép để kết luận đạt/không đạt.',
            [],
        )
    rate = number(normalize(rule[1]))
    basis = reference if rule[2] == 'gia tri chuan' else measured
    limit = expression('v*r/100', {'v': abs(basis), 'r': rate})
    verdict = 'Đạt' if abs(diff) <= limit else 'Không đạt'
    return (
        f'{answer}\n\nGiới hạn: ±{_fmt(rate)} % {_BASIS_LABEL[rule[2]]} [1]; tại điểm này là ±{_fmt(limit)}{unit}. **{verdict}**.',
        refs,
    )


def _text(hit):
    return (hit.get('parent_payload') or hit['payload']).get('text', '')


def _rule(question, retrieve, pattern):
    try:
        hits = retrieve(question)
    except Exception:
        return None, []
    for hit in hits:
        match = re.search(pattern, _fold(_text(hit)))
        if match:
            return match, [hit]
    return None, []


_DIFFERENCE = re.compile(
    rf'\b(?:chenh lech|hieu)\s+(?:giua\s+)?({_NUM})\s*({_UNIT_TOKEN})?(?![\w/])'
    rf'\s+(?:va|voi)\s+({_NUM})\s*({_UNIT_TOKEN})?(?![\w/])'
)


def _difference(text):
    """Câu trả lời cho "chênh lệch giữa A và B" (trị tuyệt đối); None nếu đơn vị hai số lệch nhau."""
    match = _DIFFERENCE.search(text)
    if not match:
        return None
    first, first_unit, second, second_unit = match.groups()
    if first_unit != second_unit:
        return None
    a, b = number(normalize(first)), number(normalize(second))
    unit = f' {_UNITS[first_unit]}' if first_unit else ''
    result = expression('abs(a-b)', {'a': a, 'b': b})
    return f'Chênh lệch giữa {_fmt(a)}{unit} và {_fmt(b)}{unit}: **{_fmt(result)}{unit}**.'


_MEAN_WORD = re.compile(r'\b(?:trung binh|binh quan)\b')
# Số hiệu tài liệu không phải số liệu: "1.021:2014" (không có cách quanh dấu ':') và mã sau tên loại văn bản
# ("QTKĐ 1.021", "TCVN 6165:2009", "ISO/IEC 17025:2017"). "Năm 2023: 1000" hay "Lần 1.5: 1000" giữ nguyên số.
_DOCUMENT_CODE = re.compile(
    r'\b\d\.\d{3}:\d{4}\b'
    r'|\b(?:qtkd|qthc|dlvn|tcvn|iso(?:/iec)?)\s*\d+(?:[.\-]\d+)*(?:\s*:\s*\d{4}\b)?'
)
_MEAN_UNIT = '|'.join(
    re.escape(u) for u in sorted(_UNITS, key=len, reverse=True) if u not in ('1', 'delta_degc')
)
_MEAN_ITEM = rf'({_NUM})(?:\s*({_MEAN_UNIT})(?![\w/]))?'
_MEAN_LIST = re.compile(rf'{_MEAN_ITEM}(?:(?:\s*;\s*|,\s+|\s+va\s+){_MEAN_ITEM})+')
# Ngay trước dãy phải có dấu hiệu "đây là các giá trị", cách đầu dãy tối đa _MEAN_LEAD_CHARS ký tự.
_MEAN_LEAD = re.compile(
    r':|\b(?:cua|gom|la|lan luot|cac gia tri|lan do|so doc|ket qua|do duoc|thu duoc|doc duoc|cac so)\b'
)
_MEAN_LEAD_CHARS = 30
# Câu hỏi giới hạn, so sánh, tra cứu vị trí hay độ phân tán không phải "tính trung bình của dãy số này".
_MEAN_EXCLUDED = re.compile(
    r'\b(?:cho phep|gioi han|chenh lech|so sanh|phu luc|trang|thang do|do lech|phuong sai)\b|σ'
)
# Các từ này trùng chữ khác khi bỏ dấu ("bảng"/"bằng", "mỗi"/"mới", "điểm"/"diễm"), nên so trên chữ còn dấu;
# chỉ khi câu hoàn toàn không có dấu mới so trên chữ đã bỏ dấu.
_MEAN_EXCLUDED_ACCENT = re.compile(r'\b(?:mục|điều|bảng|khoản|chương|điểm|mỗi)\b')
_MEAN_EXCLUDED_PLAIN = re.compile(r'\b(?:muc|dieu|bang(?! bao)|khoan|chuong|diem|moi)\b')

# Phần tử là một phần của biểu thức, độ không đảm bảo hay dải số: không đọc thành số đơn.
_MEAN_AFTER_BAD = re.compile(r'\s*(?:±|/|\^|×|\*|÷|x\s*\d|[-–—]\s*\d)')
_MEAN_BEFORE_BAD = re.compile(r'(?:±|/|\^|×|\*|÷|\d\s*x|\d\s*[-–—])\s*$')
# Dãy phải đứng riêng, không dính vào ký hiệu nào khác. Trước số đầu chỉ được là đầu câu, một từ cách bằng khoảng
# trắng, ':' hoặc '('; sau số cuối (kể cả đơn vị) chỉ được là hết câu, '?', '!', ')', dấu chấm hết câu, hoặc dấu
# phẩy/chấm phẩy/khoảng trắng rồi một từ. Như vậy "+/- 0,1", "1e3", "30²", "2½", "· 2", "~10", "≈ 10,2", "< 0,5",
# "10,4(2)", "...", "10,3.5" hay một phần tử không đọc được ở đầu/cuối dãy (dãy bắt đầu sau ',' hoặc ';') đều bị chặn.
_MEAN_START_OK = re.compile(r'(?:^|[^\W\d_]\s+|[:(]\s*)$')
_MEAN_END_OK = re.compile(r'\s*(?:$|[?!)]|\.(?![.\d])|[,;]?\s+(?=[^\W\d_]))')
# Từ xấp xỉ/cận ngay trước dãy và từ báo dãy chưa hết hoặc là dải số ngay sau dãy: giá trị không còn là số đơn.
_MEAN_START_WORD = re.compile(
    r'\b(?:khoang|xap xi|tam|chung|gan|tren|duoi|hon|tu|den|toi|toi da|toi thieu|it nhat|vuot)\s*$'
)
_MEAN_END_WORD = re.compile(r'[,;]?\s*(?:v\.?\s*v\b|vv\b|etc\b|va\b|hoac\b|den\b|toi\b|tro\b)')
_ONE_DOT = re.compile(r'[+-]?(\d+)\.(\d+)')
_AMBIGUOUS_DOTS = (
    'Chưa rõ dấu chấm trong {} là dấu thập phân hay dấu ngăn nghìn. '
    'Vui lòng viết lại, ví dụ 1400 hoặc 1,4.'
)


def _mean_values(raws):
    """Đọc số trong dãy; dấu chấm đơn là thập phân nếu có số nào không giống nhóm nghìn, ngược lại là mơ hồ.

    Trả (danh sách số đã đọc, None) hoặc (None, câu hỏi lại).
    """
    dotted = [i for i, r in enumerate(raws) if _ONE_DOT.fullmatch(r)]
    decimal = any(
        len(m[2]) != 3 or m[1].startswith('0') or len(m[1]) > 3
        for m in (_ONE_DOT.fullmatch(raws[i]) for i in dotted)
    )
    if dotted and not decimal:
        return None, _AMBIGUOUS_DOTS.format('; '.join(raws[i] for i in dotted))
    fixed = [r.replace('.', ',') if i in dotted else r for i, r in enumerate(raws)]
    return [number(normalize(r)) for r in fixed], None


def _mean(text, message=''):
    """Trung bình cộng của dãy số người dùng liệt kê khi ý định rõ; None nếu không chắc hoặc sai ngữ cảnh.

    Cần đủ ba điều kiện: có từ "trung bình/bình quân", ngay trước dãy có dấu hiệu "đây là các giá trị",
    và câu không hỏi giới hạn, so sánh hay vị trí trong tài liệu. Dãy có ±, +/-, /, ^, ×, số mũ, dấu xấp xỉ
    hay cận, "...", dải số hay có nhiều dãy thì trả None để RAG xử lý; dấu chấm không phân biệt được thập phân/nghìn thì hỏi lại.
    """
    text = normalize_minus(text)
    if not _MEAN_WORD.search(text) or _MEAN_EXCLUDED.search(text):
        return None
    raw = message.lower()
    excluded = _MEAN_EXCLUDED_PLAIN if _fold(raw) == raw else _MEAN_EXCLUDED_ACCENT
    if excluded.search(raw if excluded is _MEAN_EXCLUDED_ACCENT else text):
        return None
    clean = _DOCUMENT_CODE.sub(' ', text)
    lists = list(_MEAN_LIST.finditer(clean))
    if len(lists) != 1:
        return None
    found = lists[0]
    if not _MEAN_LEAD.search(clean[max(0, found.start() - _MEAN_LEAD_CHARS) : found.start()]):
        return None
    head = clean[: found.start()]
    if not _MEAN_START_OK.search(head) or _MEAN_START_WORD.search(head):
        return None
    if not _MEAN_END_OK.match(clean, found.end()) or _MEAN_END_WORD.match(clean, found.end()):
        return None
    items = list(re.finditer(_MEAN_ITEM, found.group(0)))
    for item in items:
        start, end = found.start() + item.start(), found.start() + item.end()
        before = clean[:start]
        if _MEAN_AFTER_BAD.match(clean, end) or _MEAN_BEFORE_BAD.search(before):
            return None
        if item.group(1)[0] in '+-' and re.search(r'\d\s*$', before):
            return None
    values, ask = _mean_values([item.group(1) for item in items])
    if ask:
        return ask
    units = {item.group(2) for item in items if item.group(2)}
    if len(units) > 1:
        return 'Không tính được trung bình: các giá trị không cùng đơn vị.'
    unit = f' {_UNITS[units.pop()]}' if units else ''
    mean = expression('mean(x)', {'x': values}).quantize(_ROUND)
    total = sum(values, Decimal(0))
    shown = '; '.join(_fmt(v) for v in values)
    return (
        f'Trung bình cộng của {len(values)} giá trị ({shown}): **{_fmt(mean)}{unit}**.\n\n'
        f'x̄ = (x₁ + … + xₙ) / n = {_fmt(total)}{unit} / {len(values)}.'
    )


def try_basic_calc(message, retrieve):
    try:
        return _try_basic_calc(message, retrieve)
    except (Invalid, ArithmeticError, ValueError):
        return (
            'Không tính được: số liệu không hợp lệ hoặc ngoài miền tính toán. Vui lòng kiểm tra số và đơn vị.',
            [],
        )


def _try_basic_calc(message, retrieve):
    """(câu trả lời, nguồn truy hồi) hoặc None nếu ngoài phép tính hỗ trợ."""
    text = _fold(message)
    reading = _reading_error(text) or _reading_compliance(text, message, retrieve)
    if reading:
        return reading
    difference = _difference(text)
    if difference:
        return difference, []
    mean = _mean(text, message)
    if mean:
        return mean, []
    quantities = [
        (number(normalize(m[1])), _UNITS[m[2].lower()], m.start()) for m in _QTY.finditer(message)
    ]
    if not quantities:
        return None
    if re.search(r'\b(quy doi|chuyen doi|doi\s+.+?\s+sang)\b', text):
        target = re.search(r'\b(?:sang|thanh)\s+(\w+)\b', text)
        if target and target[1] in _UNITS and len(quantities) == 1:
            value, unit, _ = quantities[0]
            dst = _UNITS[target[1]]
            if UNITS[unit][0] == UNITS[dst][0]:
                result = expression(
                    'x*a/b', {'x': value, 'a': Decimal(UNITS[unit][1]), 'b': Decimal(UNITS[dst][1])}
                )
                return (
                    f"{_fmt(value)} {unit} = **{_fmt(result)} {dst}**.",
                    [],
                )
        return 'Không đổi được: đơn vị chưa hỗ trợ hoặc không cùng đại lượng.', []
    if 'van an toan' in text and ('sai so' in text or 'co dat' in text):
        # Nhãn gắn với từng số, không phụ thuộc thứ tự mở van/chỉnh đặt.
        def labeled(pattern):
            match = re.search(
                rf'{pattern}\s*(?:[a-z_]+\s*)?(?:=\s*)?({_NUM})\s*(mpa|kpa|pa|bar)\b', text
            )
            return (number(normalize(match[1])), _UNITS[match[2]]) if match else None

        opened = labeled(r'(?:ap suat mo van|mo o|pm)')
        setpoint = labeled(r'(?:ap suat chinh dat|chinh dat|pcd)')
        if not opened or not setpoint:
            return None
        pm, pu = opened
        pcd, cu = setpoint
        if pcd <= 0 or pm < 0:
            return (
                'Không tính được: áp suất chỉnh đặt phải lớn hơn 0 và áp suất mở van không âm.',
                [],
            )
        pm = expression('x*a/b', {'x': pm, 'a': Decimal(UNITS[pu][1]), 'b': Decimal(UNITS[cu][1])})
        diff = expression('a-b', {'a': pm, 'b': pcd})
        percent = expression('d/p*100', {'d': diff, 'p': pcd})
        answer = f"Sai số áp suất chỉnh đặt: **{_fmt(diff)} {cu}**.\n\nSai số tương đối: **{_fmt(percent)} %**."
        rule, refs = _rule(
            'Theo QTKĐ 1.061 sai số áp suất chỉnh đặt van an toàn cho phép không nhỏ hơn',
            retrieve,
            rf'sai so ap suat chinh dat[^\n]*?±\s*({_NUM})\s*%[^\n]*?khong nho hon\s*±\s*({_NUM})\s*bar',
        )
        if rule:
            rate, floor = [number(normalize(x)) for x in rule.groups()]
            limit = max(
                expression('p*r/100', {'p': pcd, 'r': rate}),
                expression(
                    'f*a/b', {'f': floor, 'a': Decimal(UNITS['bar'][1]), 'b': Decimal(UNITS[cu][1])}
                ),
            )
            verdict = 'Đạt' if abs(diff) <= limit else 'Không đạt'
            answer += f"\n\nGiới hạn: ±{_fmt(rate)} % áp suất chỉnh đặt, nhưng không nhỏ hơn ±{_fmt(floor)} bar [1]; tại điểm này là ±{_fmt(limit)} {cu}. **{verdict}**."
        else:
            answer += '\n\nChưa đủ nguồn xác định giới hạn cho phép để kết luận đạt/không đạt.'
        return answer, refs
    tolerance = re.search(rf'({_NUM})\s*%', text)
    percent_of = re.search(rf'{_NUM}\s*%\s*cua\b', text)
    if (
        tolerance
        and len(quantities) == 1
        and ('sai so tuyet doi' in text or 'tinh' in text or percent_of)
    ):
        val, unit, _ = quantities[0]
        rate = number(normalize(tolerance[1]))
        if val < 0 or rate < 0:
            return 'Không tính được: giá trị và tỷ lệ sai số phải không âm.', []
        result = expression('x*r/100', {'x': val, 'r': rate})
        sign = '± ' if 'sai so' in text else ''
        return (
            f"{_fmt(rate)} % × {_fmt(val)} {unit} = **{sign}{_fmt(result)} {unit}**.",
            [],
        )
    if 'ban tao ap' in text and 'tut ap' in text:
        pressure = [(v, u) for v, u, _ in quantities if UNITS[u][0] == 'pressure']
        if len(pressure) != 1:
            return None
        match, refs = _rule(
            'Theo QTKĐ 1.062 độ tụt áp sau 5 phút không vượt quá giới hạn áp suất làm việc tối đa',
            retrieve,
            rf'(?:do )?tut ap[^\n]*?khong (?:duoc )?vuot qua\s*({_NUM})\s*%[^\n]*?gioi han ap suat lam viec toi da',
        )
        if not match:
            return (
                'Chưa tìm thấy nguồn xác nhận tỷ lệ độ tụt áp cho phép. Vui lòng cung cấp tỷ lệ hoặc tài liệu phù hợp.',
                [],
            )
        rate = number(normalize(match[1]))
        value, unit = pressure[0]
        if value <= 0 or rate < 0:
            return 'Không tính được: giới hạn áp suất phải dương và tỷ lệ không âm.', []
        result = expression('x*r/100', {'x': value, 'r': rate})
        return (
            f"Theo nguồn, độ tụt áp không vượt quá {_fmt(rate)} % giới hạn áp suất làm việc tối đa [1].\n\n{_fmt(rate)} % × {_fmt(value)} {unit} = **{_fmt(result)} {unit}**.",
            refs,
        )
    return None
