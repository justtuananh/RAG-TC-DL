import pytest

from query.basic_calc import try_basic_calc


def source(text):
    return [{"payload": {"text": text, "file_stem": "qtkd", "section_path": "6.3"}}]


def test_unit_conversion_never_calls_model():
    out = try_basic_calc('Quy đổi 700 bar sang MPa.', lambda q: [])
    assert '70 MPa' in out[0]


def test_thousands_separator_is_not_dropped():
    # Lỗi cũ: "1 400 bar" bị đọc thành "400 bar" nên ra 40 MPa.
    for q in ('Đổi 1 400 bar sang MPa.', 'Đổi 1.400 bar sang MPa.', 'Đổi 1400 bar sang MPa.'):
        answer = try_basic_calc(q, lambda q: [])[0]
        assert '1400 bar = **140 MPa**' in answer, q


def test_reading_error_without_units():
    # Câu #24 của bộ kiểm tra: không có đơn vị nên trước đây không nhận được.
    answer, refs = try_basic_calc(
        'Một thiết bị chỉ 100,5 trong khi giá trị chuẩn là 100,0. Tính sai số tuyệt đối và sai số tương đối.',
        lambda q: [],
    )
    assert 'Sai số tuyệt đối: **0,5**' in answer
    assert 'Sai số tương đối: **0,5 %**' in answer
    assert refs == []


def test_reading_error_with_units_and_either_order():
    answer, _ = try_basic_calc(
        'Giá trị chuẩn là 10,0 bar, áp kế chỉ 10,2 bar. Tính sai số tuyệt đối và sai số tương đối.',
        lambda q: [],
    )
    assert 'Sai số tuyệt đối: **0,2 bar**' in answer and 'Sai số tương đối: **2 %**' in answer


def test_reading_error_keeps_sign_and_thousands():
    answer, _ = try_basic_calc(
        'Thiết bị chỉ 1 399,5 và giá trị chuẩn là 1 400. Tính sai số tuyệt đối và tương đối.',
        lambda q: [],
    )
    assert '**-0,5**' in answer and '**-0,0357 %**' in answer


def test_reading_error_rounds_long_quotients():
    answer, _ = try_basic_calc(
        'Thiết bị chỉ 3,2 còn giá trị chuẩn là 3. Tính sai số tuyệt đối và sai số tương đối.',
        lambda q: [],
    )
    assert '**6,6667 %**' in answer


def test_reading_error_zero_reference_is_refused():
    answer, _ = try_basic_calc(
        'Thiết bị chỉ 0,5 và giá trị chuẩn là 0. Tính sai số tuyệt đối và sai số tương đối.',
        lambda q: [],
    )
    assert 'Không tính được' in answer


def test_reading_error_needs_error_request_and_both_numbers():
    assert try_basic_calc('Thiết bị chỉ 100,5, giá trị chuẩn là 100,0.', lambda q: []) is None
    assert try_basic_calc('Tính sai số tuyệt đối của thiết bị chỉ 100,5.', lambda q: []) is None


FC9531_LIMIT = (
    'Kết quả đo đạt yêu cầu nếu sai số đo được nằm trong giới hạn cho phép ± 1 % giá trị đọc.'
)


def test_reading_compliance_uses_limit_from_source():
    # Câu #28 của bộ kiểm tra: trước đây bị từ chối "không tìm thấy" dù nguồn có giới hạn.
    answer, refs = try_basic_calc(
        'Thiết bị FC9531 chỉ 200 L/h, hệ thống chuẩn chỉ 197 L/h. Có đạt yêu cầu sai số không?',
        lambda q: source(FC9531_LIMIT),
    )
    assert '**3**' in answer and '±1 % giá trị đọc' in answer and '±2' in answer
    assert '**Không đạt**' in answer and refs


def test_reading_compliance_within_limit_is_ok():
    answer, _ = try_basic_calc(
        'Thiết bị FC9531 chỉ 200 L/h, hệ thống chuẩn chỉ 199 L/h. Có đạt yêu cầu sai số không?',
        lambda q: source(FC9531_LIMIT),
    )
    assert '**Đạt**' in answer


def test_reading_compliance_percent_of_reference():
    answer, _ = try_basic_calc(
        'Giá trị chuẩn là 100 bar, áp kế chỉ 100,6 bar. Sai số có đạt không?',
        lambda q: source('Sai số cho phép ± 0,5 % giá trị chuẩn.'),
    )
    assert '±0,5 bar' in answer and '**Không đạt**' in answer


def test_reading_compliance_never_invents_a_limit():
    answer, refs = try_basic_calc(
        'Thiết bị FC9531 chỉ 200 L/h, hệ thống chuẩn chỉ 197 L/h. Có đạt yêu cầu sai số không?',
        lambda q: [],
    )
    assert 'Chưa đủ nguồn' in answer and '**3**' in answer and refs == []
    assert 'Đạt' not in answer.replace('đạt/không đạt', '')


def test_reading_compliance_ignores_unrelated_source_limit():
    answer, _ = try_basic_calc(
        'Thiết bị chỉ 200, chuẩn chỉ 197. Có đạt yêu cầu sai số không?',
        lambda q: source('Độ tụt áp không vượt quá 5 % giới hạn áp suất làm việc tối đa.'),
    )
    assert 'Chưa đủ nguồn' in answer


def test_incompatible_conversion():
    assert 'Không đổi được' in try_basic_calc('Quy đổi 700 bar sang L.', lambda q: [])[0]


def test_supplied_relative_tolerance():
    answer, _ = try_basic_calc(
        'Áp kế H3000 tại điểm 500 bar có sai số tương đối cho phép ± 0,1 %, vậy sai số tuyệt đối cho phép là bao nhiêu bar?',
        lambda q: [],
    )
    assert '± 0,5 bar' in answer


def test_van_difference_and_decision_from_source():
    answer, refs = try_basic_calc(
        'Tính sai số áp suất chỉnh đặt của van an toàn khi áp suất mở van Pm = 42 bar và áp suất chỉnh đặt Pcd = 40 bar.',
        lambda q: source(
            'Giá trị cho phép của sai số áp suất chỉnh đặt bằng ± 3% áp suất chỉnh đặt của van nhưng không nhỏ hơn ± 0,15 bar.'
        ),
    )
    assert '2 bar' in answer and '5 %' in answer and 'Không đạt' in answer and refs


def test_van_implicit_labels_decimal_comma():
    answer, _ = try_basic_calc(
        'Van an toàn chỉnh đặt 100 bar mở ở 102,5 bar thì sai số tương đối là bao nhiêu phần trăm và có đạt không?',
        lambda q: source(
            'Giá trị cho phép của sai số áp suất chỉnh đặt bằng ± 3% áp suất chỉnh đặt của van nhưng không nhỏ hơn ± 0,15 bar.'
        ),
    )
    assert '2,5 %' in answer and 'Đạt' in answer


def test_missing_source_does_not_invent_limit():
    answer, _ = try_basic_calc(
        'Van an toàn chỉnh đặt 100 bar mở ở 102,5 bar thì sai số tương đối là bao nhiêu phần trăm và có đạt không?',
        lambda q: [],
    )
    assert '2,5 %' in answer and 'Chưa đủ' in answer


def test_ban_uses_only_grounded_percent():
    q = 'Bàn tạo áp có giới hạn làm việc tối đa 1400 bar, độ tụt áp cho phép sau 5 phút là bao nhiêu bar?'
    answer, refs = try_basic_calc(
        q,
        lambda q: source(
            'Độ tụt áp sau 5 phút không được vượt quá 5% giới hạn áp suất làm việc tối đa của bàn tạo áp.'
        ),
    )
    assert '70 bar' in answer and refs
    assert 'Chưa tìm thấy' in try_basic_calc(q, lambda q: [])[0]


def test_low_pressure_van_uses_absolute_floor():
    answer, _ = try_basic_calc(
        'Van an toàn chỉnh đặt 1 bar mở ở 1,1 bar thì sai số tương đối là bao nhiêu phần trăm và có đạt không?',
        lambda q: source(
            'Sai số áp suất chỉnh đặt bằng ± 3% áp suất chỉnh đặt nhưng không nhỏ hơn ± 0,15 bar.'
        ),
    )
    assert 'Đạt' in answer and '0,15 bar' in answer


def test_bad_values_cannot_crash_chat():
    for q in [
        'Quy đổi ' + '9' * 80 + ' bar sang MPa.',
        'Sai số tương đối -1 % tại 500 bar tính sai số tuyệt đối?',
    ]:
        answer, _ = try_basic_calc(q, lambda q: [])
        assert 'Không tính được' in answer


def test_conversion_never_falls_back_to_llm():
    answer, _ = try_basic_calc('Quy đổi 700 bar sang L.', lambda q: [])
    assert 'Không đổi được' in answer


def test_percentage_of_a_quantity_without_the_word_tinh():
    # Bộ kiểm tra hệ thống: "7 % của 150 bar là bao nhiêu?" từng bị từ chối "không tìm thấy".
    answer, refs = try_basic_calc('7 % của 150 bar là bao nhiêu?', lambda q: [])
    assert '7 % × 150 bar = **10,5 bar**' in answer
    assert refs == []


def test_difference_between_two_plain_numbers():
    answer, refs = try_basic_calc('Chênh lệch giữa 100,5 và 99,8 là bao nhiêu?', lambda q: [])
    assert '**0,7**' in answer
    assert refs == []


def test_difference_keeps_units_and_is_absolute():
    answer, _ = try_basic_calc('Hiệu giữa 9,5 bar và 10 bar là bao nhiêu?', lambda q: [])
    assert '**0,5 bar**' in answer


def test_difference_with_mismatched_units_is_not_guessed():
    assert try_basic_calc('Chênh lệch giữa 5 bar và 3 L là bao nhiêu?', lambda q: []) is None


SCREEN_Q = (
    "Theo QTKĐ 1.021:2014, giá trị nhiệt độ chuẩn trung bình là bao nhiêu khi lần lượt thu được "
    "các giá trị tại các lần đo khác nhau là: 10.2, 10.3, 10.4, 10.2, 10.1?"
)


def test_mean_of_the_reported_question():
    answer, refs = try_basic_calc(SCREEN_Q, lambda q: [])
    assert "**10,24**" in answer and "51,2 / 5" in answer and refs == []


@pytest.mark.parametrize(
    "q, expected",
    [
        ("Tính trung bình cộng của 10,2; 10,3; 10,4", "**10,3**"),
        # m2: số lần đo nêu trong câu phải bằng số giá trị (trước đây "5 lần đo" với 3 giá trị).
        ("Giá trị bình quân của 3 lần đo: 20.1, 20.3 và 20.2 là bao nhiêu?", "**20,2**"),
        ("Nhiệt độ trung bình của các giá trị 10,2 °C, 10,3 °C là bao nhiêu?", "**10,25 °C**"),
        ("Nhiệt độ trung bình khi đo được 10,2 °C, 10,3 °C là bao nhiêu?", "**10,25 °C**"),
        ("Giá trị trung bình của 10,2; 10,3; 10,4 bằng bao nhiêu?", "**10,3**"),
        ("Gia tri trung binh cua 10,2; 10,3; 10,4 bang bao nhieu?", "**10,3**"),
        ("Trung bình của 1, 2 và 2 là bao nhiêu?", "**1,6667**"),
        ("Theo QTKĐ 1.021:2014, trung bình của 10.2, 10.3 là bao nhiêu?", "**10,25**"),
        ("Trung bình của -0,2; 0,4 là bao nhiêu?", "**0,1**"),
        ("Các giá trị đo là: 1000, 1200, 1300. Trung bình là bao nhiêu?", "**1166,6667**"),
        ("Lần 2: 1000, 1200, 1300. Trung bình là bao nhiêu?", "**1166,6667**"),
        ("Theo TCVN 6165:2009, trung bình của 10, 20 là bao nhiêu?", "**15**"),
        ("Áp suất trung bình của 0, 10, 20 bar là bao nhiêu?", "**10 bar**"),
        ("Trung bình của 10 bar, 20, 30 bar là bao nhiêu?", "**20 bar**"),
        ("Theo QTKĐ 1.021, trung bình của 10.2, 10.3 là bao nhiêu?", "**10,25**"),
        ("Theo QTKĐ 1.021 : 2014, trung bình của 10.2, 10.3 là bao nhiêu?", "**10,25**"),
    ],
)
def test_mean_variants(q, expected):
    assert expected in try_basic_calc(q, lambda q: [])[0]


def test_mean_with_mixed_units_is_refused():
    answer, _ = try_basic_calc("Trung bình của 10 bar, 1 MPa là bao nhiêu?", lambda q: [])
    assert "không cùng đơn vị" in answer


@pytest.mark.parametrize(
    "q",
    [
        "Công thức tính nhiệt độ chuẩn trung bình là gì?",
        "Nhiệt độ trung bình 10,2 °C có đạt không?",
    ],
)
def test_mean_without_a_list_is_left_to_rag(q):
    assert try_basic_calc(q, lambda q: []) is None


def test_mean_with_ambiguous_dots_asks_back():
    answer, refs = try_basic_calc("Trung bình của 1.400; 1.500 là bao nhiêu?", lambda q: [])
    assert answer == (
        "Chưa rõ dấu chấm trong 1.400; 1.500 là dấu thập phân hay dấu ngăn nghìn. "
        "Vui lòng viết lại, ví dụ 1400 hoặc 1,4."
    )
    assert refs == []


@pytest.mark.parametrize(
    "q, expected",
    [
        ("Trung bình cộng của −1,5; −2,5 và 1", "**-1**"),
        ("Trung bình cộng của –1,5; –2,5 và 1", "**-1**"),
        ("Năm 2023: 1000, 1200, 1100. Trung bình là bao nhiêu?", "**1100**"),
        ("Lần 1.5: 1000, 1200, 1100. Trung bình là bao nhiêu?", "**1100**"),
        ("Mẫu 1234: 1000, 1200, 1100. Trung bình là bao nhiêu?", "**1100**"),
        ("Trung bình của 10.25, 10.300, 10.4", "**10,3167**"),
        ("Trung bình của 1.400.000; 1.500.000", "**1450000**"),
        ("Trung bình của 10 bar, 20, 30", "**20 bar**"),
    ],
)
def test_mean_keeps_every_value(q, expected):
    assert expected in try_basic_calc(q, lambda q: [])[0]


@pytest.mark.parametrize(
    "q, wrong",
    [
        ("Trung bình của dải 5 – 10 bar và 6, 7, 8", "7,75"),
        ("Trung bình của 20.125, 20.250, 20.375 °C", "20250"),
        ("Trung bình của 10.25, 10.300, 10.4", "3440"),
        ("Trung bình của 5, 7, 1/2", "4,3333"),
        ("Trung bình của 5, 7, 2^3", "4,6667"),
        ("Trung bình của 10,5 ± 0,1; 10,6 ± 0,1", "5,35"),
        ("Trung bình của 3 lần đo, mỗi lần 10, 20 s", "**15 s**"),
        ("Chênh lệch giữa giá trị trung bình 10,24 và 10,4 là bao nhiêu?", "10,32"),
    ],
)
def test_mean_never_gives_a_silently_wrong_number(q, wrong):
    out = try_basic_calc(q, lambda q: [])
    assert out is None or wrong not in out[0]


@pytest.mark.parametrize(
    "q",
    [
        "Trung bình của dải 5 – 10 bar và 6, 7, 8",
        "Trung bình của 5, 7, 1/2",
        "Trung bình của 5, 7, 2^3",
        "Trung bình của 10,5 ± 0,1; 10,6 ± 0,1",
        "Trung bình của 3 lần đo, mỗi lần 10, 20 s",
        "Trung bình của 5, 7, 3-4, 9",
        "Trung bình của 10,2 × 3; 10,4",
        "Trung bình 10,2; 10,3",
    ],
)
def test_mean_with_operators_ranges_or_no_marker_is_left_alone(q):
    assert try_basic_calc(q, lambda q: []) is None


@pytest.mark.parametrize(
    "q",
    [
        "Theo QTKĐ 1.021, ở các điểm 0, 50, 100 °C thì sai số trung bình cho phép là bao nhiêu?",
        "Nhiệt độ trung bình ngày của các tháng 1, 2, 3 được ghi ở mục nào?",
        "Sai số trung bình cho phép tại 20, 40, 60 % thang đo là bao nhiêu?",
        "Áp kế cấp chính xác trung bình 1, 1,5 và 2,5 dùng chuẩn nào?",
        "Độ lệch chuẩn σ của 10.2, 10.3, 10.4 so với trung bình là bao nhiêu?",
        "Giá trị trung bình x̄ trong công thức (3), mục 6.2 và 6.3, nghĩa là gì?",
        "Kiểm tra tại các điểm 20 %, 50 % và 80 % thang đo, lấy giá trị trung bình của 3 lần đo phải không?",
        "Δ trung bình của các điểm 1, 2, 3?",
        "Chênh lệch giữa giá trị trung bình 10,24 và 10,4 là bao nhiêu?",
    ],
)
def test_non_mean_questions_are_left_to_rag(q):
    assert try_basic_calc(q, lambda q: []) is None


@pytest.mark.parametrize(
    "q",
    [
        "Giá trị trung bình của 10,2; 10,3; 10,4 trong bảng nào?",
        "Gia tri trung binh cua 10,2; 10,3 trong bang nao?",
    ],
)
def test_mean_table_question_is_left_to_rag(q):
    assert try_basic_calc(q, lambda q: []) is None


# Một số trong dãy kèm thứ làm nó không còn là giá trị đơn (độ không đảm bảo, số mũ, lũy thừa, phân số, phép nhân,
# xấp xỉ, cận trên/dưới, "...", "v.v.", dải số): trả None cho cả câu. Dấu xấp xỉ trước một giá trị ("≈ 10,2",
# "~10", "khoảng 10") cũng trả None: giá trị đó không chắc là số người dùng muốn đưa vào phép tính.
@pytest.mark.parametrize(
    "q",
    [
        "Trung bình cộng của 10,2 +/- 0,1; 10,3 +/- 0,1",
        "Trung bình cộng của 10,2+/-0,1; 10,3+/-0,1",
        "Trung bình cộng của 10,2 +- 0,1; 10,3 +- 0,1",
        "Trung bình cộng của 10,2+-0,1; 10,3+-0,1",
        "Trung bình cộng của 10,2±0,1; 10,3±0,1",
        "Trung bình của 10,2; 10,3 ± 0,1",
        "Trung bình của 10,2; 10,3 +/- 0,1",
        "Trung bình của 1e3, 2e3",
        "Trung bình của 1E3, 2E3, 3E3",
        "Trung bình của 1,5e-3, 2,5e-3",
        "Trung bình của 10, 20, 3e2",
        "Trung bình của 10, 20 %FS",
        "Trung bình của 10 bar%, 20 bar%, 30 bar%",
        "Trung bình của 1,2 x10^3; 1,3 x10^3",
        "Trung bình của 1,2·10³; 1,3·10³; 1,4·10³",
        "Trung bình của 1,2 ×10^-2; 1,3 ×10^-2",
        "Trung bình của 10, 20, 30²",
        "Trung bình của 10², 20, 30",
        "Trung bình của 5, 7, 2½",
        "Trung bình của ½, 5, 7",
        "Trung bình của 10,2; 10,4; 10,6 · 2",
        "Trung bình của 10,2 · 3; 10,4; 10,6",
        "Trung bình của ~10, 20, 30",
        "Trung bình của 10, 20, ~30",
        "Trung bình của ≈ 10,2; 10,3; 10,4",
        "Trung bình của 10,2; ≈10,3; 10,4",
        "Trung bình của khoảng 10, 20, 30",
        "Trung bình của < 0,5; 0,6; 0,7",
        "Trung bình của 0,5; 0,6; > 0,7",
        "Trung bình của ≤ 0,5; 0,6; 0,7",
        "Trung bình của 0,5; 0,6 ≥ 0,4",
        "Trung bình của 10,2(1); 10,3(1); 10,4(1)",
        "Trung bình của 10,2; 10,3; 10,4(2)",
        "Trung bình của 10,2; 10,3; ...",
        "Trung bình của 10,2; 10,3...",
        "Trung bình của 10,2, 10,3, …",
        "Trung bình của 10,2; 10,3; v.v.",
        "Trung bình của 10,2, 10,3 v.v. là bao nhiêu?",
        "Trung bình của 10, 20 đến 30",
        "Trung bình của từ 5 đến 10, 20, 30",
        "Trung bình của 10, 20 hoặc 30",
        "Trung bình của 10, 20 và nhiều giá trị khác",
        "Trung bình của 10,2; 10,3.5",
    ],
)
def test_mean_with_a_value_that_is_not_a_plain_number_is_left_alone(q):
    assert try_basic_calc(q, lambda q: []) is None


@pytest.mark.parametrize(
    "q, expected",
    [
        ("Trung bình của 10,2; 10,3. Kết quả?", "**10,25**"),
        ("Trung bình của (10,2; 10,3)", "**10,25**"),
        ("Trung bình của 10,2; 10,3, đơn vị là °C", "**10,25**"),
        ("Trung bình của 10,2 °C, 10,3 °C?", "**10,25 °C**"),
    ],
)
def test_mean_list_boundaries_still_compute(q, expected):
    assert expected in try_basic_calc(q, lambda q: [])[0]


# --- Duyệt toàn nhánh lần cuối (final-rulings.md) ---


# F-C1: dãy là các điểm đo / mức tải / điểm thang của thiết bị, không phải các giá trị cần lấy trung bình.
@pytest.mark.parametrize(
    "q",
    [
        "Sai số trung bình của áp kế tại 10, 20, 30 bar là bao nhiêu?",  # M3
        "Hệ số hiệu chính trung bình của nhiệt kế ở 0 °C và 100 °C là bao nhiêu?",  # M4
        "Độ không đảm bảo đo trung bình của cân ở các mức tải 100 g, 200 g, 500 g?",  # M5
        "Lưu lượng trung bình của đồng hồ ở các lưu lượng 10, 20, 40 L/h là bao nhiêu?",  # M22
        "Độ lặp lại trung bình của áp kế tại 25 %, 50 %, 75 % thang là bao nhiêu",  # M27
        "Giá trị trung bình của sai số ở 0 bar, 5 bar và 10 bar là bao nhiêu?",  # M29
        "Sai số trung bình của nhiệt kế ứng với 0 °C, 50 °C, 100 °C?",
        "Sai so trung binh cua ap ke tai 10, 20, 30 bar la bao nhieu?",
        "Sai số trung bình tại các điểm đo là: 10, 20, 30 bar",
        "Sai số trung bình của cân tương ứng 100 g, 200 g là bao nhiêu?",
        "Sai số trung bình của đồng hồ ở lưu lượng 10, 20 L/h?",
        "Sai số trung bình tại 10, 20 bar: 0,1; 0,2",
        "Sai số trung bình tại 10 bar, 20 bar lần lượt là 0,1; 0,2",
        "Sai số trung bình của áp kế tại 10, 20, 30 bar là: 0,1; 0,2; 0,3",
        "Sai số trung bình các mức 10, 20, 30 bar?",
    ],
)
def test_mean_of_measuring_points_is_left_to_rag(q):
    assert try_basic_calc(q, lambda q: []) is None


# F-I1: câu hỏi tính đại lượng khác; "trung bình" chỉ là bổ ngữ.
@pytest.mark.parametrize(
    "q",
    [
        "Tính γ, biết sai số trung bình lớn nhất và nhỏ nhất lần lượt là 0,2 và 0,1 %",  # I1
        "Tính γ với δmax, δmin là sai số trung bình lớn nhất và nhỏ nhất: 0,2; 0,1",  # I2
        "Tính hiệu giữa giá trị trung bình lớn nhất và nhỏ nhất, lần lượt là 10,4 và 10,1",  # I6
        "Sai số của giá trị trung bình so với giá trị chuẩn 10,0 khi các lần đo là 10,2; 10,3; 10,4?",  # M6
        "Nhiệt độ trung bình của 2 nhiệt kế là 20,5 và 20,7 °C, nhiệt độ chuẩn 20,0 °C. Sai số bằng bao nhiêu?",  # M7
        "Tính độ lặp lại khi sai số trung bình các lần đo là: 0,2; 0,1",
        "Tính sai số khi giá trị trung bình của các lần đo là: 10,2; 10,3",
        "Giá trị trung bình max và min lần lượt là 10,4 và 10,1, gamma bằng bao nhiêu?",
        "Độ lặp lại của các giá trị trung bình: 10,2; 10,3 là bao nhiêu?",
        "Các giá trị trung bình đo được là 10,2; 10,4. Chênh bao nhiêu?",
    ],
)
def test_mean_is_not_the_asked_quantity(q):
    assert try_basic_calc(q, lambda q: []) is None


@pytest.mark.parametrize(
    "q, expected",
    [
        ("Sai số trung bình của 0,5 và 0,3 là bao nhiêu?", "**0,4**"),  # T3
        ("Tính giá trị trung bình của các lần đo: 10,2; 10,3", "**10,25**"),
        ("Tính giúp tôi trung bình cộng của 10,2; 10,3", "**10,25**"),
        (
            "Nhiệt độ trung bình khi hiệu chuẩn đo được 10,2 °C, 10,3 °C là bao nhiêu?",
            "**10,25 °C**",
        ),
        ("Trung bình của 15 min, 16 min là bao nhiêu?", "**15,5 min**"),
    ],
)
def test_mean_still_answers_when_the_mean_is_asked(q, expected):
    assert expected in try_basic_calc(q, lambda q: [])[0]


@pytest.mark.parametrize(
    "q, n, k",
    [
        ("Giá trị trung bình của 4 lần đo là 10,2; 10,3; 10,4; 10,2 và 10,1", 4, 5),  # M19
        ("Giá trị bình quân của 5 lần đo: 20.1, 20.3 và 20.2 là bao nhiêu?", 5, 3),
    ],
)
def test_stated_count_differs_from_the_values_asks(q, n, k):
    answer, refs = try_basic_calc(q, lambda q: [])
    assert answer == f"Câu hỏi nêu {n} lần đo nhưng có {k} giá trị. Vui lòng kiểm tra lại."
    assert refs == []


def test_bullet_list_is_never_read_as_negative():
    out = try_basic_calc("Giá trị trung bình của các lần đo là:\n- 10,2\n- 10,3", lambda q: [])
    assert out is None or ("**10,25**" in out[0] and "-10" not in out[0])


def test_percent_of_branch_leaves_formula_inputs_alone():
    # G18: hai "ký hiệu = số" là số liệu công thức γ, không phải "0,2 % của 0,1 bar".
    assert try_basic_calc("Cho δmax=0,2 %; δmin=0,1 bar. Tính γ", lambda q: []) is None
    answer, _ = try_basic_calc("7 % của 150 bar là bao nhiêu?", lambda q: [])
    assert "**10,5 bar**" in answer


# M21: "tại <một số + đơn vị>" ngay trước ":"/"là"/"lần lượt là" là điều kiện đo, không phải điểm đo. Trung bình chỉ
# lấy trên dãy sau dấu hiệu, không gồm số điều kiện.
@pytest.mark.parametrize(
    "q, expected",
    [
        # M21
        ("Nhiệt độ trung bình của 3 lần đo tại 20 °C: 10,2; 10,3; 10,1 là bao nhiêu?", "**10,2**"),
        ("Trung bình của 3 lần đo tại 20 °C: 10,1; 10,2; 10,3", "**10,2**"),
        ("Sai số trung bình tại 10 bar là 0,2; 0,1; 0,3", "**0,2**"),
        ("Sai số trung bình tại 10 bar lần lượt là 0,2; 0,4", "**0,3**"),
        ("Nhiet do trung binh cua 3 lan do tai 20 °C: 10,2; 10,3; 10,1 la bao nhieu?", "**10,2**"),
    ],
)
def test_mean_with_a_single_measuring_condition_averages_the_list_only(q, expected):
    out = try_basic_calc(q, lambda q: [])
    assert out is not None and expected in out[0], out
    assert "3 giá trị" in out[0] or "2 giá trị" in out[0]
    assert "20" not in out[0].split("):")[0] and "10 bar" not in out[0]


@pytest.mark.parametrize(
    "q",
    [
        "Sai số trung bình của áp kế tại 10, 20, 30 bar là bao nhiêu?",  # M3
        "Sai số trung bình tại 20 °C và 30 °C: 10,2; 10,3",
        "Sai số trung bình tại 20 °C, ở 30 °C: 10,2; 10,3",
        "Sai số trung bình tại 10 bar là: 10, 20, 30 bar",
        "Sai số trung bình tại 20 °C lần lượt là 10 °C; 20 °C; 30 °C",
    ],
)
def test_mean_condition_exemption_does_not_open_measuring_points(q):
    assert try_basic_calc(q, lambda q: []) is None


# Review #2: "trung bình" kèm định ngữ là loại trung bình khác; trung bình cộng sẽ là số sai.
@pytest.mark.parametrize(
    "q",
    [
        "Tính trung bình bình phương các giá trị: 1; 2; 3",
        "Tính trung bình nhân của các giá trị: 1; 2; 4",
        "Tính trung bình có trọng số của các giá trị: 10; 20; 30",
        "Tính trung bình trượt của các giá trị: 10; 20; 30; 40",
        "Tính trung bình điều hòa của các giá trị: 1; 2; 4",
        "Tính trung bình hình học của các giá trị: 1; 2; 4",
        "Tính trung bình toàn phương của các giá trị: 1; 2; 3",
        "Tính trung bình căn quân phương của các giá trị: 1; 2; 3",
        "Tính trung bình cộng có trọng số của các giá trị: 10; 20; 30",
        "Tính bình quân gia quyền của các giá trị: 10; 20; 30",
        "Tinh trung binh nhan cua cac gia tri: 1; 2; 4",
    ],
)
def test_other_kinds_of_mean_are_left_to_rag(q):
    assert try_basic_calc(q, lambda q: []) is None


# Review #2: câu chỉ lấy một phần dãy; trung bình cả dãy là số sai.
@pytest.mark.parametrize(
    "q",
    [
        "Tính giá trị trung bình của hai lần đo cuối: 10,2; 10,3; 10,4",
        "Giá trị trung bình của 3 giá trị đầu trong các lần đo: 10,2; 10,3; 10,4; 10,8 là bao nhiêu?",
        "Tính giá trị trung bình sau khi loại bỏ giá trị thô 12,5 của các giá trị đo được: 10,2; 10,3; 12,5",
        "Tính trung bình các giá trị, bỏ qua giá trị lớn: 10,2; 10,3; 12,5",
        "Tính trung bình các giá trị ngoại trừ 12,5: 10,2; 10,3; 12,5",
        "Tính trung bình các giá trị không kể 12,5: 10,2; 10,3; 12,5",
        "Tinh gia tri trung binh cua hai lan do cuoi: 10,2; 10,3; 10,4",
    ],
)
def test_mean_of_a_selection_is_left_to_rag(q):
    assert try_basic_calc(q, lambda q: []) is None


# Review #2: số lượng nêu bằng chữ hoặc "n giá trị/số" khác số giá trị thì hỏi lại.
@pytest.mark.parametrize(
    "q, expected",
    [
        (
            "Tính trung bình năm lần đo: 10.2, 10.3, 10.4, 10.2",
            "Câu hỏi nêu 5 lần đo nhưng có 4 giá trị. Vui lòng kiểm tra lại.",
        ),
        (
            "Tính trung bình 3 giá trị: 10,2; 10,3",
            "Câu hỏi nêu 3 giá trị nhưng có 2 giá trị. Vui lòng kiểm tra lại.",
        ),
        (
            "Tính trung bình 3 số: 10,2; 10,3",
            "Câu hỏi nêu 3 số nhưng có 2 giá trị. Vui lòng kiểm tra lại.",
        ),
        (
            "Tính trung bình mười lần đo: 1; 2; 3",
            "Câu hỏi nêu 10 lần đo nhưng có 3 giá trị. Vui lòng kiểm tra lại.",
        ),
        (
            "Tính trung bình mười hai lần đo: 1; 2; 3",
            "Câu hỏi nêu 12 lần đo nhưng có 3 giá trị. Vui lòng kiểm tra lại.",
        ),
        (
            "Tính trung bình hai mươi mốt lần đo: 1; 2; 3",
            "Câu hỏi nêu 21 lần đo nhưng có 3 giá trị. Vui lòng kiểm tra lại.",
        ),
        (
            "Tinh trung binh nam lan do: 10.2, 10.3, 10.4, 10.2",
            "Câu hỏi nêu 5 lần đo nhưng có 4 giá trị. Vui lòng kiểm tra lại.",
        ),
    ],
)
def test_spelled_out_or_value_count_mismatch_asks(q, expected):
    assert try_basic_calc(q, lambda q: []) == (expected, [])


@pytest.mark.parametrize(
    "q, expected",
    [
        ("Tính trung bình năm lần đo: 10.2, 10.3, 10.4, 10.2, 10.1", "**10,24**"),
        ("Tính trung bình 2 giá trị: 10,2; 10,3", "**10,25**"),
        ("Tính trung bình ba lần đo: 10,2; 10,3; 10,4", "**10,3**"),
        ("Các giá trị đo được sau lần đo thứ hai không tính. Trung bình của 10,2; 10,3", None),
    ],
)
def test_spelled_out_count_that_matches_still_computes(q, expected):
    out = try_basic_calc(q, lambda q: [])
    if expected is None:
        assert out is None or "giá trị" in out[0]
    else:
        assert expected in out[0]


# Review #3: đơn vị lạ sau số cuối, hoặc số nhóm nghìn bằng khoảng trắng trong dãy ',' / ';'.
@pytest.mark.parametrize(
    "q",
    [
        "Tính trung bình cộng các giá trị đo được: 10,2; 10,3; 10,4 nghìn",
        "Tính trung bình các giá trị: 10, 200 300, 400",
        "Tính trung bình các giá trị: 10; 200 300; 400",
        "Tính trung bình các giá trị: 10,2; 10,3; 10,4 K",
        "Tính trung bình các giá trị: 10; 20; 30 Hz",
        "Tính trung bình các giá trị: 10; 20; 30 độ",
        "Tính trung bình các giá trị: 10; 20; 30 triệu",
        "Tính trung bình các giá trị: 10; 20; 30 phần trăm",
    ],
)
def test_mean_with_unknown_unit_or_space_grouping_is_left_alone(q):
    assert try_basic_calc(q, lambda q: []) is None


def test_mean_with_a_known_and_an_unknown_unit_is_refused():
    q = "Tính trung bình cộng các giá trị đo được: 10,2 °C; 10,3; 10,4 K"
    answer, refs = try_basic_calc(q, lambda q: [])
    assert "không cùng đơn vị" in answer and "10,3 °C" not in answer and refs == []


@pytest.mark.parametrize(
    "q, expected",
    [
        (SCREEN_Q, "**10,24**"),
        ("Nhiệt độ trung bình của 3 lần đo tại 20 °C: 10,2; 10,3; 10,1 là bao nhiêu?", "**10,2**"),
        ("Trung bình của 10,2; 10,3 thì bằng bao nhiêu?", "**10,25**"),
        ("Trung bình của 10,2; 10,3 nhé", "**10,25**"),
        ("Trung bình của 1 400 và 1 500", "**1450**"),
    ],
)
def test_review_fixes_keep_plain_means(q, expected):
    out = try_basic_calc(q, lambda q: [])
    assert out is not None and expected in out[0], out


def test_difference_phrased_as_do_chenh():
    answer, _ = try_basic_calc('Độ chênh giữa 6,5 MPa và 6,2 MPa bằng bao nhiêu?', lambda q: [])
    assert '**0,3 MPa**' in answer


def test_reading_error_asked_without_absolute_or_relative():
    answer, _ = try_basic_calc(
        'Tính sai số của phép đo khi số chỉ là 50,5 và giá trị chuẩn là 50', lambda q: []
    )
    assert '**0,5**' in answer


@pytest.mark.parametrize(
    "q, expected",
    [
        ("Tính giá trị trung bình của các số đọc 100 200 300 bar", "**200 bar**"),
        ("Trung bình của 110 120 130 bar bằng bao nhiêu?", "**120 bar**"),
        ("Trung bình của 10,2 10,3 10,4 là bao nhiêu?", "**10,3**"),
    ],
)
def test_mean_of_a_space_separated_list(q, expected):
    assert expected in try_basic_calc(q, lambda q: [])[0]


@pytest.mark.parametrize(
    "q",
    [
        # hai số: "200 250" đọc là một số như "101 325 Pa"; nhóm nghìn; trộn dấu phẩy và dấu cách
        "Trung bình của 200 250 bar là bao nhiêu?",
        "Trung bình của 1 000 2 000 bar là bao nhiêu?",
        "Trung bình của 10, 20 30 40 là bao nhiêu?",
        "Trung bình của 10 20 30, 40 là bao nhiêu?",
        "Trung bình của -10 20 30 là bao nhiêu?",
    ],
)
def test_mean_of_an_ambiguous_space_list_is_left_alone(q):
    assert try_basic_calc(q, lambda q: []) is None
