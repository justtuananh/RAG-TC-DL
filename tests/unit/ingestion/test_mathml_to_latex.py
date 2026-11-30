"""MathML → LaTeX (nửa thuần-Python của pipeline công thức — rủi ro #1).

ingestion.mtef_to_latex.mathml_to_latex KHÔNG cần Ruby/Docker. Đây là phần giá trị
cao nhất của ingestion: nếu nó sai, công thức indexed sẽ sai.
"""

from ingestion.mtef_to_latex import mathml_to_latex

_M = "http://www.w3.org/1998/Math/MathML"


def _w(inner: str) -> str:
    return f'<math xmlns="{_M}">{inner}</math>'


def test_fraction():
    assert mathml_to_latex(_w("<mfrac><mn>1</mn><mn>2</mn></mfrac>")) == r"\frac{1}{2}"


def test_superscript_subscript():
    assert mathml_to_latex(_w("<msup><mi>x</mi><mn>2</mn></msup>")) == "x^{2}"
    assert mathml_to_latex(_w("<msub><mi>P</mi><mn>1</mn></msub>")) == "P_{1}"
    assert mathml_to_latex(_w("<msubsup><mi>x</mi><mn>1</mn><mn>2</mn></msubsup>")) == "x_{1}^{2}"


def test_sqrt():
    assert mathml_to_latex(_w("<msqrt><mi>x</mi></msqrt>")) == r"\sqrt{x}"


def test_unicode_mapping():
    assert mathml_to_latex(_w("<mi>α</mi>")) == r"\alpha"
    assert mathml_to_latex(_w("<mo>×</mo>")) == r"\times"
    assert mathml_to_latex(_w("<mo>≤</mo>")) == r"\leq"
    assert mathml_to_latex(_w("<mi>°</mi>")) == r"^{\circ}"


def test_fenced():
    assert mathml_to_latex(_w("<mfenced><mi>a</mi></mfenced>")) == r"\left( a \right)"


def test_matrix_table():
    out = mathml_to_latex(
        _w("<mtable><mtr><mtd><mi>a</mi></mtd><mtd><mi>b</mi></mtd></mtr></mtable>")
    )
    assert out == r"\begin{matrix} a & b \end{matrix}"


def test_malformed_returns_none_without_raising():
    assert mathml_to_latex("<math><mfrac>") is None
    assert mathml_to_latex("") is None
    assert mathml_to_latex("không phải xml") is None


def test_greek_command_is_separated_from_a_following_letter():
    """ΔP (QTKĐ 1.061 mục sai số áp suất chỉnh đặt) từng ra `\\DeltaP`: KaTeX báo lệnh lạ."""
    assert mathml_to_latex(_w("<msub><mrow><mi>Δ</mi><mi>P</mi></mrow><mi>cd</mi></msub>")) == (
        r"\Delta P_{cd}"
    )
    assert mathml_to_latex(_w("<mi>Δh</mi>")) == r"\Delta h"
    assert mathml_to_latex(_w("<mo>+</mo><mi>γ</mi><msub><mi>C</mi><mi>s</mi></msub>")) == (
        r"+ \gamma C_{s}"
    )


def test_command_keeps_no_space_before_non_letters():
    assert mathml_to_latex(_w("<msub><mi>ρ</mi><mi>f</mi></msub>")) == r"\rho_{f}"
    assert mathml_to_latex(_w("<mi>α</mi><mn>2</mn>")) == r"\alpha2"


def test_bare_text_nodes_become_text_runs():
    """Gem xuất chữ kiểu Text (đơn vị, giá trị) thành nút văn bản trần, không có mtext."""
    mathml = _w(
        "<mrow><msub><mi>ρ</mi><mi>f</mi></msub><mo>,</mo>kg/<msup><mrow>m</mrow><mn>3</mn></msup></mrow>"
    )
    assert mathml_to_latex(mathml) == r"\rho_{f},\text{kg/}\text{m}^{3}"
    assert mathml_to_latex(_w("<mrow><mi>x</mi>50%_a</mrow>")) == r"x\text{50\%\_a}"


def test_empty_limits_and_scripts_are_dropped():
    sum_ = "<munderover><mo>∑</mo><mrow/><mrow/></munderover><msub><mi>X</mi><mi>i</mi></msub>"
    assert mathml_to_latex(_w(sum_)) == r"\sum X_{i}"
    assert mathml_to_latex(_w("<msup><mi>a</mi><mrow/></msup>")) == "a"


def test_libreoffice_semantics_keeps_expression_and_drops_starmath_annotation():
    """LibreOffice Math (MTEF v3) bọc biểu thức trong <semantics> kèm <annotation> StarMath."""
    mml = _w(
        '<semantics><mrow><msub><mi>t</mi><mi>k</mi></msub></mrow>'
        '<annotation encoding="StarMath 5.0">t rSub { k }</annotation></semantics>'
    )
    assert mathml_to_latex(mml) == "t_{k}"


def test_prescripts_are_kept():
    """Equation Editor 3.0: "t_k" dưới gạch trên = t + (gốc rỗng có chỉ số trước k); không được mất k."""
    mml = _w(
        '<mover accent="true"><mrow><mi>t</mi><mmultiscripts><mtext/><mprescripts/>'
        "<mi>k</mi><none/></mmultiscripts></mrow><mo>¯</mo></mover>"
    )
    assert mathml_to_latex(mml) == r"\overline{t_{k}}"
    pre_sup = _w("<mmultiscripts><mi>X</mi><mprescripts/><mn>1</mn><mn>2</mn></mmultiscripts>")
    assert mathml_to_latex(pre_sup) == "{}_{1}^{2}X"


def test_empty_equation_is_detected():
    from ingestion.mtef_to_latex import is_empty_mathml

    assert is_empty_mathml(
        _w('<semantics><mrow/><annotation encoding="StarMath 5.0">{}</annotation></semantics>')
    )
    assert not is_empty_mathml(_w("<mi>x</mi>"))
