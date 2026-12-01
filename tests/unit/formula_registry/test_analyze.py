"""Nhận diện biểu thức, biến, ý nghĩa, đơn vị từ công thức + phần "trong đó" (formula_registry.analyze)."""

from formula_registry.analyze import analyze, definitions, unit_key

# Trích từ QTKĐ 1.005:2013 (mục 5.3): công thức OLE là chỗ giữ ⟦Fxxx⟧, ký hiệu viết thường "ti", "tref".
CONTEXT = """- Xác định giá trị trung bình số đọc nhiệt độ trên nhiệt ẩm kế cần kiểm định:

⟦F001⟧ (1)

trong đó:

⟦F003⟧ - giá trị trung bình số đọc nhiệt độ trên nhiệt ẩm kế cần kiểm, °C

ti - số đọc của lần đo thứ i (i = 1 ÷ 5), °C

- Sai số nhiệt độ tại mỗi điểm kiểm tra sẽ được xác định như sau:

Δt = ⟦F004⟧ (2)

trong đó:

Δt - sai số nhiệt độ tại mỗi điểm kiểm tra, °C

tref – giá trị nhiệt độ thiết lập trên chuẩn nhiệt độ - độ ẩm, °C
"""
SIBLINGS = {'F003': r'\overline{t_{k}}'}


def test_mean_of_readings_with_meaning_and_units():
    a = analyze(r'\overline{t}_{k} = \frac{\sum_{i = 1}^{5}t_{i}}{5}', CONTEXT, SIBLINGS)
    assert a['expression'] == 'mean(t)'
    assert a['unit'] == '°C'
    assert a['title'] == 'Giá trị trung bình số đọc nhiệt độ trên nhiệt ẩm kế cần kiểm'
    assert a['variables'] == [
        dict(
            key='t',
            label='Số đọc của lần đo thứ i (i = 1 ÷ 5)',
            unit='°C',
            kind='series',
            min_items=5,
            max_items=100,
        )
    ]
    assert a['missing'] == []


def test_difference_with_overline_and_text_subscript():
    a = analyze(r'\Delta t = \overline{t_{k}} - t_{ref}', CONTEXT, SIBLINGS)
    assert a['expression'] == 't_k_tb-t_ref'
    assert a['title'] == 'Sai số nhiệt độ tại mỗi điểm kiểm tra'
    assert [(v['key'], v['unit']) for v in a['variables']] == [('t_k_tb', '°C'), ('t_ref', '°C')]
    assert a['variables'][1]['label'] == 'Giá trị nhiệt độ thiết lập trên chuẩn nhiệt độ - độ ẩm'


def test_missing_definitions_are_listed_for_the_user():
    a = analyze(r'p = \rho \cdot g \cdot h', '', {})
    assert a['expression'] == 'rho*g*h'
    assert [v['key'] for v in a['variables']] == ['g', 'h', 'rho']
    assert 'Đơn vị kết quả' in a['missing'] and 'Ý nghĩa của rho' in a['missing']


def test_common_forms():
    cases = {
        r'u = \frac{a}{2\sqrt{3}}': '(a)/(2*sqrt(3))',
        r'E = \left| V_{FD} - V_{REF} \right|': 'abs(v_fd-v_ref)',
        r'R_{c} = R_{0}(1 + A t + B t^{2})': 'r_0*(1+a*t+b*t**(2))',
        r'u_{s} = \frac{driftvalue}{\sqrt{3}}': '(driftvalue)/(sqrt(3))',
        r'\Delta p = 0,5 \times p_{max}': '0.5*p_max',
    }
    for latex, expected in cases.items():
        assert analyze(latex)['expression'] == expected, latex


def test_unsupported_is_left_for_the_user():
    for latex in (
        r'x = \int_0^1 f',
        r'a + b',
        r'y = \sqrt[3]{x}',
        r'u_r = \frac{u(x)}{|x|}',
        r'y = f(t_{1})',
    ):
        assert analyze(latex)['expression'] == ''


def test_definition_parsing_and_units():
    defs = definitions(
        'trong đó:\n\n$\\rho$ - khối lượng riêng của chất lỏng (kg/m³);\n\nh: chiều cao cột chất lỏng, m\n'
    )
    assert defs['rho'] == ('Khối lượng riêng của chất lỏng', 'kg/m³', 'kg/m3')
    assert defs['h'][2] == 'm'
    assert unit_key('oC') == '°C' and unit_key('%RH') == '%RH' and unit_key('furlong') == ''


def test_product_with_parentheses_is_still_a_product():
    assert analyze(r'p = \rho g (h + 1)')['expression'] == 'rho*g*(h+1)'
    assert analyze(r'R = R_{0}(1 + \alpha t)')['expression'] == 'r_0*(1+alpha*t)'


# Dạng tài liệu mẫu T03/T09: định nghĩa trong mục "Tham số", nhiều ký hiệu một dòng, ngăn bằng ";".
THAM_SO = """2. Công thức

Áp suất thủy tĩnh:

$ p = ρ·g·h $

Phần trăm GRR:

$ \\%GRR = \\frac{GRR}{TV} × 100 \\% $

3. Tham số

ρ: khối lượng riêng chất lỏng (kg/m³); g: gia tốc trọng trường (m/s²); h: chiều cao cột chất lỏng (m)

GRR: độ lặp lại và tái lập; TV: tổng biến thiên
"""


def test_parameters_section_with_several_definitions_per_line():
    a = analyze('p = ρ·g·h', THAM_SO)
    assert a['title'] == 'Áp suất thủy tĩnh'
    assert [(v['key'], v['label'], v['unit']) for v in a['variables']] == [
        ('g', 'Gia tốc trọng trường', 'm/s2'),
        ('h', 'Chiều cao cột chất lỏng', 'm'),
        ('rho', 'Khối lượng riêng chất lỏng', 'kg/m3'),
    ]


def test_percent_and_uppercase_acronyms():
    a = analyze(r'\%GRR = \frac{GRR}{TV} × 100 \%', THAM_SO)
    assert a['expression'] == '(grr)/(tv)*100'
    assert a['unit'] == '%' and a['title'] == 'Phần trăm GRR'
    assert analyze(r'GRR = \sqrt{EV^{2} + AV^{2}}')['expression'] == 'sqrt(ev**(2)+av**(2))'
