"""Nhận diện biểu thức, biến, ý nghĩa, đơn vị từ công thức + phần "trong đó" (formula_registry.analyze)."""

import pytest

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


def test_equation_number_and_trailing_unit_are_not_part_of_the_formula():
    # QTKĐ 1.190: "(5)" đọc thành thừa số -> U × 5, sai gấp 5 lần.
    found = analyze(r'\Delta P=\left| ρ \right|+U (5)', '')
    assert found['expression'] == 'abs(rho)+u'
    # QTKĐ 1.044: đơn vị viết sau công thức là đơn vị kết quả, không phải một phần biểu thức.
    found = analyze(r'f=\frac{v_{c}}{60} , Hz', '')
    assert (found['expression'], found['unit']) == ('(v_c)/(60)', 'Hz')


def test_vietnamese_subscript_is_converted():
    # QTKĐ 1.063 / 1.107: chỉ số "đ", "PTĐ".
    assert analyze(r'V_{pl}=500- V_{\text{đ}}', '')['expression'] == '500-v_d'
    assert analyze(r'\Delta=C_{PT\text{Đ}}-C_{ch}', '')['expression'] == 'c_ptd-c_ch'


def test_one_over_n_sum_is_a_mean():
    # QTKĐ 1.197: T̄c = (1/n) Σ Tci.
    found = analyze(r'\overline{T}_{c}=\frac{1}{n}\sum_{i=1}^{n}{T_{ci}}', '')
    assert found['expression'] == 'mean(t_c)'
    assert found['variables'][0]['kind'] == 'series'


def test_trailing_unit_fills_units_of_a_sum_or_difference():
    # QTKĐ 1.017: công thức cộng trừ thì mọi biến cùng đơn vị với kết quả.
    found = analyze(r'\Delta t_{tg}=t_{ktg}-t_{c}', '$ \\Delta t_{tg}=t_{ktg}-t_{c} $ , °C\n')
    assert found['unit'] == '°C'
    assert [v['unit'] for v in found['variables']] == ['°C', '°C']


def test_one_definition_line_names_several_symbols():
    context = 'trong đó:\ntktg, tkg - giá trị số đọc trên thiết bị cần kiểm theo chiều tăng và giảm, °C;\n'
    found = analyze(r'\Delta t_{hs}=t_{kg}-t_{ktg}', context)
    assert all(v['unit'] == '°C' and v['label'] for v in found['variables'])


def test_document_custom_units_are_suggested():
    context = 'trong đó:\n$ v_{c} $ - giá trị tốc độ chuẩn, r/min.\n'
    found = analyze(r'f=\frac{v_{c}}{60}', context)
    assert found['variables'][0]['unit'] == 'r/min'


@pytest.mark.parametrize(
    "latex, expression",
    [
        # Chữ số tài liệu viết theo nhóm: "3,484 4" là 3,4844, "1 000" là 1000.
        (r"y=\frac{3,484 4×P}{1 000×\left( t+273,15 \right)}", "(3.4844*p)/(1000*(t+273.15))"),
        (r"y=x×\left( 0,002 52×t-0,020 582 \right)", "x*(0.00252*t-0.020582)"),
        (r"y=12\ 500,5×x", "12500.5*x"),
        (r"y=1\,000\,000×x", "1000000*x"),
        (r"y=12~500×x", "12500*x"),
    ],
)
def test_digit_groups_are_one_number(latex, expression):
    assert analyze(latex)["expression"] == expression


@pytest.mark.parametrize("latex", [r"y=10 20", r"y=10\; 20×x", r"y=2,5 100×x", r"y=1000 500"])
def test_two_separate_numbers_are_never_joined_or_multiplied(latex):
    assert not analyze(latex)["expression"]


def test_definitions_keep_vietnamese_identifier_and_joined_subscripts():
    # "CPTĐ" phải về cùng khoá "cptd" mà _Parser sinh ra; "tk, tg/g" là một ký hiệu có chỉ số.
    defs = definitions(
        'trong đó:\nCPTĐ- Giá trị đọc của phương tiện đo, pH;\ntk, tg/g - giá trị đọc, °C\n'
    )
    assert defs['cptd'][:2] == ('Giá trị đọc của phương tiện đo', 'pH')
    assert defs['tktgg'][:2] == ('Giá trị đọc', '°C')


def test_subscript_punctuation_and_sample_standard_deviation():
    # QTKĐ 1.158: t_{ch(tg/g),i}; QTKĐ 1.092: S = sqrt(sum Δ_i² / (n-1)).
    context = (
        'trong đó:\n$t_{ch(tg/g),i}$ là giá trị nhiệt độ đọc trên chuẩn tại lần đo thứ i, °C;\n'
        'trong đó:\n$ \\Delta_{i} $ - sai lệch giữa giá trị đo lần thứ i và giá trị trung bình\n'
    )
    found = analyze(r'\overline{t_{ch(tg/g)}} = \frac{\sum_{i = 1}^{n}t_{ch(tg/g),i}}{n}', context)
    assert found['expression'] == 'mean(t_chtgg)'
    assert found['unit'] == '°C' and found['variables'][0]['unit'] == '°C'

    mean = analyze(r'\overline{t_{ch(tg/g)}}', '')
    assert mean['expression'] == ''
    rss = analyze(r'S(\Delta)= \sqrt{\frac{\sum_{i=1}^{n}{\Delta_{i}^{2}}}{n-1}}', context)
    assert rss['expression'] == 'rss(delta)/sqrt(n-1)'
    assert rss['variables'][0]['kind'] == 'series' and rss['variables'][0]['label']


def test_delta_symbol_uses_definition_written_without_greek_letter():
    # QTKĐ 1.133/1.158: văn xuôi ghi "ch - số hiệu chính ..." cho δch.
    context = (
        'trong đó:\nch - số hiệu chính của chuẩn nếu có, °C;\n'
        '$t_{ch}$ - giá trị nhiệt độ đọc trên chuẩn, °C\n'
    )
    found = analyze(r'\Delta = t_{ch} + \delta_{ch}', context)
    assert found['expression'] == 't_ch+delta_ch'
    assert [v['unit'] for v in found['variables']] == ['°C', '°C']


def test_symbol_after_formula_is_used_when_rhs_is_cut_at_an_operator():
    # QTKĐ 1.062: .docx tách mẫu số "t" ra ngoài đối tượng công thức ("... / $ t (1)").
    context = (
        '$ Q=(V_{FD}×60)/ $ t (1)\n\nTrong đó: Q - Lưu lượng chất lỏng, L/min\n\n'
        'VFD - Thể tích hiển thị, L\n\nt - Thời gian cấp phát, s\n'
    )
    found = analyze(r'Q=(V_{FD}×60)/', context)
    assert found['expression'] == '(v_fd*60)/t'
    assert found['unit'] == 'L/min'
    assert [(v['key'], v['unit']) for v in found['variables']] == [
        ('t', 's'),
        ('v_fd', 'L'),
    ]


def test_more_units_from_documents():
    assert analyze(r'\Delta P = p_1 - p_2 , mbar', '')['unit'] == 'mbar'
    assert analyze(r'\Delta t = t_1 - t_2 , 1/oC', '')['unit'] == '1/°C'
    found = analyze(r'V=V_{n}-V', 'trong đó:\nV - thể tích, cm3\n')
    assert found['unit'] == 'cm3'
