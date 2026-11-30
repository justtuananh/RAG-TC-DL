"""Convert OOXML math (OMML, ``<m:oMath>``) to LaTeX.

OMML is native Word math stored as structured XML *text* — the easy, lossless
formula case (no OCR, no MTEF parsing). This is a compact recursive converter
covering the constructs that appear in the QTKĐ corpus: runs, fractions,
sub/superscripts, radicals, n-ary operators (∑ ∫ ∏), delimiters, functions,
accents, bars, and matrices. Anything unrecognised falls back to its text
content, so output degrades gracefully rather than dropping symbols.

For 100% construct coverage in production, pandoc or the Microsoft OMML2MML +
xsltml XSLT chain can be swapped in; this keeps the dependency footprint at zero
and proves the route works on the real documents.
"""
from __future__ import annotations

import unicodedata

from .mtef_to_latex import join_latex, uni_to_latex

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def _ln(el) -> str:
    return el.tag.rsplit("}", 1)[-1] if isinstance(el.tag, str) else ""


def _val(el, child) -> str | None:
    c = el.find(f"{{{M}}}{child}")
    return c.get(f"{{{M}}}val") if c is not None else None


def _child(el, name):
    return el.find(f"{{{M}}}{name}")

# Common n-ary / accent operator characters -> LaTeX command.
_NARY = {"∑": r"\sum", "∫": r"\int", "∏": r"\prod",
         "∬": r"\iint", "∭": r"\iiint", "∐": r"\coprod",
         "⋃": r"\bigcup", "⋂": r"\bigcap"}
_ACC = {"̂": r"\hat", "̃": r"\tilde", "̄": r"\bar", "̅": r"\overline",
        "̇": r"\dot", "⃗": r"\vec", "̆": r"\breve"}


# Tên hàm Word ghi bằng chữ thường trong m:fName -> lệnh LaTeX (chữ đứng, đúng khoảng cách).
_FUNC = {name: "\\" + name for name in (
    "max", "min", "sin", "cos", "tan", "cot", "log", "ln", "exp", "lim", "sup", "inf",
)}


# Ký tự run mà KaTeX không có glyph: ``∆`` (U+2206 INCREMENT, khác ``Δ`` U+0394) hiện
# sai font. Các ký hiệu khác (Greek, ×, ±...) KaTeX render được nên giữ NGUYÊN VĂN:
# đổi sang lệnh LaTeX làm nhiễu văn bản mà cross-encoder chấm (đo 2026-10-05).
_RUN_FIXES = {"∆": r"\Delta"}
# Ký tự đặc biệt của LaTeX gõ trong run phải escape: ``%`` mở chú thích làm KaTeX bỏ phần sau nó
# ("%GRR = GRR/TV × 100 %" hiển thị trống), ``$`` cắt khối ``$...$`` của Markdown.
_RUN_ESCAPES = {"%": r"\%", "#": r"\#", "&": r"\&", "$": r"\$"}


def _run_text(s: str) -> str:
    """Chữ của một run, nguyên văn trừ ký tự KaTeX không hiển thị được: ``∆`` ->
    ``\\Delta``; chữ cái ngoài ASCII không phải Hy Lạp (``đ``) -> ``\\text{...}`` vì
    KaTeX không có chữ đó ở chế độ toán."""
    out = []
    for ch in s:
        if ch in _RUN_FIXES:
            out.append(_RUN_FIXES[ch])
        elif ch in _RUN_ESCAPES:
            out.append(_RUN_ESCAPES[ch])
        elif ch.isalpha() and not ch.isascii() and not unicodedata.name(ch, "").startswith("GREEK"):
            out.append(r"\text{" + ch + "}")
        else:
            out.append(ch)
    return join_latex(out)


def _delim(ch: str | None, default: str) -> str:
    """Ký tự ngoặc của m:d cho \\left / \\right: ``{`` phải là ``\\{``, rỗng là ``.``."""
    if ch is None:
        return default
    return uni_to_latex(ch) if ch else "."


def _seq(el) -> str:
    """Convert the math children of an element in order."""
    return join_latex(_node(c) for c in el)


def _grp(el, name) -> str:
    c = _child(el, name)
    return _seq(c) if c is not None else ""


def _node(el) -> str:  # noqa: C901 - a flat dispatch is clearest here
    tag = _ln(el)
    if tag == "t":              # run text
        return _run_text(el.text or "")
    if tag in ("r", "e", "num", "den", "sup", "sub", "deg", "fName", "lim"):
        return _seq(el)
    if tag == "f":              # fraction
        return rf"\frac{{{_grp(el,'num')}}}{{{_grp(el,'den')}}}"
    if tag == "sSup":
        return f"{_grp(el,'e')}^{{{_grp(el,'sup')}}}"
    if tag == "sSub":
        return f"{_grp(el,'e')}_{{{_grp(el,'sub')}}}"
    if tag == "sSubSup":
        return f"{_grp(el,'e')}_{{{_grp(el,'sub')}}}^{{{_grp(el,'sup')}}}"
    if tag == "rad":
        deg = _grp(el, "deg")
        body = _grp(el, "e")
        return rf"\sqrt[{deg}]{{{body}}}" if deg else rf"\sqrt{{{body}}}"
    if tag == "d":              # delimiter ( ) [ ] etc.
        dpr = _child(el, "dPr")
        beg, end = "(", ")"
        if dpr is not None:
            beg = _delim(_val(dpr, "begChr"), "(")
            end = _delim(_val(dpr, "endChr"), ")")
        inner = "".join(_seq(c) for c in el if _ln(c) == "e")
        return rf"\left{beg} {inner} \right{end}"
    if tag == "nary":           # ∑ ∫ ∏ with limits
        npr = _child(el, "naryPr")
        chr_ = _val(npr, "chr") if npr is not None else None
        op = _NARY.get(chr_, _NARY["∫"] if chr_ is None else (chr_ or r"\int"))
        sub, sup = _grp(el, "sub"), _grp(el, "sup")
        body = _grp(el, "e")
        s = op
        if sub:
            s += f"_{{{sub}}}"
        if sup:
            s += f"^{{{sup}}}"
        return f"{s}{{{body}}}" if body else s
    if tag == "func":           # named function (sin, lim, ...)
        name = _grp(el, "fName")
        return join_latex([_FUNC.get(name.strip(), name), _grp(el, "e")])
    if tag == "acc":            # accent
        accpr = _child(el, "accPr")
        chr_ = _val(accpr, "chr") if accpr is not None else "̂"
        cmd = _ACC.get(chr_, r"\hat")
        return rf"{cmd}{{{_grp(el,'e')}}}"
    if tag == "bar":
        return rf"\overline{{{_grp(el,'e')}}}"
    if tag == "groupChr":
        return _grp(el, "e")
    if tag == "limLow":
        return f"{_grp(el,'e')}_{{{_grp(el,'lim')}}}"
    if tag == "limUpp":
        return f"{_grp(el,'e')}^{{{_grp(el,'lim')}}}"
    if tag == "m":              # matrix
        rows = []
        for mr in el:
            if _ln(mr) == "mr":
                rows.append(" & ".join(_grp(c, "e") for c in mr if _ln(c) == "e"))
        body = r" \\ ".join(rows)
        return rf"\begin{{matrix}} {body} \end{{matrix}}"
    if tag == "eqArr":          # hệ phương trình: mỗi m:e một dòng
        rows = [_seq(c) for c in el if _ln(c) == "e"]
        return r"\begin{matrix} " + r" \\ ".join(rows) + r" \end{matrix}"
    if tag in ("oMath", "oMathPara", "box", "borderBox"):
        return _seq(el)
    # Containers we descend through silently; leaf props we ignore.
    if tag.endswith("Pr") or tag in ("ctrlPr", "begChr", "endChr", "chr"):
        return ""
    return _seq(el)  # unknown: keep children's content


def omml_to_latex(omath_el) -> str:
    """Convert an <m:oMath> element to a LaTeX string."""
    latex = _seq(omath_el)
    # tidy whitespace
    return " ".join(latex.split())
