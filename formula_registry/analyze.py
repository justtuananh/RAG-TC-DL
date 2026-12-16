"""Nhận diện bản nháp từ LaTeX của công thức và phần "trong đó" của tài liệu.

Từ ``\\overline{t}_{k} = \\frac{\\sum_{i=1}^{5} t_{i}}{5}`` và đoạn
"trong đó: t̄k - giá trị trung bình ..., °C / ti - số đọc lần đo thứ i, °C" ra:
biểu thức ``mean(t)``, biến ``t`` (danh sách số, "số đọc lần đo thứ i", °C), đơn vị kết quả °C và tên công thức.

Chỉ là gợi ý cho người rà soát: không đoán được thì để trống để người dùng nhập, không bao giờ tự duyệt.
"""

from __future__ import annotations

import ast
import re
import unicodedata

from formula_lab.engine import REGISTRY_UNITS as UNITS

from .validation import FUNCTIONS

# Chữ Hy Lạp (lệnh LaTeX hoặc ký tự Unicode) -> tên biến ASCII.
_GREEK = {
    'alpha': 'α',
    'beta': 'β',
    'gamma': 'γ',
    'delta': 'δ',
    'epsilon': 'ε',
    'varepsilon': 'ε',
    'zeta': 'ζ',
    'eta': 'η',
    'theta': 'θ',
    'vartheta': 'θ',
    'kappa': 'κ',
    'lambda': 'λ',
    'mu': 'μ',
    'nu': 'ν',
    'xi': 'ξ',
    'rho': 'ρ',
    'varrho': 'ρ',
    'sigma': 'σ',
    'tau': 'τ',
    'phi': 'φ',
    'varphi': 'φ',
    'chi': 'χ',
    'psi': 'ψ',
    'omega': 'ω',
    'Gamma': 'Γ',
    'Delta': 'Δ',
    'Theta': 'Θ',
    'Lambda': 'Λ',
    'Sigma': 'Σ',
    'Phi': 'Φ',
    'Psi': 'Ψ',
    'Omega': 'Ω',
}
GREEK_NAME = {v: k.lower().removeprefix('var') for k, v in _GREEK.items()}
GREEK_NAME.update({'∆': 'delta', 'µ': 'mu', '∂': 'partial'})  # ∂: QTKĐ 1.141 ghi số hiệu chính
_TIMES = {'\\times', '\\cdot', '×', '·', '∙', '*'}
_MINUS = {'-', '−', '–'}
_SKIP = {
    '\\left',
    '\\right',
    '\\,',
    '\\;',
    '\\!',
    '\\ ',
    '\\quad',
    '\\displaystyle',
    '\\limits',
    '\\big',
    '\\Big',
}
_BAR = {'\\overline', '\\bar'}

# Đơn vị viết trong tài liệu -> khoá đơn vị của engine.
_UNIT_ALIASES = {
    '°c': '°C',
    'oc': '°C',
    '℃': '°C',
    '0c': '°C',
    'độ c': '°C',
    '%rh': '%RH',
    '% rh': '%RH',
    'm/s²': 'm/s2',
    'm/s^2': 'm/s2',
    'kg/m³': 'kg/m3',
    'kg/m^3': 'kg/m3',
    'm²': 'm2',
    'mm²': 'mm2',
    'ml': 'mL',
    'l': 'L',
    'lít': 'L',
    'giây': 's',
    'phút': 'min',
    'pa·s': 'Pa.s',
    'pa · s': 'Pa.s',
    'pa.s': 'Pa.s',
    'mpa·s': 'mPa.s',
    'cst': 'cSt',
    'mm²/s': 'mm2/s',
    'mm2/s': 'mm2/s',
    '°c-1': '1/°C',
    '°c⁻¹': '1/°C',
    'oc-1': '1/°C',
    '1/°c': '1/°C',
    'ºc': '°C',
    'ºc-1': '1/°C',
    '1/oc': '1/°C',
    '1/ºc': '1/°C',
    'g/cm³': 'g/cm3',
    'kgf/cm²': 'kgf/cm2',
    'kg/cm2': 'kgf/cm2',
    'kg/cm²': 'kgf/cm2',
}
# Đơn vị ngoài bảng của bộ tính mà tài liệu dùng: gợi ý đúng như tài liệu viết (đơn vị tự nhập, không quy đổi).
_CUSTOM_UNITS = {
    'r/min': 'r/min',
    'vòng/min': 'vòng/min',
    'l/min': 'L/min',
    'l/h': 'L/h',
    'cm3': 'cm3',
    'cm³': 'cm3',
    'ω': 'Ω',
    'hz': 'Hz',
    'ph': 'pH',
}
# Số hiệu công thức viết cuối LaTeX ("... + U (5)") không phải thừa số.
_EQUATION_NUMBER = re.compile(r'\s+\(\s*\d{1,2}\s*\)\s*$')
# Đơn vị viết sau công thức ("..., r/min", "$ , °C (3)").
_TRAILING_UNIT = re.compile(r'\s*\$?\s*,\s*([^\s,;()$]{1,8})(?=\s*(?:[$(,;.]|hoặc|$))')

_TOKEN = re.compile(
    r'\\[A-Za-z]+|\\.|\d+(?:[.,]\d+)?|[A-Za-z]{3,}|[A-Z]{2}(?![a-z])|[A-Za-z]|[^\sA-Za-z\d]|\s+'
)


class _Unsupported(ValueError):
    """LaTeX ngoài phần biểu thức tính được (tích phân, hàm lạ, ...)."""


# Chữ số viết theo nhóm trong tài liệu ("1 000", "12\ 500,5", "3,484 4", "0,002 52"): nhóm phần nguyên đúng 3 chữ số;
# phần thập phân đã đủ 3 chữ số thì các chữ số sau khoảng trắng vẫn thuộc nó. "10 20" không phải một số.
_GAP = r'(?:[ \u00a0\u2009\u202f]|\\[ ,;:]|~)+'
_GROUPED_NUMBER = re.compile(
    rf'(?<![\d.,])(?:[1-9]\d{{0,2}}(?:{_GAP}\d{{3}}(?!\d))+(?:,\d+)?|\d+,\d{{3}}(?:{_GAP}\d{{1,3}}(?!\d))+)'
)
# Hai số còn đứng cạnh nhau là hai số riêng biệt (danh sách): không bao giờ hiểu thành phép nhân.
_ADJACENT_NUMBERS = re.compile(rf'\d{_GAP}\d')


def _join_digit_groups(latex):
    return _GROUPED_NUMBER.sub(lambda m: re.sub(_GAP, '', m[0]), latex)


def _tokens(latex):
    return [t for t in _TOKEN.findall(latex) if not t.isspace() and t not in _SKIP]


def _ascii(token):
    plain = unicodedata.normalize('NFD', token.replace('đ', 'd').replace('Đ', 'D'))
    return ''.join(c for c in plain if unicodedata.category(c) != 'Mn')


def _text(tokens):
    """Chữ thuần của một nhóm chỉ số: ``{ref}`` -> "ref", ``{ch1}`` -> "ch1", ``\\text{max}`` -> "max"."""
    out = []
    for t in tokens:
        if t in ('{', '}') or t in ('\\text', '\\mathrm', '\\rm', '\\mathit'):
            continue
        if t.startswith('\\') and t[1:] in _GREEK:
            out.append(GREEK_NAME[_GREEK[t[1:]]])
        elif t in GREEK_NAME:
            out.append(GREEK_NAME[t])
        elif re.fullmatch(r'[A-Za-z0-9]+', _ascii(t)):  # chỉ số tiếng Việt: "đ", "PTĐ"
            out.append(_ascii(t))
        elif t in (
            ',',
            '.',
            '(',
            ')',
            '/',
        ):  # "t_{ch(tg/g)}": dấu câu trong chỉ số, không thuộc tên biến
            continue
        else:
            raise _Unsupported(t)
    return ''.join(out)


def _text_parts(tokens):
    """Các phần của một nhóm chỉ số, tách ở dấu phẩy ngoài ngoặc ("k, tg/g" -> "k", "tgg")."""
    parts, buf, depth = [], [], 0
    for tok in tokens:
        if tok in ('(', '['):
            depth += 1
        elif tok in (')', ']'):
            depth = max(0, depth - 1)
        if tok == ',' and depth == 0:
            if buf:
                parts.append(_text(buf))
            buf = []
        else:
            buf.append(tok)
    if buf:
        parts.append(_text(buf))
    return [part for part in parts if part]


class _Symbol:
    """Một ký hiệu: gốc (t, Δt, ρ), các chỉ số dưới, có gạch trên (trung bình) hay không."""

    def __init__(self, base, subs=(), bar=False):
        self.base, self.subs, self.bar = base, list(subs), bar

    def key(self, drop=None):
        subs = [s for s in self.subs if s != drop]
        parts = [self.base] + subs + (['tb'] if self.bar else [])
        return '_'.join(p.lower() for p in parts if p)

    def match(self):
        """Dạng so khớp với ký hiệu viết thường trong "trong đó" ("tref", "ti", "Δt"): bỏ _ { } và gạch trên."""
        return (self.base + ''.join(self.subs)).replace('_', '').lower()


class _Parser:
    """Phân tích LaTeX vế phải thành biểu thức của engine (+ - * / **, sqrt, abs, mean)."""

    def __init__(self, tokens):
        self.t, self.i = tokens, 0
        self.symbols = {}  # key -> (_Symbol, kind)
        self.series_n = {}  # key -> số phần tử khi tổng có cận trên là số

    def peek(self, k=0):
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def take(self, expect=None):
        tok = self.peek()
        if tok is None or (expect is not None and tok != expect):
            raise _Unsupported(f'cần {expect}, gặp {tok}')
        self.i += 1
        return tok

    def group_tokens(self):
        """Nội dung một nhóm ``{...}`` hoặc một token đơn (``_i``)."""
        if self.peek() != '{':
            return [self.take()]
        self.take('{')
        start, level = self.i, 1
        while level:
            tok = self.take()
            level += (tok == '{') - (tok == '}')
        return self.t[start : self.i - 1]

    def sub_parser(self, tokens):
        p = _Parser(tokens)
        p.symbols, p.series_n = self.symbols, self.series_n
        return p

    def parse_group(self):
        p = self.sub_parser(self.group_tokens())
        out = p.expr()
        if p.peek() is not None:
            raise _Unsupported(p.peek())
        return out

    # expr := term (('+'|'-') term)*
    def expr(self):
        out = self.term()
        while self.peek() == '+' or self.peek() in _MINUS:
            op = '+' if self.take() == '+' else '-'
            out = f'{out}{op}{self.term()}'
        return out

    # term := power ((×|/|ngầm) power)*
    def term(self):
        out = self.power()
        while True:
            tok = self.peek()
            if tok in _TIMES:
                self.take()
                out = f'{out}*{self.power()}'
            elif tok in ('/', '\\div', ':'):
                self.take()
                out = f'{out}/{self.power()}'
            elif tok is not None and self._starts_atom(tok):
                # u(x), f(t): một ký hiệu sát ngoặc chỉ chứa một ký hiệu là hàm ("độ không đảm bảo của x"),
                # không phải tích u·x. Không đoán: để người rà soát nhập.
                if tok == '(' and re.fullmatch(r'[a-z0-9_]+', out) and self._function_call():
                    raise _Unsupported('ký hiệu hàm')
                out = f'{out}*{self.power()}'
            else:
                return out

    def _function_call(self):
        """Token hiện tại mở "(" và bên trong chỉ là một ký hiệu (có thể có chỉ số) rồi ")"."""
        level, inner = 0, []
        for tok in self.t[self.i :]:
            level += (tok == '(') - (tok == ')')
            inner.append(tok)
            if level == 0:
                break
        body = inner[1:-1]
        if not body or level != 0:
            return False
        try:
            p = _Parser(body)
            p.read_symbol()
            return p.peek() is None
        except _Unsupported:
            return False

    def _starts_atom(self, tok):
        return (
            tok in ('(', '[', '{', '\\frac', '\\dfrac', '\\tfrac', '\\sqrt', '\\pi', 'π', '\\sum')
            or tok in _BAR
            or bool(re.fullmatch(r'[A-Za-z]+|\d+(?:[.,]\d+)?', tok))
            or (tok.startswith('\\') and tok[1:] in _GREEK)
            or tok in GREEK_NAME
        )

    def power(self):
        if self.peek() in _MINUS:
            self.take()
            return f'-{self.power()}'
        if self.peek() == '+':
            self.take()
        out = self.atom()
        if self.peek() == '^':
            self.take()
            out = f'{out}**({self.parse_group()})'
        return out

    def atom(self):  # noqa: C901 - một nhánh cho mỗi dạng LaTeX
        tok = self.peek()
        if tok is None:
            raise _Unsupported('thiếu toán hạng')
        if re.fullmatch(r'\d+(?:[.,]\d+)?', tok):
            self.take()
            return tok.replace(',', '.')
        if tok in ('(', '['):
            close = ')' if tok == '(' else ']'
            self.take()
            out = self.expr()
            self.take(close)
            return f'({out})'
        if tok == '{':
            return f'({self.parse_group()})'
        if tok == '|':
            self.take()
            out = self.expr()
            self.take('|')
            return f'abs({out})'
        if tok in ('\\frac', '\\dfrac', '\\tfrac'):
            self.take()
            num_tokens = self.group_tokens()
            den_tokens = self.group_tokens()
            mean = self._mean(num_tokens, den_tokens) or self._mean_after(num_tokens, den_tokens)
            if mean:
                return mean
            num = self.sub_parser(num_tokens).full()
            den = self.sub_parser(den_tokens).full()
            return f'({num})/({den})'
        if tok == '\\sqrt':
            self.take()
            if self.peek() == '[':
                raise _Unsupported('căn bậc n')
            group = self.group_tokens()
            rss = self._rss_over(group)
            if rss:
                return rss
            p = self.sub_parser(group)
            out = p.full()
            if p.peek() is not None:
                raise _Unsupported(p.peek())
            return f'sqrt({out})'
        if tok in ('\\pi', 'π'):
            self.take()
            return '3.141592653589793'
        if tok == '\\sum':
            raise _Unsupported('tổng không ở dạng trung bình')
        return self.symbol_atom()

    def full(self):
        out = self.expr()
        if self.peek() is not None:
            raise _Unsupported(self.peek())
        return out

    def read_symbol(self):
        """Ký hiệu + chỉ số dưới: ``t_{ci}``, ``\\overline{t}_{k}``, ``\\overline{t_{k}}``, ``\\Delta t_{k}``, ``Δ_{H}``."""
        tok = self.take()
        if tok in _BAR:
            inner = self.sub_parser(self.group_tokens())
            sym = inner.read_symbol()
            if inner.peek() is not None:
                raise _Unsupported('gạch trên trên cả biểu thức')
            sym.bar = True
        elif tok.startswith('\\') and tok[1:] in _GREEK:
            sym = _Symbol(GREEK_NAME[_GREEK[tok[1:]]])
        elif tok in GREEK_NAME:
            sym = _Symbol(GREEK_NAME[tok])
        elif re.fullmatch(r'[A-Za-z]+', tok):  # một chữ, hoặc một từ viết liền ("driftvalue")
            sym = _Symbol(tok)
        else:
            raise _Unsupported(tok)
        # Δ/δ đứng sát một ký hiệu (Δt, δt_1) là một đại lượng, không phải tích.
        if sym.base in ('delta',) and not sym.bar and self.peek() and self.peek() != '_':
            nxt = self.peek()
            if re.fullmatch(r'[A-Za-z]+', nxt) or nxt in _BAR:
                inner = self.read_symbol()
                inner.base = f'delta_{inner.base}'
                sym = inner
        while self.peek() == '_':
            self.take()
            sym.subs.extend(_text_parts(self.group_tokens()))
        return sym

    def symbol_atom(self):
        sym = self.read_symbol()
        key = sym.key()
        self.symbols.setdefault(key, (sym, 'scalar'))
        return key

    def _mean(self, num_tokens, den_tokens):
        """``\\frac{\\sum_{i=1}^{N} x_{i}}{N}`` -> ``mean(x)`` với x là danh sách số."""
        p = self.sub_parser(num_tokens)
        if p.peek() != '\\sum':
            return None
        key = p._sum_over(den_tokens)
        return f'mean({key})' if key and p.peek() is None else None

    def _rss_over(self, group):
        """``\\sqrt{\\frac{\\sum_{i=1}^{n} x_{i}^{2}}{n-1}}`` -> ``rss(x)/sqrt(n-1)`` (độ lệch chuẩn mẫu)."""
        if not group or group[0] != '\\frac':
            return None
        p = self.sub_parser(group)
        p.take('\\frac')
        num_tokens = p.group_tokens()
        den_tokens = p.group_tokens()
        if p.peek() is not None:
            return None
        num = self.sub_parser(num_tokens)
        if num.peek() != '\\sum':
            return None
        num.take('\\sum')
        index = upper = None
        for _ in range(2):
            if num.peek() == '_':
                num.take()
                lower = num.group_tokens()
                if lower and re.fullmatch(r'[a-z]', lower[0]):
                    index = lower[0]
            elif num.peek() == '^':
                num.take()
                upper = _text(num.group_tokens())
        if not index or not upper:
            return None
        body_tokens = num.group_tokens() if num.peek() == '{' else [num.take()]
        if num.peek() is not None:
            return None
        body = self.sub_parser(body_tokens)
        sym = body.read_symbol()
        if body.peek() != '^':
            return None
        body.take('^')
        power = body.group_tokens() if body.peek() == '{' else [body.take()]
        if body.peek() is not None or power != ['2']:
            return None
        joined = next((s for s in sym.subs if len(s) <= 3 and s.endswith(index)), None)
        if joined is None:
            return None
        subs = [joined[:-1] if s == joined else s for s in sym.subs]
        key = _Symbol(sym.base, subs, sym.bar).key()
        self.symbols[key] = (sym, 'series')
        den = [t for t in den_tokens if t not in ('{', '}')]
        den = ['-' if t in ('−', '–') else t for t in den]
        if den != [upper, '-', '1']:
            return None
        return f'rss({key})/sqrt({upper}-1)'

    def _mean_after(self, num_tokens, den_tokens):
        """``\\frac{1}{n} \\sum_{i=1}^{n} x_{i}`` -> ``mean(x)``."""
        if num_tokens != ['1'] or self.peek() != '\\sum':
            return None
        key = self._sum_over(den_tokens)
        if not key:
            raise _Unsupported('tổng không ở dạng trung bình')
        return f'mean({key})'

    def _sum_over(self, den_tokens):
        """Đọc ``\\sum_{i=…}^{N} x_{i}`` (một ký hiệu) khi mẫu số đúng bằng N; trả khoá danh sách, hoặc None."""
        self.take('\\sum')
        index = upper = None
        for _ in range(2):
            if self.peek() == '_':
                self.take()
                lower = self.group_tokens()
                if len(lower) >= 1 and re.fullmatch(r'[a-z]', lower[0]):
                    index = lower[0]
            elif self.peek() == '^':
                self.take()
                upper = _text(self.group_tokens())
        den = (
            _text(den_tokens)
            if all(re.fullmatch(r'[A-Za-z0-9]+|[{}]', t) for t in den_tokens)
            else None
        )
        if not index or not upper or den != upper:
            return None
        if self.peek() == '{':
            body = self.sub_parser(self.group_tokens())
            sym = body.read_symbol()
            if body.peek() is not None:
                return None
        else:
            sym = self.read_symbol()
        # Chỉ số chạy đứng riêng ("x_i") hoặc viết liền sau chữ ("T_{ci}": chuẩn, lần thứ i).
        joined = next((s for s in sym.subs if len(s) <= 3 and s.endswith(index)), None)
        if joined is None:
            return None
        subs = [joined[:-1] if s == joined else s for s in sym.subs]
        key = _Symbol(sym.base, subs, sym.bar).key()
        self.symbols[key] = (sym, 'series')
        if upper.isdigit():
            self.series_n[key] = int(upper)
        return key


def _split_equation(latex):
    """Tách vế trái / vế phải theo dấu "=" ở mức ngoài cùng (đúng một dấu)."""
    level, at = 0, []
    for i, ch in enumerate(latex):
        level += (ch == '{') - (ch == '}')
        if ch == '=' and level == 0:
            at.append(i)
    if len(at) != 1:
        return None, latex
    return latex[: at[0]].strip(), latex[at[0] + 1 :].strip()


# ── phần "trong đó" ─────────────────────────────────────────────────────────

_PLACEHOLDER = re.compile(r'⟦(F\d+)⟧(?:\s*\$[^$]*\$)?')
_DEF_LINE = re.compile(
    r'^\s*[-–•+]?\s*(?P<sym>\$[^$]+\$|[^\s:–—,-]{1,16}(?:\s*,\s*[^\s:–—,-]{1,16})+|[^\s:–—-]{1,16}(?:\s*[^\s:–—-]{1,4})?)'
    r'\s*(?:[-–—:]|là)\s+(?P<rest>.+?)\s*[.;]?\s*$'
)
_UNIT_TAIL = re.compile(r'[,;]\s*(?:đơn vị(?: tính)?(?: là)?\s*)?\(?([^,;()]{1,12})\)?\s*[.;]?\s*$')
_UNIT_PAREN = re.compile(r'\(([^()]{1,12})\)\s*[.;]?\s*$')


def unit_key(text):
    """Đơn vị trong tài liệu ("°C", "kg/m³", "(Pa)") -> khoá engine, hoặc '' nếu không hỗ trợ."""
    raw = (text or '').strip().strip('()[].').strip()
    if not raw:
        return ''
    if raw in UNITS:
        return raw
    alias = _UNIT_ALIASES.get(raw.lower())
    if alias and alias in UNITS:
        return alias
    for key in UNITS:
        if key.lower() == raw.lower():
            return key
    return _CUSTOM_UNITS.get(raw.lower(), '')


def _symbol_match(latex):
    """Dạng so khớp của một ký hiệu LaTeX trong dòng định nghĩa, hoặc None nếu không phải một ký hiệu."""
    try:
        p = _Parser(_tokens(latex))
        sym = p.read_symbol()
        return sym.match() if p.peek() is None else None
    except _Unsupported:
        return None


def _segments(line):
    """Tách một dòng theo ";" nằm ngoài ngoặc và ngoài $...$ ("ρ: ... (kg/m³); g: ... (m/s²)")."""
    out, buf, depth, math = [], [], 0, False
    for ch in line:
        if ch == '$':
            math = not math
        elif not math and ch in '([':
            depth += 1
        elif not math and ch in ')]':
            depth = max(0, depth - 1)
        if ch == ';' and depth == 0 and not math:
            out.append(''.join(buf))
            buf = []
            continue
        buf.append(ch)
    out.append(''.join(buf))
    return [s.strip() for s in out if s.strip()]


def definitions(context, siblings=None):
    """Dòng định nghĩa ký hiệu ("trong đó: ...", mục "Tham số", "x - ...", "x: ...") ->
    {dạng so khớp: (ý nghĩa, đơn vị gốc, khoá đơn vị)}. Ký hiệu gặp trước được giữ."""
    found = {}
    siblings = siblings or {}
    for line in (context or '').splitlines():
        text = re.sub(r'^(trong đó|ở đây|với)\s*[:,]?\s*', '', line.strip(), flags=re.IGNORECASE)
        for segment in _segments(text):
            segment = _PLACEHOLDER.sub(
                lambda m: f'${siblings[m[1]]}$' if siblings.get(m[1]) else m[0], segment
            )
            m = _DEF_LINE.match(segment)
            if not m:
                continue
            sym_text = m['sym'].strip()
            names = [sym_text] if sym_text.startswith('$') else re.split(r'\s*,\s*', sym_text)

            def plain_match(name_):
                value = re.sub(r'[\s_{},./()]', '', name_).lower()
                for g, name in GREEK_NAME.items():
                    value = value.replace(g.lower(), name)
                return _ascii(value)  # "CPTĐ" -> "cptd", như khoá do _Parser sinh ra

            matches = []
            for name_ in names:
                if name_.startswith('$'):
                    match = _symbol_match(name_.strip('$'))
                else:
                    match = plain_match(name_)
                if match and re.fullmatch(r'[a-z0-9]+', match):
                    matches.append(match)
            # "tk, tg/g - ..." là một ký hiệu có chỉ số chứa dấu phẩy ("t_{k,tg/g}"), không phải hai ký hiệu.
            if not sym_text.startswith('$') and ',' in sym_text:
                joined = plain_match(sym_text)
                if joined and re.fullmatch(r'[a-z0-9]+', joined) and joined not in matches:
                    matches.append(joined)
            if not matches:
                continue
            rest = m['rest']
            unit_raw = ''
            um = _UNIT_TAIL.search(rest) or _UNIT_PAREN.search(rest)
            if um and unit_key(um[1]):
                unit_raw = um[1].strip()
                rest = rest[: um.start()].rstrip(' ,;')
            meaning = rest.strip().rstrip('.;,')
            if not meaning:
                continue
            meaning = meaning[0].upper() + meaning[1:]
            for match in matches:
                found.setdefault(match, (meaning, unit_raw, unit_key(unit_raw)))
    return found


def _defined(defs, sym):
    """Định nghĩa của một ký hiệu, chịu được chỉ số cụ thể khi tài liệu định nghĩa chỉ số chạy ``i``/``j``.

    "Δ₁, Δ₂" dùng định nghĩa của "Δᵢ" ("Δi - Sai số đo, bar") vì tài liệu chỉ viết một lần cho cả dãy.
    "t̄ch" (gạch trên) dùng định nghĩa của "tch,i" khi tài liệu chỉ định nghĩa số hạng có chỉ số.
    Không đoán gì thêm: chỉ đổi chỉ số cuối là số thành đúng ký tự chỉ số mà tài liệu dùng.
    """
    return _lookup(defs, sym.match(), allow_index=bool(sym.bar))


def _lookup(defs, match, *, allow_index=False):
    """(ý nghĩa, đơn vị gốc, khoá đơn vị) của dạng so khớp, có phép lùi chỉ số số -> i/j -> bỏ chỉ số."""
    if not match:
        return ('', '', '')
    if match in defs:
        return defs[match]
    tail = re.fullmatch(r'(.*?)(\d+)', match)
    if tail:
        for index in ('i', 'j'):
            if tail[1] + index in defs:
                return defs[tail[1] + index]
        if tail[1] and tail[1] in defs:  # "Δ₁" dùng định nghĩa của "Δ"
            return defs[tail[1]]
    if allow_index:
        for index in ('i', 'j'):
            if match + index in defs:  # t̄ch dùng định nghĩa của tch,i
                return defs[match + index]
    if match.startswith('delta') and match[5:] in defs:
        # Tài liệu viết "ch - số hiệu chính..." cho ký hiệu δch/Δch đã mất chữ Hy Lạp khi trích văn xuôi.
        value = defs[match[5:]]
        if any(k in value[0].lower() for k in ('hiệu chính', 'sai số', 'sai lệch', 'chênh lệch')):
            return value
    return ('', '', '')


def _around(context, latex):
    """Vị trí công thức trong đoạn ngữ cảnh (để ưu tiên định nghĩa sau công thức), -1 nếu không thấy."""
    for probe in (latex, latex.replace(' ', '')):
        at = (context or '').find(probe)
        if at >= 0:
            return at
    return -1


def _lead_in(before):
    """Dòng dẫn ngay trước công thức ("Áp suất thủy tĩnh:") làm tên khi tài liệu không định nghĩa vế trái."""
    # Bỏ phần đầu của chính dòng công thức ("$ " hoặc "⟦F001⟧ ") nếu công thức không đứng đầu dòng.
    if before and not before.endswith('\n'):
        before = before.rsplit('\n', 1)[0] if '\n' in before else ''
    lines = [x.strip() for x in before.splitlines() if x.strip()]
    if not lines:
        return ''
    last = re.sub(r'^[-–•+]\s*', '', lines[-1])
    if last.endswith(':') and 3 <= len(last) <= 150 and '$' not in last and '⟦' not in last:
        title = last.rstrip(':').strip()
        return title[0].upper() + title[1:]
    return ''


def describe(latex, context, fid=''):
    """Tên đại lượng mà công thức tính, theo chính tài liệu: dòng dẫn trước công thức hoặc định nghĩa vế trái.

    Công thức chưa chuyển được LaTeX thì lấy dòng dẫn trước chỗ giữ chỗ ``⟦fid⟧``. Không tìm thấy thì ''."""
    if latex:
        title = analyze(latex, context)['title']
        if title:
            return title
    at = (context or '').find(f'⟦{fid}⟧') if fid else -1
    return _lead_in(context[:at]) if at >= 0 else ''


def _variables_from_expression(expression):
    tree = ast.parse(expression, mode='eval')
    return sorted(
        {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id not in FUNCTIONS}
    )


def analyze(latex, context='', siblings=None):
    """LaTeX + đoạn ngữ cảnh -> gợi ý {title, expression, unit, variables, missing, notes}."""
    result = dict(title='', expression='', unit='', variables=[], missing=[], notes=[])
    latex = (latex or '').strip()
    if not latex or len(latex) > 2000:
        result['missing'].append('Chưa có công thức.')
        return result
    lhs, rhs = _split_equation(_EQUATION_NUMBER.sub('', latex))
    trailing = ''
    if lhs is not None:
        written = re.search(r'\s*,\s*([^\s,;()$]{1,8})\s*$', rhs)
        if written and unit_key(written[1]):
            trailing, rhs = unit_key(written[1]), rhs[: written.start()]
    percent = False
    if lhs is not None:
        lhs = re.sub(r'^\\?%\s*', '', lhs)
        stripped = re.sub(r'\s*\\?%\s*$', '', rhs)
        percent, rhs = stripped != rhs, stripped
    if lhs is None:
        result['notes'].append(
            'Công thức không có đúng một dấu "=" nên không tạo được biểu thức tính.'
        )
        return result
    at = _around(context, latex)
    after, before = (context[at:], context[:at]) if at >= 0 else (context or '', '')
    defs = definitions(after, siblings)
    for key, value in definitions(before, siblings).items():
        defs.setdefault(key, value)

    lhs_match = _symbol_match(lhs) if lhs else None
    if lhs_match:
        barred = bool(re.search(r'\\(?:overline|bar)\b', lhs))
        meaning, _raw, unit = _lookup(defs, lhs_match, allow_index=barred)
        if meaning or unit:
            result['title'] = meaning
            result['unit'] = unit
    # Dòng dẫn ngay trước công thức ("Áp suất thủy tĩnh:") là tên rõ nhất; không có thì dùng định nghĩa vế trái.
    result['title'] = _lead_in(before) or result['title']
    if not trailing and at >= 0:
        written = _TRAILING_UNIT.match(context, at + len(latex))
        trailing = unit_key(written[1]) if written else ''
    result['unit'] = result['unit'] or trailing
    if percent and not result['unit']:
        result['unit'] = '%'
    if at >= 0 and rhs.rstrip().endswith(('/', '*', '+', '−', '-', '×', '·')):
        # "Q = (V_FD×60)/ $ t": trong .docx mẫu số t bị tách khỏi đối tượng công thức.
        tail = context[at + len(latex) :]
        m = re.match(r'\s*\$\s*([A-Za-z](?:_\{?[A-Za-z0-9]+\}?)?)(?=\s|\(|,|;|\.|\n|$)', tail)
        if m:
            rhs = rhs.rstrip() + m[1]
            result['notes'].append(f'Bổ sung ký hiệu {m[1]} đứng ngay sau công thức vào vế phải.')
    rhs = _join_digit_groups(rhs)
    parser = _Parser(_tokens(rhs))
    try:
        if _ADJACENT_NUMBERS.search(rhs):
            raise _Unsupported('hai số đứng cạnh nhau')
        expression = parser.full()
        keys = _variables_from_expression(expression)
        if (
            not keys
            or len(keys) > 12
            or any(not re.fullmatch(r'[a-z][a-z0-9_]{0,39}', k) for k in keys)
        ):
            raise _Unsupported('tên biến')
    except (_Unsupported, SyntaxError, RecursionError):
        result['notes'].append(
            'Chưa chuyển được vế phải thành biểu thức tính; người rà soát cần nhập.'
        )
        return result
    result['expression'] = expression
    for key in keys:
        sym, kind = parser.symbols.get(key, (None, 'scalar'))
        meaning, _raw, unit = ('', '', '')
        if sym is not None:
            meaning, _raw, unit = _defined(defs, sym)
        variable = dict(key=key, label=meaning, unit=unit)
        if kind == 'series':
            variable.update(kind='series', min_items=parser.series_n.get(key, 1), max_items=100)
        result['variables'].append(variable)
    # Cộng trừ / trung bình: biến và kết quả cùng một đơn vị, bên này biết thì suy ra bên kia.
    linear = 'sqrt' not in expression and re.fullmatch(
        r'[a-z0-9_+\-().]*|mean\([a-z0-9_]+\)', expression
    )
    if (
        linear
        and result['unit']
        and {v['unit'] for v in result['variables']} <= {'', result['unit']}
    ):
        for v in result['variables']:
            v['unit'] = result['unit']
    units = {v['unit'] for v in result['variables']}
    if not result['unit'] and len(units) == 1 and '' not in units and linear:
        result['unit'] = units.pop()
        result['notes'].append('Đơn vị kết quả lấy theo đơn vị chung của các biến.')
    if not result['unit']:
        result['missing'].append('Đơn vị kết quả')
    for v in result['variables']:
        if not v['label']:
            result['missing'].append(f'Ý nghĩa của {v["key"]}')
        if not v['unit']:
            result['missing'].append(f'Đơn vị của {v["key"]}')
    return result
