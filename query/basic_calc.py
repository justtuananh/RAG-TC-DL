"""Phép tính phổ thông trong chat; giới hạn nghiệp vụ phải lấy từ nguồn truy hồi.

Không phê duyệt hay thực thi công thức nháp. Chỉ đổi đơn vị, hiệu và tỷ lệ
bằng Decimal; không cho mô hình ngôn ngữ tự tính hay tự chọn ngưỡng.
"""

from __future__ import annotations

import re
import unicodedata
from decimal import Decimal

from formula_lab.engine import UNITS, Invalid, expression, number
from query.numbers import (
    NUMBER,
    dot_style,
    is_one_dot,
    normalize,
    normalize_dotted,
    normalize_minus,
)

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
        or not re.search(r'tuyet doi|tuong doi|phan tram|\btinh\b', text)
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
    rf'\b(?:chenh lech|do chenh|hieu)\s+(?:giua\s+)?({_NUM})\s*({_UNIT_TOKEN})?(?![\w/])'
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
# Dấu hiệu "đây là các giá trị" phải KỀ dãy. "của/là/gồm" chỉ tính khi giữa nó và số đầu chỉ có khoảng trắng, ':'
# hoặc '(' ("của áp kế tại 10, 20" là của thiết bị, không phải của dãy). Các dấu hiệu hẹp được cách số đầu tối đa
# _MEAN_LEAD_CHARS ký tự, và đoạn cách đó chỉ gồm từ đệm.
_MEAN_LEAD_ADJACENT = re.compile(r'(?:\b(?:cua|la|gom)|:)[\s:(]*$')
_MEAN_LEAD_NARROW = re.compile(
    r'(?::|\b(?:lan luot|cac gia tri|(?:cac|\d+) lan (?:do|doc)|so doc|ket qua|do duoc|thu duoc|doc duoc'
    r'|cac so(?!\s+doc)))(?P<gap>[^\d]*)$'
)
_MEAN_LEAD_CHARS = 12
_MEAN_LEAD_FILLER = re.compile(
    r'(?:[\s:(]|\b(?:la|gom|lan|luot|nhu|sau|duoc|do|chi|cac|deu|bang)\b)*'
)
# Từ chỉ vị trí/điểm đo/mức tải giữa "trung bình" và dãy: dãy là các điểm đo, không phải các giá trị cần lấy trung
# bình. "tại các lần đo" (câu khách) là các lần đo, không phải điểm đo. "ở" trùng chữ khác khi bỏ dấu ("ô", "ơ") nên
# câu có dấu đổi "ở" thành "oo" trước khi bỏ dấu; câu hoàn toàn không dấu thì "o" là "ở". "điểm" đã bị loại cả câu
# (_MEAN_EXCLUDED_ACCENT/_PLAIN).
_MEAN_POINT = re.compile(
    r'\b(?:tai(?!\s+(?:cac\s+|moi\s+)?lan\b)|ung voi|tuong ung|cac muc|muc tai|thang|luu luong|oo)\b'
)
_MEAN_POINT_PLAIN = re.compile(r'\bo\b')
# "tại <một số + đơn vị>" ngay trước dấu ":"/"là"/"lần lượt là" mở dãy là điều kiện đo ("3 lần đo tại 20 °C: 10,2;
# 10,3; 10,1"), không phải điểm đo: bỏ đoạn đó trước khi xét _MEAN_POINT. Số điều kiện không nằm trong dãy (":" và
# "là" không nối phần tử) nên không bị lấy trung bình. Nhiều điểm ("tại 10, 20 bar: ...") là một dãy thứ hai nên
# vẫn bị chặn ở bước đếm dãy. Số điều kiện trùng một giá trị trong dãy ("tại 10 bar là: 10, 20, 30 bar") thì dãy
# có thể là các điểm đo: trả None.
_MEAN_CONDITION = re.compile(
    rf'\btai\s+(?P<num>{_NUM})(?:\s*(?:{_MEAN_UNIT})(?![\w/]))?\s*(?::|\b(?:lan luot(?:\s+la)?|la)\b)[\s:(]*$'
)
_O_ACCENT = re.compile(r'(?<!\w)ở(?!\w)')
# Câu hỏi đại lượng khác mà "trung bình" chỉ là bổ ngữ ("sai số trung bình lớn nhất", "sai số của giá trị trung
# bình so với ..."): không trả trung bình. "hiệu chuẩn" là nghiệp vụ, không phải "hiệu" (hiệu số); "min" sau số là
# đơn vị phút.
_MEAN_OTHER = re.compile(
    r'\b(?:lon nhat|nho nhat|max|(?<!\d )(?<!\d)min|so voi|hieu(?!\s+chuan)|chenh|gamma|do lap lai)\b|γ'
)
# "Tính X": X (tới dấu phẩy, khi, biết, với, của, nếu) là đại lượng được hỏi.
_MEAN_ASKED = re.compile(r'\btinh\b(?P<x>.*?)(?=[,.;:?!\n]|\b(?:khi|biet|voi|cua|neu)\b|$)')
_MEAN_ASK_FILLER = re.compile(
    r'\b(?:toan|giup|ho|dum|cho|toi|em|minh|ra|lai|nhe|gia tri|xem|thu|di|nao)\b|\s+'
)
_MEAN_QUESTION = re.compile(r'\b(?:bao nhieu|la gi|bang may)\b')
_MEAN_CLAUSE = re.compile(r'[.?!](?!\d)|\n')
_MEAN_COUNT_MISMATCH = 'Câu hỏi nêu {} {} nhưng có {} giá trị. Vui lòng kiểm tra lại.'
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
# Từ đứng ngay sau số cuối (chỉ cách bằng khoảng trắng) mà giống đơn vị/bậc số nhưng không thuộc _MEAN_UNIT
# ("10,4 K", "10,4 nghìn", "10,4 độ", "10 Hz"): không biết giá trị thật hay đơn vị chung của dãy. Từ ngắn (≤ 3
# chữ) bị coi là đơn vị trừ các hư từ tiếng Việt thường gặp sau dãy; từ dài hơn chỉ khi là đơn vị/bậc số đã biết.
_MEAN_TRAILING_WORD = re.compile(r'[^\S\n]+(?P<w>[^\W\d_]+(?:\s+tram)?)')
_MEAN_TRAILING_OK = frozenset(
    'la va thi nhe co con cho khi cua tai o oo roi sau hay voi nay ma the ve vay deu'.split()
)
_MEAN_TRAILING_UNIT = re.compile(
    r'(?:nghin|ngan|trieu|ty|ti|tram|chuc|dong|kelvin|volt|watt|ampe|newton|giay|phut|gio|ngay|lit|met|gam'
    r'|kilo|kilogam|ohm|phan tram)'
)
# "trung bình" kèm định ngữ là một loại trung bình khác (bình phương, nhân, điều hòa, có trọng số, trượt...): trung
# bình cộng sẽ sai. Định ngữ nhiều chữ không mơ hồ thì chặn ở bất kỳ đâu trong câu; "nhân"/"cắt" chỉ khi đứng ngay
# sau "trung bình (cộng)".
_MEAN_KIND = re.compile(
    r'\b(?:trung binh|binh quan)(?:\s+cong)?\s+(?:nhan|cat|chan|le|log)\b'
    r'|\b(?:binh phuong|dieu hoa|trong so|truot|di dong|hinh hoc|toan phuong|quan phuong|can bac|luy thua'
    r'|gia quyen|logarit|lu?y tien|tich luy)\b'
)
# Câu chỉ lấy một phần dãy (đầu, cuối, loại bỏ, bỏ qua, trừ, không kể...): trung bình cả dãy sai.
_MEAN_SELECT = re.compile(
    r'\b(?:dau|cuoi|loai|bo qua|bo di|bo gia tri|tru|ngoai tru|khong ke|khong tinh|chi lay|chi tinh|lay ra'
    r'|gan nhat|sau cung|truoc do|tiep theo|thu (?:\d+|nhat|hai|ba|tu|nam))\b'
)
# Số lượng người dùng nêu ("5 lần đo", "năm lần đo", "3 giá trị"). Số đếm bằng chữ so trên chữ còn dấu ("sáu" khác
# "sau"); câu hoàn toàn không dấu thì bỏ "sau" vì trùng "sau" (phía sau).
_COUNT_DIGITS = {
    'hai': 2,
    'ba': 3,
    'bốn': 4,
    'tư': 4,
    'năm': 5,
    'lăm': 5,
    'sáu': 6,
    'bảy': 7,
    'tám': 8,
    'chín': 9,
}
_COUNT_NOUNS = {
    'lần đo': 'lần đo',
    'lần đọc': 'lần đọc',
    'giá trị': 'giá trị',
    'số': 'số',
    'kết quả': 'kết quả',
    'phép đo': 'phép đo',
}


def _count_pattern(fold):
    f = _fold if fold else (lambda s: s)
    unit = '|'.join(
        f(w) for w in _COUNT_DIGITS if not (fold and w == 'sáu') and w not in ('tư', 'lăm')
    )
    tail = '|'.join(
        ['một', 'mốt', *_COUNT_DIGITS] if not fold else ['mot', *(_fold(w) for w in _COUNT_DIGITS)]
    )
    ten = f('mười|mươi')
    words = rf'(?:(?:{unit})\s+)?(?:{ten})(?:\s+(?:{tail}))?|{unit}'
    nouns = '|'.join(re.escape(f(n)) for n in _COUNT_NOUNS)
    return re.compile(rf'(?<![\w.,])(?P<n>\d+|{words})\s+(?P<noun>{nouns})\b')


_MEAN_COUNT = _count_pattern(fold=True)
_MEAN_COUNT_ACCENT = _count_pattern(fold=False)
_COUNT_WORD = {f(w): v for w, v in _COUNT_DIGITS.items() for f in (str, _fold)}
_COUNT_WORD.update({'một': 1, 'mốt': 1, 'mot': 1})


def _count_value(raw):
    """Giá trị của số đếm ("5", "năm", "mười hai", "hai mươi mốt"); None nếu không đọc được."""
    if raw.isdigit():
        return int(raw)
    words = raw.split()
    tens = next((i for i, w in enumerate(words) if _fold(w) == 'muoi'), None)
    if tens is None:
        return _COUNT_WORD.get(words[0])
    head = _COUNT_WORD.get(words[0], 0) if tens else 1
    tail = _COUNT_WORD.get(words[tens + 1], 0) if tens + 1 < len(words) else 0
    return head * 10 + tail


def _stated_counts(clean, raw, plain):
    """{số lượng: danh từ} người dùng nêu trong câu."""
    found = {}
    for m in _MEAN_COUNT.finditer(clean):
        if m.group('n').isdigit():
            found[int(m.group('n'))] = m.group('noun')
    words = _MEAN_COUNT if plain else _MEAN_COUNT_ACCENT
    for m in words.finditer(clean if plain else unicodedata.normalize('NFC', raw)):
        if not m.group('n').isdigit():
            found[_count_value(m.group('n'))] = m.group('noun')
    nouns = {_fold(k): v for k, v in _COUNT_NOUNS.items()}
    return {n: nouns.get(_fold(noun), noun) for n, noun in found.items() if n}


_AMBIGUOUS_DOTS = (
    'Chưa rõ dấu chấm trong {} là dấu thập phân hay dấu ngăn nghìn. '
    'Vui lòng viết lại, ví dụ 1400 hoặc 1,4.'
)


def _mean_values(raws):
    """Đọc số trong dãy theo ``dot_style``: dấu chấm đơn là thập phân nếu có số nào không giống nhóm nghìn, ngược lại
    là mơ hồ.

    Trả (danh sách số đã đọc, None) hoặc (None, câu hỏi lại).
    """
    style = dot_style(raws)
    if style == 'ambiguous':
        return None, _AMBIGUOUS_DOTS.format('; '.join(r for r in raws if is_one_dot(r)))
    return [number(normalize_dotted(r, style)) for r in raws], None


def _asks_other_quantity(text):
    """Câu hỏi tính đại lượng khác mà "trung bình" chỉ là bổ ngữ (đã bỏ dấu)."""
    if _MEAN_OTHER.search(text):
        return True
    for asked in _MEAN_ASKED.finditer(text):
        x = asked.group('x')
        if _MEAN_ASK_FILLER.sub('', x) and not _MEAN_WORD.search(x):
            return True
    questions = [c for c in _MEAN_CLAUSE.split(text) if _MEAN_QUESTION.search(c)]
    return bool(questions) and not any(_MEAN_WORD.search(c) for c in questions)


def mean_is_asked(message):
    """Câu hỏi đúng là hỏi trung bình (không phải đại lượng khác mà "trung bình" chỉ là bổ ngữ)."""
    return not _asks_other_quantity(_fold(message))


def _lead_adjacent(head):
    """Ngay trước dãy có dấu hiệu "đây là các giá trị" (xem ``_MEAN_LEAD_ADJACENT``/``_MEAN_LEAD_NARROW``)."""
    if _MEAN_LEAD_ADJACENT.search(head):
        return True
    narrow = _MEAN_LEAD_NARROW.search(head[-40:])
    if not narrow:
        return False
    gap = narrow.group('gap')
    return len(gap) <= _MEAN_LEAD_CHARS and bool(_MEAN_LEAD_FILLER.fullmatch(gap))


def _between_mean_and_list(text, found):
    """Đoạn chữ giữa từ "trung bình" gần dãy nhất và dãy (dãy có thể đứng trước hay sau từ đó)."""
    before = [m for m in _MEAN_WORD.finditer(text) if m.end() <= found.start()]
    if before:
        return before[-1].end(), found.start()
    after = next((m for m in _MEAN_WORD.finditer(text) if m.start() >= found.end()), None)
    return found.end(), after.start() if after else found.end()


# Dãy chỉ ngăn bằng dấu cách ("100 200 300 bar"): từ ba số, không kề dấu ngăn khác hay dấu âm.
_SPACE_LIST = re.compile(r'(?<![\w.,+-])\d+(?:[.,]\d+)?(?: \d+(?:[.,]\d+)?){2,}(?![\w.,])')
_NUMBER_TOKEN = re.compile(NUMBER)


def _split_space_list(text):
    """Viết dãy ngăn bằng dấu cách thành dãy ngăn bằng ';' khi không mơ hồ: ``query.numbers`` cũng đọc đó là các số
    riêng ("1 000 2 000" là hai số, không đụng) và trước dãy không có ',' / ';' (dãy trộn hai kiểu ngăn)."""

    def split(found):
        run = found.group(0)
        mixed = re.search(r'\d\s*[,;]\s*$', text[: found.start()])
        if mixed or _NUMBER_TOKEN.findall(run) != run.split():
            return run
        return run.replace(' ', '; ')

    return _SPACE_LIST.sub(split, text)


def _mean(text, message=''):
    """Trung bình cộng của dãy số người dùng liệt kê khi ý định rõ; None nếu không chắc hoặc sai ngữ cảnh.

    Cần đủ các điều kiện: có từ "trung bình/bình quân"; dấu hiệu "đây là các giá trị" kề dãy; giữa "trung bình" và
    dãy không có từ chỉ điểm đo/mức tải ("tại", "ở", "các mức", "thang"...); câu hỏi đúng là trung bình, không phải
    đại lượng khác ("tính γ", "lớn nhất", "so với", mệnh đề hỏi "sai số bằng bao nhiêu"); và câu không hỏi giới
    hạn, so sánh hay vị trí trong tài liệu. "n lần đo" khác số giá trị thì hỏi lại. Dãy có ±, +/-, /, ^, ×, số mũ, dấu xấp xỉ
    hay cận, "...", dải số hay có nhiều dãy thì trả None để RAG xử lý; dấu chấm không phân biệt được thập phân/nghìn thì hỏi lại.
    """
    raw = message.lower()
    plain = _fold(raw) == raw
    if not plain:
        text = _fold(_O_ACCENT.sub('oo', raw))
    text = normalize_minus(text)
    if not _MEAN_WORD.search(text) or _MEAN_EXCLUDED.search(text):
        return None
    excluded = _MEAN_EXCLUDED_PLAIN if plain else _MEAN_EXCLUDED_ACCENT
    if excluded.search(text if plain else raw):
        return None
    if _asks_other_quantity(text) or _MEAN_KIND.search(text) or _MEAN_SELECT.search(text):
        return None
    clean = _split_space_list(_DOCUMENT_CODE.sub(' ', text))
    lists = list(_MEAN_LIST.finditer(clean))
    if len(lists) != 1:
        return None
    found = lists[0]
    head = clean[: found.start()]
    if not _lead_adjacent(head):
        return None
    start, end = _between_mean_and_list(clean, found)
    between = clean[start:end]
    condition = _MEAN_CONDITION.search(between) if end == found.start() else None
    if condition:
        between = between[: condition.start()]
    if _MEAN_POINT.search(between) or (plain and _MEAN_POINT_PLAIN.search(between)):
        return None
    if not _MEAN_START_OK.search(head) or _MEAN_START_WORD.search(head):
        return None
    if not _MEAN_END_OK.match(clean, found.end()) or _MEAN_END_WORD.match(clean, found.end()):
        return None
    items = list(re.finditer(_MEAN_ITEM, found.group(0)))
    # Trong dãy ngăn bằng ',' hoặc ';', "200 300" có thể là hai số thiếu dấu ngăn hoặc 200300: không đoán.
    if re.search(r'[,;]\s', found.group(0)) and any(
        re.search(r'\s', item.group(1)) for item in items
    ):
        return None
    trailing = _MEAN_TRAILING_WORD.match(clean, found.end())
    if trailing and not items[-1].group(2):
        word = trailing.group('w')
        first = word.split()[0]
        if (
            _MEAN_TRAILING_UNIT.fullmatch(word)
            or _MEAN_TRAILING_UNIT.fullmatch(first)
            or (len(first) <= 3 and first not in _MEAN_TRAILING_OK)
        ):
            if any(item.group(2) for item in items):
                return 'Không tính được trung bình: các giá trị không cùng đơn vị.'
            return None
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
    if condition:
        point, unsure = _mean_values([condition.group('num')])
        if unsure or point[0] in values:
            return None
    counts = _stated_counts(clean, raw, plain)
    if counts and set(counts) != {len(values)}:
        n = min(set(counts) - {len(values)})
        return _MEAN_COUNT_MISMATCH.format(n, counts[n], len(values))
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


_SYMBOL_ASSIGN = re.compile(rf'(?<![\w.,])[^\W\d_]\w*\s*[=:]\s*{_NUM}')


def try_basic_calc(message, retrieve):
    try:
        return _try_basic_calc(message, retrieve)
    except (Invalid, ArithmeticError, ValueError):
        return (
            'Không tính được: số liệu không hợp lệ hoặc ngoài miền tính toán. Vui lòng kiểm tra số và đơn vị.',
            [],
        )


def valve_verdict(pm, pcd, unit, retrieve):
    """Sai số áp suất chỉnh đặt của van an toàn và kết luận. ``pm`` và ``pcd`` cùng đơn vị ``unit``.

    Giới hạn ("± X % áp suất chỉnh đặt, không nhỏ hơn ± Y bar") chỉ lấy từ nguồn truy hồi; không có nguồn thì
    không kết luận.
    """
    diff = expression('a-b', {'a': pm, 'b': pcd})
    percent = expression('d/p*100', {'d': diff, 'p': pcd})
    answer = f"Sai số áp suất chỉnh đặt: **{_fmt(diff)} {unit}**.\n\nSai số tương đối: **{_fmt(percent)} %**."
    rule, refs = _rule(
        'Theo QTKĐ 1.061 sai số áp suất chỉnh đặt van an toàn cho phép không nhỏ hơn',
        retrieve,
        rf'sai so ap suat chinh dat[^\n]*?±\s*({_NUM})\s*%[^\n]*?khong nho hon\s*±\s*({_NUM})\s*bar',
    )
    if not rule:
        return (
            answer + '\n\nChưa đủ nguồn xác định giới hạn cho phép để kết luận đạt/không đạt.',
            refs,
        )
    rate, floor = [number(normalize(x)) for x in rule.groups()]
    limit = max(
        expression('p*r/100', {'p': pcd, 'r': rate}),
        expression(
            'f*a/b', {'f': floor, 'a': Decimal(UNITS['bar'][1]), 'b': Decimal(UNITS[unit][1])}
        ),
    )
    verdict = 'Đạt' if abs(diff) <= limit else 'Không đạt'
    answer += f"\n\nGiới hạn: ±{_fmt(rate)} % áp suất chỉnh đặt, nhưng không nhỏ hơn ±{_fmt(floor)} bar [1]; tại điểm này là ±{_fmt(limit)} {unit}. **{verdict}**."
    return answer, refs


def pressure_drop_verdict(maximum, unit, drop, retrieve):
    """Độ tụt áp cho phép của bàn tạo áp sau 5 phút (% giới hạn áp suất làm việc tối đa, lấy từ nguồn).

    ``drop``: độ tụt đo được cùng đơn vị; có thì kết luận đạt/không đạt, không có thì chỉ nêu giới hạn.
    """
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
    if maximum <= 0 or rate < 0:
        return 'Không tính được: giới hạn áp suất phải dương và tỷ lệ không âm.', []
    result = expression('x*r/100', {'x': maximum, 'r': rate})
    answer = f"Theo nguồn, độ tụt áp không vượt quá {_fmt(rate)} % giới hạn áp suất làm việc tối đa [1].\n\n{_fmt(rate)} % × {_fmt(maximum)} {unit} = **{_fmt(result)} {unit}**."
    if drop is not None:
        verdict = 'Đạt' if drop <= result else 'Không đạt'
        answer += f"\n\nĐộ tụt áp đo được {_fmt(drop)} {unit} so với giới hạn {_fmt(result)} {unit}: **{verdict}**."
    return answer, refs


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
        return valve_verdict(pm, pcd, cu, retrieve)
    tolerance = re.search(rf'({_NUM})\s*%', text)
    percent_of = re.search(rf'{_NUM}\s*%\s*cua\b', text)
    if (
        tolerance
        and len(quantities) == 1
        # Hai "ký hiệu = số" trở lên ("δmax = 0,2 %; δmin = 0,1 bar. Tính γ") là số liệu của một công thức,
        # không phải "x % của y": để công thức đã duyệt xử lý.
        and len(_SYMBOL_ASSIGN.findall(text)) < 2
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
        value, unit = pressure[0]
        return pressure_drop_verdict(value, unit, None, retrieve)
    return None
