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
from functools import lru_cache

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
_GREEK_EXACT = {
    'α': 'alpha',
    'β': 'beta',
    'γ': 'gamma',
    'δ': 'delta',
    'ε': 'epsilon',
    'ζ': 'zeta',
    'η': 'eta',
    'θ': 'theta',
    'κ': 'kappa',
    'λ': 'lambda',
    'μ': 'mu',
    'ν': 'nu',
    'ξ': 'xi',
    'ρ': 'rho',
    'σ': 'sigma',
    'τ': 'tau',
    'φ': 'phi',
    'χ': 'chi',
    'ψ': 'psi',
    'ω': 'omega',
    'Γ': 'Gamma',
    'Δ': 'Delta',
    'Θ': 'Theta',
    'Λ': 'Lambda',
    'Σ': 'Sigma',
    'Φ': 'Phi',
    'Ψ': 'Psi',
    'Ω': 'Omega',
    '∆': 'Delta',
    'µ': 'mu',
    '∂': 'partial',  # QTKĐ 1.141 ghi số hiệu chính
}
# Bảng công khai dùng chung với query/chat_calc: tên ký hiệu viết thường (Δ và δ đều "delta").
GREEK_NAME = {ch: name.lower() for ch, name in _GREEK_EXACT.items()}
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


def _canonical_name(name):
    """Tên ký hiệu trong văn xuôi -> dạng so khớp của ``_Symbol.match()``, giữ hoa/thường.

    Bỏ khoảng trắng, ``_{}``, dấu câu trong chỉ số; đổi chữ Hy Lạp sang tên ASCII cùng hoa/thường
    (Δ -> Delta, δ -> delta); đổi chữ Việt có dấu về chữ không dấu (CPTĐ -> CPTD).
    """
    out = []
    for ch in re.sub(r'[\s_{},./()]', '', name or ''):
        if ch in _GREEK_EXACT:
            out.append(_GREEK_EXACT[ch])
        else:
            out.append(_ascii(ch))
    return ''.join(out)


def _text(tokens):
    """Chữ thuần của một nhóm chỉ số: ``{ref}`` -> "ref", ``{ch1}`` -> "ch1", ``\\text{max}`` -> "max"."""
    out = []
    for t in tokens:
        if t in ('{', '}') or t in ('\\text', '\\mathrm', '\\rm', '\\mathit'):
            continue
        if t.startswith('\\') and t[1:] in _GREEK:
            out.append(_GREEK_EXACT[_GREEK[t[1:]]])
        elif t in _GREEK_EXACT:
            out.append(_GREEK_EXACT[t])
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
        """Dạng so khớp giữ hoa/thường trong "trong đó" ("tref", "ti", "Δt"): bỏ _ { } và gạch trên.

        Giữ hoa/thường để phân biệt Δ/δ, P/p, R/r; ``_lookup`` vẫn có phép lùi không phân biệt hoa/thường.
        """
        return (self.base + ''.join(self.subs)).replace('_', '')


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
            sym = _Symbol(_GREEK_EXACT[_GREEK[tok[1:]]])
        elif tok in _GREEK_EXACT:
            sym = _Symbol(_GREEK_EXACT[tok])
        elif re.fullmatch(r'[A-Za-z]+', tok):  # một chữ, hoặc một từ viết liền ("driftvalue")
            sym = _Symbol(tok)
        else:
            raise _Unsupported(tok)
        # Δ/δ đứng sát một ký hiệu (Δt, δt_1) là một đại lượng, không phải tích.
        if sym.base.lower() == 'delta' and not sym.bar and self.peek() and self.peek() != '_':
            nxt = self.peek()
            if re.fullmatch(r'[A-Za-z]+', nxt) or nxt in _BAR:
                inner = self.read_symbol()
                inner.base = f'{sym.base}_{inner.base}'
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


# ── phần "trong đó", văn xuôi và bảng ký hiệu ───────────────────────────────

_PLACEHOLDER = re.compile(r'⟦(F\d+)⟧(?:\s*\$[^$]*\$)?')
_UNIT_TAIL = re.compile(r'[,;]\s*(?:đơn vị(?: tính)?(?: là)?\s*)?\(?([^,;()]{1,16})\)?\s*[.;]?\s*$')
_UNIT_PAREN = re.compile(r'\(([^()]{1,16})\)\s*[.;]?\s*$')
_MATH_SPAN = re.compile(r'\$([^$\n]+)\$|\$\$([^$]+)\$\$', re.S)
_COUNT_MEANING = re.compile(
    r'^(?:số\s+(?:lần|điểm|phép|chu kỳ|mẫu)|số lượng(?: lần)?)\b', re.IGNORECASE
)


def unit_key(text):
    """Đơn vị trong tài liệu ("°C", "kg/m³", "(Pa)") -> khoá engine, hoặc '' nếu không hỗ trợ.

    Tài liệu ghi đơn vị theo lựa chọn cùng loại ("kPa/MPa", "kPa hoặc MPa", "kPa, MPa") thì chọn đơn vị
    đầu tiên để dùng làm đơn vị chuẩn của công thức; engine vẫn quy đổi số liệu nhập từ đơn vị kia.
    """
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
    custom = _CUSTOM_UNITS.get(raw.lower(), '')
    if custom:
        return custom
    for sep in ('/', ' hoặc ', ',', ' hay '):
        if sep in raw:
            parts = [part.strip() for part in raw.split(sep) if part.strip()]
            if len(parts) < 2:
                continue
            resolved = [unit_key(part) for part in parts]
            if all(resolved) and len({UNITS.get(key, (key,))[0] for key in resolved}) == 1:
                return resolved[0]
    return ''


# Từ chỉ đơn vị viết bằng tiếng Việt trong câu định nghĩa ("tính bằng lít (L)").
_PROSE_UNITS = {
    'lít': 'L',
    'lít trên phút': 'L/min',
    'lít trên giờ': 'L/h',
    'mét': 'm',
    'milimét': 'mm',
    'xentimét': 'cm',
    'giây': 's',
    'phút': 'min',
    'giờ': 'h',
    'kilôgam': 'kg',
    'gam': 'g',
    'phần trăm': '%',
    'vòng trên phút': 'r/min',
    'vòng/phút': 'r/min',
}


def _unit_from_prose(text):
    """Đơn vị trong câu "tính bằng lít (L)", "tính bằng lít trên phút (L/min)" -> (gốc, khoá)."""
    chunk = (text or '').strip().rstrip('.;').strip()
    if not chunk:
        return '', ''
    # Ưu tiên mã đơn vị trong ngoặc: "lít (L)", "lít trên phút (L/min)".
    for inner in re.findall(r'\(([^()]{1,16})\)', chunk):
        key = unit_key(inner)
        if key:
            return inner.strip(), key
    key = unit_key(chunk)
    if key:
        return chunk, key
    words = _PROSE_UNITS.get(chunk.lower().strip())
    if words and words in UNITS:
        return chunk, words
    # "lít trên phút" hoặc "một tỷ lệ phần trăm"
    for phrase, unit in sorted(_PROSE_UNITS.items(), key=lambda item: -len(item[0])):
        if phrase in chunk.lower() and unit in UNITS:
            return chunk, unit
    return '', ''


def _symbol_match(latex):
    """Dạng so khớp của một ký hiệu LaTeX trong dòng định nghĩa, hoặc None nếu không phải một ký hiệu."""
    try:
        p = _Parser(_tokens(latex))
        sym = p.read_symbol()
        return sym.match() if p.peek() is None else None
    except _Unsupported:
        return None


def _plain_match(name):
    """Tên ký hiệu trong văn xuôi -> dạng so khớp giữ hoa/thường, hoặc '' nếu không giống ký hiệu."""
    text = (name or '').strip()
    if not text or len(text) > 16:
        return ''
    if any(
        ch in text for ch in 'ạảãàáâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹ'
    ):
        return ''  # chữ Việt có dấu không phải ký hiệu toán
    first = text[0]
    if not (first.isalpha() or first in _GREEK_EXACT):
        return ''
    if any(not (ch.isalnum() or ch in _GREEK_EXACT or ch in '_./-') for ch in text):
        return ''
    value = _canonical_name(text)
    return value if re.fullmatch(r'[A-Za-z0-9]+', value) else ''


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


def _split_definition(segment):
    """Tách "ký hiệu - nghĩa" / "ký hiệu: nghĩa" / "ký hiệu là nghĩa" ở mức ngoài math và ngoặc."""
    math = depth = 0
    for i, ch in enumerate(segment):
        if ch == '$':
            math = not math
            continue
        if math:
            continue
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth = max(0, depth - 1)
        if depth:
            continue
        if ch == ':':
            return segment[:i], segment[i + 1 :]
        if ch in '–—' and 0 < i < len(segment) - 1:
            return segment[:i], segment[i + 1 :]
        if ch == '-' and (i + 1 == len(segment) or segment[i + 1].isspace()):
            return segment[:i], segment[i + 1 :]
        if segment[i : i + 4].lower() == ' là ':
            return segment[:i], segment[i + 4 :]
    return None, None


def _split_top_level_commas(latex):
    out, buf, depth = [], [], 0
    for ch in latex:
        if ch in '{([ ' and ch != ' ':
            depth += 1
        elif ch in '})]':
            depth = max(0, depth - 1)
        if ch == ',' and depth == 0:
            out.append(''.join(buf))
            buf = []
        else:
            buf.append(ch)
    out.append(''.join(buf))
    return [piece.strip() for piece in out if piece.strip()]


def _math_symbols(text):
    """Các ký hiệu trong phần ký hiệu của một dòng định nghĩa (math span hoặc chữ thường)."""
    matches = []
    spans = list(_MATH_SPAN.finditer(text))
    if spans:
        for index, span in enumerate(spans):
            latex = (span[1] or span[2] or '').strip()
            # Dấu hiệu thừa khi trích .docx ("$\Delta$ $ Δ_i $ - ..."): hai math span cách nhau chỉ
            # bằng khoảng trắng, cái sau thường là ký hiệu rời của cùng đối tượng; chỉ lấy cái đầu.
            if index > 0:
                gap = text[spans[index - 1].end() : span.start()]
                if not re.search(r'[,;]|\bvà\b', gap):
                    continue
            whole = _symbol_match(latex)
            pieces = [latex] if whole else _split_top_level_commas(latex)
            for piece in pieces:
                match = _symbol_match(piece.strip())
                if match and re.fullmatch(r'[A-Za-z0-9]+', match) and match not in matches:
                    matches.append(match)
        plain = _MATH_SPAN.sub(' ', text)
    else:
        plain = text
    plain = plain.strip(' ,;')
    if not plain:
        return matches
    names = [name.strip() for name in re.split(r'\s*,\s*|\s+và\s+|\s+', plain) if name.strip()]
    for name in names:
        match = _plain_match(name)
        if match and match not in matches:
            matches.append(match)
    # "tk, tg/g - ..." là một ký hiệu có chỉ số chứa dấu phẩy ("t_{k,tg/g}").
    joined = _plain_match(re.sub(r'[\s,]+', '', plain))
    if joined and joined not in matches:
        matches.append(joined)
    return matches


def _put_definition(found, match, value):
    found.setdefault(match, value)


def _lower_view(found):
    """Bản xem theo chữ thường cho API công khai ``definitions`` (giữ khoá gốc, thêm bí danh chữ thường)."""
    out = dict(found)
    for key, value in found.items():
        out.setdefault(key.lower(), value)
    return out


def _entry(meaning, unit_raw='', unit=''):
    meaning = meaning.strip().rstrip('.;,')
    if meaning:
        meaning = meaning[0].upper() + meaning[1:]
    return meaning, unit_raw, unit


def _structured_definitions(context, siblings=None):
    """Dòng định nghĩa ký hiệu trong ngữ cảnh ("trong đó: ...", "x - ...", "x: ...") -> khoá giữ hoa/thường."""
    found = {}
    siblings = siblings or {}
    for line in (context or '').splitlines():
        text = re.sub(r'^(trong đó|ở đây|với)\s*[:,]?\s*', '', line.strip(), flags=re.IGNORECASE)
        for segment in _segments(text):
            segment = _PLACEHOLDER.sub(
                lambda m: f'${siblings[m[1]]}$' if siblings.get(m[1]) else m[0], segment
            )
            sym_text, rest = _split_definition(segment)
            if sym_text is None:
                continue
            matches = _math_symbols(sym_text.strip())
            if not matches:
                continue
            rest = rest.strip()
            unit_raw = ''
            um = _UNIT_TAIL.search(rest) or _UNIT_PAREN.search(rest)
            if um and unit_key(um[1]):
                unit_raw = um[1].strip()
                rest = rest[: um.start()].rstrip(' ,;')
            meaning = rest.strip().rstrip('.;,')
            if not meaning:
                continue
            unit = unit_key(unit_raw)
            if not unit and _COUNT_MEANING.match(meaning):
                unit = '1'  # số lần đọc / số điểm: đại lượng đếm, không thứ nguyên
            value = _entry(meaning, unit_raw, unit)
            for match in matches:
                _put_definition(found, match, value)
    return found


def definitions(context, siblings=None):
    """Dòng định nghĩa ký hiệu -> {dạng so khớp chữ thường: (ý nghĩa, đơn vị gốc, khoá đơn vị)}."""
    return _lower_view(_structured_definitions(context, siblings))


def _prose_definitions(text, siblings=None):
    """Định nghĩa trong văn xuôi: "Lượng cấp phát tối thiểu: Là ..., ký hiệu Vmin tính bằng lít (L)."."""
    found = {}
    text = _PLACEHOLDER.sub(
        lambda m: f'${siblings[m[1]]}$' if siblings and siblings.get(m[1]) else m[0], text or ''
    )
    symbol_re = re.compile(
        r'(?:ký hiệu(?: là)?|gọi là|được ký hiệu(?: là)?)\s*'
        r'(?P<sym>\$[^$\n]+\$|[A-Za-zĐđΔδΩω][A-Za-z0-9ĐđΔδΩω_]{0,12})'
    )
    for raw_line in text.splitlines():
        line = re.sub(r'^\s*[-–•+]\s*', '', raw_line.strip())
        if not line or line.startswith('|'):
            continue
        # (1) Thuật ngữ: "Thuật ngữ: Là ... ký hiệu X tính bằng đơn vị (MÃ)."
        m = re.match(r'^(?P<term>[^:.;\n]{2,120}):\s*(?P<rest>.+)$', line)
        if m:
            term = m['term'].strip().strip('*_ ')
            rest = m['rest'].strip()
            symbols = []
            for sm in symbol_re.finditer(rest):
                sym = sm['sym'].strip('$ ')
                if sym.startswith('$') or len(sym) <= 16:
                    match = _symbol_match(sym) if '$' in sm['sym'] else _plain_match(sym)
                    if match and re.fullmatch(r'[A-Za-z0-9]+', match):
                        symbols.append(match)
            if not symbols:
                # "Lượng cấp phát tối thiểu Vmin: Là ..."
                tail = re.search(r'(?P<label>.+?)\s+(?P<sym>[A-Za-z][A-Za-z0-9_]{1,12})$', term)
                if tail and rest.lower().startswith('là '):
                    match = _plain_match(tail['sym'])
                    if match:
                        term = tail['label'].strip()
                        symbols.append(match)
            if symbols:
                unit_raw = ''
                um = re.search(r'tính bằng\s+(?P<unit>[^.;]+)', rest, re.IGNORECASE)
                if um:
                    unit_raw, unit = _unit_from_prose(um['unit'])
                else:
                    unit_raw = ''
                    unit = ''
                if not unit:
                    um = _UNIT_TAIL.search(rest) or _UNIT_PAREN.search(rest)
                    if um and unit_key(um[1]):
                        unit_raw = um[1].strip()
                        unit = unit_key(unit_raw)
                if unit not in UNITS:
                    unit = ''
                value = _entry(term, unit_raw, unit)
                for match in symbols:
                    _put_definition(found, match, value)
                continue
        # (2) Nhãn đứng trước ký hiệu trong câu: "Sai số tương đối $\delta$ được tính theo công thức sau:".
        for sm in re.finditer(
            r'(?P<label>[^.;:\n]{2,100}?)\s+(?P<sym>\$[^$\n]+\$)\s+'
            r'(?:được\s+)?(?:tính|xác định|gọi|ký hiệu)',
            line,
            re.IGNORECASE,
        ):
            label = sm['label'].strip().strip('*-–— ')
            match = _symbol_match(sm['sym'].strip('$ '))
            if match and re.fullmatch(r'[A-Za-z0-9]+', match):
                _put_definition(found, match, _entry(label))
    return found


def _table_definitions(text, siblings=None):
    """Bảng ký hiệu Markdown có cột "Ký hiệu" và cột "Ý nghĩa"/"Đơn vị"."""
    found = {}
    lines = (text or '').splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line.startswith('|'):
            i += 1
            continue
        block = []
        while i < len(lines) and lines[i].strip().startswith('|'):
            block.append(lines[i].strip())
            i += 1
        if len(block) < 3:
            continue
        header = [c.strip().lower() for c in block[0].strip('|').split('|')]
        sym_col = next((j for j, h in enumerate(header) if 'ký hiệu' in h), None)
        if sym_col is None:
            continue
        unit_col = next((j for j, h in enumerate(header) if 'đơn vị' in h), None)
        meaning_col = next(
            (
                j
                for j, h in enumerate(header)
                if j != sym_col
                and any(w in h for w in ('ý nghĩa', 'diễn giải', 'nội dung', 'mô tả'))
            ),
            None,
        )
        if unit_col is None and meaning_col is None:
            continue
        for row in block[2:]:
            cells = [c.strip() for c in row.strip('|').split('|')]
            if sym_col >= len(cells) or set(cells[0]) <= {'-', ':', ' '}:
                continue
            sym_cell = cells[sym_col]
            spans = re.findall(r'\$([^$]+)\$', sym_cell)
            matches = []
            for piece in spans or [sym_cell]:
                match = _symbol_match(piece) if spans else _plain_match(piece)
                if match and re.fullmatch(r'[A-Za-z0-9]+', match):
                    matches.append(match)
            if not matches:
                continue
            meaning = (
                cells[meaning_col] if meaning_col is not None and meaning_col < len(cells) else ''
            )
            unit_raw = cells[unit_col] if unit_col is not None and unit_col < len(cells) else ''
            unit = unit_key(unit_raw)
            if not meaning and not unit:
                continue
            for match in matches:
                _put_definition(found, match, _entry(meaning or unit_raw, unit_raw, unit))
    return found


def _lead_in_text(before):
    """Dòng dẫn ngay trước một công thức trong văn bản ("Tốc độ quay trung bình ... :")."""
    text = before or ''
    tail = text.rsplit('\n', 1)[-1]
    if not tail.strip() or re.fullmatch(r'[\s|:-]*', tail):
        text = text[: len(text) - len(tail)]
    elif re.search(r'\$|⟦|\|', tail):
        text = text[: len(text) - len(tail)]
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    while lines and (lines[-1].startswith('|') or re.fullmatch(r'[\s|=:-]*', lines[-1])):
        lines.pop()
    if not lines:
        return ''
    last = re.sub(r'^[-–•+]\s*', '', lines[-1]).strip().strip('*_ ')
    if '$' in last or '⟦' in last or len(last) > 180:
        return ''
    if not last.endswith(':') and not re.search(r'(?:sau|biểu thức|công thức)\s*$', last, re.I):
        return ''
    last = re.sub(
        r'\s+(?:được\s+)?(?:xác định|tính(?: toán)?)\s+(?:theo\s+)?'
        r'(?:biểu thức|công thức)\s*(?:sau)?\s*:?\s*$',
        '',
        last,
        flags=re.I,
    )
    last = re.sub(
        r'\s+(?:theo\s+)?(?:biểu thức|công thức)\s*(?:sau)?\s*:?\s*$', '', last, flags=re.I
    )
    last = re.sub(r'\s*:\s*$', '', last).strip()
    last = re.sub(r'^(?:Xác định|Tính|Xác định lại)\s+', '', last, flags=re.I)
    return last if 3 <= len(last) <= 160 else ''


def _trailing_unit_after(text):
    m = re.match(r'\s*\$?\s*,\s*([^\s,;()$]{1,16})(?=\s*(?:[$(,;.]|hoặc|$))', text or '')
    return unit_key(m[1]) if m else ''


def _formula_definitions(text, siblings=None):
    """Định nghĩa ký hiệu từ chính công thức + dòng dẫn/đơn vị sau công thức trong tài liệu."""
    found = {}
    text = text or ''
    spans = [(m.start(), m.end(), (m[1] or m[2] or '').strip()) for m in _MATH_SPAN.finditer(text)]
    if siblings:
        for m in re.finditer(r'⟦(F\d+)⟧', text):
            latex = siblings.get(m[1], '')
            if latex:
                spans.append((m.start(), m.end(), latex))
    for start, end, latex in sorted(spans):
        lhs, _rhs = _split_equation(_EQUATION_NUMBER.sub('', latex))
        if not lhs:
            continue
        match = _symbol_match(lhs.strip())
        if not match or not re.fullmatch(r'[A-Za-z0-9]+', match):
            continue
        label = _lead_in_text(text[:start])
        unit = _trailing_unit_after(text[end:])
        if not label and not unit:
            continue
        _put_definition(found, match, _entry(label, unit, unit))
    return found


# ── lan truyền đơn vị qua các công thức trong tài liệu ──────────────────────


def _document_formulas(text, siblings=None):
    """Các công thức có "=" trong tài liệu -> (ký hiệu vế trái, biểu thức, biến [(khoá, ký hiệu)])."""
    text = text or ''
    spans = [(m.start(), m.end(), (m[1] or m[2] or '').strip()) for m in _MATH_SPAN.finditer(text)]
    if siblings:
        for m in re.finditer(r'⟦(F\d+)⟧', text):
            latex = siblings.get(m[1], '')
            if latex:
                spans.append((m.start(), m.end(), latex))
    out = []
    for _start, _end, latex in sorted(spans):
        if len(latex) > 2000 or '=' not in latex:
            continue
        lhs, rhs = _split_equation(_EQUATION_NUMBER.sub('', latex))
        if not lhs:
            continue
        match = _symbol_match(lhs.strip())
        if not match or not re.fullmatch(r'[A-Za-z0-9]+', match):
            continue
        rhs = _join_digit_groups(rhs)
        try:
            parser = _Parser(_tokens(rhs))
            if _ADJACENT_NUMBERS.search(rhs):
                raise _Unsupported('hai số đứng cạnh nhau')
            expr = parser.full()
        except (_Unsupported, SyntaxError, RecursionError):
            continue
        variables = []
        for key in _variables_from_expression(expr):
            sym, kind = parser.symbols.get(key, (None, 'scalar'))
            if sym is not None:
                variables.append((key, sym.match()))
        out.append((match, expr, variables))
    return out


def _same_unit_linear(expr):
    """Biểu thức chỉ cộng/trừ/nhân chia với hằng số: mọi biến và kết quả cùng một đơn vị."""
    try:
        tree = ast.parse(expr, mode='eval')
    except SyntaxError:
        return False

    def kind(node):
        if isinstance(node, ast.Expression):
            return kind(node.body)
        if isinstance(node, ast.Name):
            return 'var'
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return 'const'
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            return kind(node.operand)
        if isinstance(node, ast.BinOp):
            left, right = kind(node.left), kind(node.right)
            if left is None or right is None:
                return None
            if isinstance(node.op, (ast.Add, ast.Sub)):
                return 'const' if left == right == 'const' else 'var'
            if isinstance(node.op, ast.Mult):
                if left == right == 'const':
                    return 'const'
                return 'var' if {left, right} == {'var', 'const'} else None
            if isinstance(node.op, ast.Div):
                if right != 'const':
                    return None
                return left
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in ('abs', 'mean', 'rss') and len(node.args) == 1:
                return kind(node.args[0])
        return None

    return kind(tree) == 'var'


def _match_unit(match, defs):
    return _lookup(defs, match)[2]


def _get_def(defs, key):
    if key in defs:
        return defs[key]
    lowered = key.lower()
    for name, value in defs.items():
        if name.lower() == lowered:
            return value
    return None


def _enrich_units(defs, text, siblings=None):
    """Điền đơn vị còn thiếu từ các công thức khác của tài liệu (cùng phép phân tích thứ nguyên)."""
    formulas = _document_formulas(text, siblings) if (text or siblings) else []
    if not formulas:
        return defs

    def set_unit(match, unit):
        if not unit or unit not in UNITS or not match:
            return False
        value = _get_def(defs, match)
        meaning, raw, old = value if value else ('', '', '')
        if old == unit or old in UNITS:
            return False
        new_value = (meaning, raw or unit, unit)
        defs[match] = new_value
        return True

    for _ in range(4):
        changed = False
        # 1) Đơn vị số hạng chạy: "Δ_{name} - ..." dùng lại đơn vị của ký hiệu gốc "Δ".
        for match, value in list(defs.items()):
            if value[2] or len(match) < 2 or match[-1] not in 'ij':
                continue
            base = _get_def(defs, match[:-1])
            if base and base[2]:
                if set_unit(match, base[2]):
                    changed = True
        for lhs_match, expr, variables in formulas:
            lhs_unit = _match_unit(lhs_match, defs)
            units = {key: _match_unit(sym, defs) for key, sym in variables}
            # 2) Công thức tuyến tính cùng đơn vị: biến/biến kết quả dùng chung một đơn vị.
            if _same_unit_linear(expr):
                known_units = [u for u in [lhs_unit] + list(units.values()) if u in UNITS]
                if known_units and len(set(known_units)) == 1:
                    shared = known_units[0]
                    if not lhs_unit:
                        if set_unit(lhs_match, shared):
                            changed = True
                    for key, sym in variables:
                        if not units.get(key):
                            if set_unit(sym, shared):
                                changed = True
            # 3) Kết quả chưa có đơn vị nhưng mọi biến đã có: suy ra bằng thứ nguyên.
            if not lhs_unit and units and all(u in UNITS for u in units.values()):
                try:
                    from .dimension import Mismatch, quantity_of, unit_quantity

                    dim, factor = quantity_of(expr, units)
                    candidates = []
                    seen = set()
                    for unit in list(units.values()) + list(UNITS):
                        if unit in seen or unit not in UNITS:
                            continue
                        seen.add(unit)
                        u_dim, u_factor = unit_quantity(unit)
                        if u_dim == dim and abs(float(u_factor - factor)) <= 1e-9 * max(
                            abs(float(factor)), 1e-300
                        ):
                            candidates.append(unit)
                    label = (_get_def(defs, lhs_match) or ('',))[0]
                    if len(candidates) == 1:
                        chosen = candidates[0]
                    elif '%' in candidates and re.search(
                        r'tương đối|phần trăm|tỷ lệ|tỷ số|%', label, re.I
                    ):
                        chosen = '%'
                    else:
                        chosen = ''
                    if chosen and set_unit(lhs_match, chosen):
                        changed = True
                except (Mismatch, ValueError, KeyError):
                    pass
        if not changed:
            break
    return defs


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

    def exact_or_ci(key):
        if key in defs:
            return defs[key]
        lowered = key.lower()
        found = [value for name, value in defs.items() if name.lower() == lowered]
        return found[0] if len(found) == 1 else (found[0] if found else None)

    value = exact_or_ci(match)
    if value is not None:
        if not value[2] and len(match) > 1 and match[-1] in 'ij':
            base = exact_or_ci(match[:-1])
            if base and base[2]:
                return (value[0], base[1], base[2])
        return value
    tail = re.fullmatch(r'(.*?)(\d+)', match)
    if tail:
        base = tail[1]
        for index in ('i', 'j'):
            candidate = exact_or_ci(base + index)
            if candidate is not None:
                return candidate
        if base:
            candidate = exact_or_ci(base)
            if candidate is not None:  # "Δ₁" dùng định nghĩa của "Δ"
                return candidate
    if allow_index:
        for index in ('i', 'j'):
            candidate = exact_or_ci(match + index)
            if candidate is not None:  # t̄ch dùng định nghĩa của tch,i
                return candidate
    lower = match.lower()
    if lower.startswith('delta') and len(lower) > 5:
        candidate = exact_or_ci(match[5:]) if len(match) > 5 else None
        if candidate is not None and any(
            k in candidate[0].lower() for k in ('hiệu chính', 'sai số', 'sai lệch', 'chênh lệch')
        ):
            return candidate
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


@lru_cache(maxsize=32)
def _document_defs(document):
    """Định nghĩa ký hiệu thu thập từ toàn văn tài liệu (dòng "trong đó", văn xuôi, bảng, công thức)."""
    merged = {}
    sources = (
        _structured_definitions(document),
        _prose_definitions(document),
        _table_definitions(document),
        _formula_definitions(document),
    )
    for found in sources:
        for key, value in found.items():
            old = merged.get(key)
            if old is None:
                merged[key] = value
            elif not old[2] and value[2]:
                merged[key] = (old[0] or value[0], value[1], value[2])
    return _enrich_units(merged, document)


def _merge_defs(base, extra):
    for key, value in extra.items():
        old = base.get(key)
        if old is None:
            base[key] = value
        elif not old[2] and value[2]:
            base[key] = (old[0] or value[0], value[1], value[2])


def _infer_result_unit(expression, variables, label):
    """Suy ra đơn vị kết quả từ thứ nguyên biểu thức khi mọi biến đã có đơn vị trong bảng."""
    units = {v['key']: v['unit'] for v in variables if v.get('unit') in UNITS}
    if len(units) != len(variables) or not units:
        return ''
    try:
        from .dimension import Mismatch, quantity_of, unit_quantity

        dim, factor = quantity_of(expression, units)
    except (Mismatch, ValueError, KeyError):
        return ''
    matches = []
    for unit in list(units.values()) + list(UNITS):
        if unit in matches or unit not in UNITS:
            continue
        u_dim, u_factor = unit_quantity(unit)
        if u_dim == dim and abs(float(u_factor - factor)) <= 1e-9 * max(abs(float(factor)), 1e-300):
            matches.append(unit)
    preferred = [u for u in units.values() if u in matches]
    if preferred:
        return preferred[0]
    if len(matches) == 1:
        return matches[0]
    if '%' in matches and re.search(r'tương đối|phần trăm|tỷ lệ|tỷ số|%', label or '', re.I):
        return '%'
    return ''


def analyze(latex, context='', siblings=None, document=None):
    """LaTeX + đoạn ngữ cảnh (+ toàn văn tài liệu) -> gợi ý {title, expression, unit, variables, missing, notes}.

    Định nghĩa ký hiệu ưu tiên đoạn ngay quanh công thức, rồi mới lùi về định nghĩa thu thập từ văn xuôi,
    bảng ký hiệu và các công thức khác trong ``document``. Chỉ gợi ý, không tự duyệt.
    """
    result = dict(title='', expression='', unit='', variables=[], missing=[], notes=[])
    latex = (latex or '').strip()
    if not latex or len(latex) > 2000:
        result['missing'].append('Chưa có công thức.')
        return result
    lhs, rhs = _split_equation(_EQUATION_NUMBER.sub('', latex))
    trailing = ''
    if lhs is not None:
        written = re.search(r'\s*,\s*([^\s,;()$]{1,16})\s*$', rhs)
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
    defs = _structured_definitions(after, siblings)
    _merge_defs(defs, _structured_definitions(before, siblings))
    document = document or ''
    if document:
        _merge_defs(defs, _document_defs(document))
    # Lan truyền đơn vị từ các công thức cùng tài liệu/ngữ cảnh (nếu có).
    _enrich_units(defs, document or context, siblings)

    lhs_match = _symbol_match(lhs) if lhs else None
    if lhs_match:
        barred = bool(re.search(r'\\(?:overline|bar)\\b', lhs))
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
        else:
            meaning, _raw, unit = _lookup(defs, key)
        variable = dict(key=key, label=meaning, unit=unit)
        if kind == 'series':
            variable.update(kind='series', min_items=parser.series_n.get(key, 1), max_items=100)
        result['variables'].append(variable)
    # Cộng trừ / nhân chia hằng số / trung bình: biến và kết quả cùng một đơn vị, bên này biết thì suy ra bên kia.
    linear = _same_unit_linear(expression)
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
        inferred = _infer_result_unit(expression, result['variables'], result['title'])
        if inferred:
            result['unit'] = inferred
            result['notes'].append(f'Đơn vị kết quả suy ra từ thứ nguyên biểu thức: {inferred}.')
    if linear and result['unit']:
        for v in result['variables']:
            if not v['unit'] and result['unit'] in UNITS:
                v['unit'] = result['unit']
    if not result['unit']:
        result['missing'].append('Đơn vị kết quả')
    for v in result['variables']:
        if not v['label']:
            result['missing'].append(f'Ý nghĩa của {v["key"]}')
        if not v['unit']:
            result['missing'].append(f'Đơn vị của {v["key"]}')
    return result
