"""Phép có kết luận: van an toàn và độ tụt áp bàn tạo áp (giới hạn chỉ lấy từ nguồn)."""

from query import basic_calc
from query.phieu import flow

VALVE_RULE = "Giá trị cho phép của sai số áp suất chỉnh đặt bằng ± 3% áp suất chỉnh đặt của van nhưng không nhỏ hơn ± 0,15 bar."
DROP_RULE = (
    "Độ tụt áp sau 5 phút không được vượt quá 5% giới hạn áp suất làm việc tối đa của bàn tạo áp."
)


def source(text):
    return lambda q: [{"payload": {"text": text, "file_stem": "qtkd", "section_path": "6.3"}}]


def slip(phep, *items):
    return {
        "loai": "tinh",
        "phep": phep,
        "bien": [{"ten": t, "so": s, "don_vi": u, "trich": ""} for t, s, u in items],
    }


def model(s):
    return lambda question, ops, pending=None, **kw: s


def run(question, s, retrieve):
    return flow.first(question, turn=0, extractor=model(s), retrieve=retrieve)


T01 = "Bàn tạo áp làm việc tối đa 600 bar, sau 5 phút tụt 28 bar, đạt không?"
T01_SLIP = slip("tut_ap_ban_tao_ap", ("pmax", "600", "bar"), ("tut", "28", "bar"))
V04 = "van an toàn đặt 1,6 MPa mở ở 1,63 MPa thì có đạt yêu cầu không"
V04_SLIP = slip("van_an_toan", ("pcd", "1,6", "MPa"), ("pm", "1,63", "MPa"))


def test_pressure_drop_within_limit_is_passed_with_the_source():
    out = run(T01, T01_SLIP, source(DROP_RULE))
    assert out.kind == "answer" and out.hits
    assert "5 % × 600 bar = **30 bar**" in out.text and "28 bar" in out.text
    assert out.text.rstrip(".").endswith("**Đạt**") and "Không đạt" not in out.text


def test_pressure_drop_over_limit_fails():
    s = slip("tut_ap_ban_tao_ap", ("pmax", "600", "bar"), ("tut", "35", "bar"))
    out = run(
        "Bàn tạo áp làm việc tối đa 600 bar, sau 5 phút tụt 35 bar, đạt không?",
        s,
        source(DROP_RULE),
    )
    assert "**Không đạt**" in out.text


def test_no_source_means_no_verdict():
    out = run(T01, T01_SLIP, lambda q: [])
    assert out.kind == "answer" and out.hits == []
    assert "Chưa tìm thấy nguồn" in out.text
    assert "Đạt" not in out.text


def test_valve_in_mixed_units_keeps_the_setpoint_unit():
    out = run(V04, V04_SLIP, source(VALVE_RULE))
    assert (
        "**0,03 MPa**" in out.text
        and "±0,048 MPa" in out.text
        and out.text.rstrip(".").endswith("**Đạt**")
    )


def test_valve_pressure_unit_conversion_between_bar_and_mpa():
    q = "van an toàn đặt 16 bar mở ở 1,64 MPa thì có đạt không"
    out = run(
        q, slip("van_an_toan", ("pcd", "16", "bar"), ("pm", "1,64", "MPa")), source(VALVE_RULE)
    )
    assert "**0,4 bar**" in out.text and "**Đạt**" in out.text


def test_valve_missing_opening_pressure_asks_back():
    q = "van an toàn đặt 1,6 MPa có đạt không"
    out = run(q, slip("van_an_toan", ("pcd", "1,6", "MPa")), source(VALVE_RULE))
    assert (out.kind, out.reason) == ("ask", "thieu_bien") and out.phieu_cho["thieu"] == ["pm"]


def test_swapped_roles_are_not_computed():
    q = "van an toàn mở ở 1,63 MPa, chỉnh đặt 1,6 MPa thì có đạt không"
    out = run(
        q, slip("van_an_toan", ("pcd", "1,63", "MPa"), ("pm", "1,6", "MPa")), source(VALVE_RULE)
    )
    assert out.kind == "ask" and out.reason == "vai_tro_mo_ho"


def test_unknown_equipment_is_not_forced_into_the_pressure_drop_rule():
    q = "Bình phân ly giới hạn làm việc 400 bar, sau 5 min áp giảm từ 400 xuống 378 bar, đạt không?"
    s = slip("tut_ap_ban_tao_ap", ("pmax", "400", "bar"), ("tut", "378", "bar"))
    out = run(q, s, source(DROP_RULE))
    assert out.kind != "answer"  # số 400 thứ hai chưa được giải thích


def test_both_paths_give_the_same_result():
    # Đường tắt cũ và phiếu dùng cùng hàm: cùng đầu vào, cùng kết quả.
    q = "Van an toàn chỉnh đặt 100 bar mở ở 102,5 bar, có đạt không?"
    old, _ = basic_calc.try_basic_calc(q, source(VALVE_RULE))
    new = run(
        q, slip("van_an_toan", ("pcd", "100", "bar"), ("pm", "102,5", "bar")), source(VALVE_RULE)
    )
    assert old in new.text


def test_mean_is_not_computed_when_another_quantity_is_asked():
    q = "Tính độ lệch chuẩn Sc của các số đọc 599,5; 599,7; 599,6 °C tại điểm kiểm tra của lò nhiệt"
    s = slip("trung_binh", ("x", "599,5", "°C"), ("x", "599,7", "°C"), ("x", "599,6", "°C"))
    out = run(q, s, lambda q: [])
    assert (out.kind, out.reason) == ("refuse", "ngoai_danh_muc")


def test_mean_still_answers_when_the_mean_is_asked():
    q = "Tính trung bình của các số đọc 599,5; 599,7; 599,6 °C"
    s = slip("trung_binh", ("x", "599,5", "°C"), ("x", "599,7", "°C"), ("x", "599,6", "°C"))
    assert run(q, s, lambda q: []).kind == "answer"
