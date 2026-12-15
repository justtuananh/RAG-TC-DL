"""Bộ kiểm 8 luật: phiếu ghi sẵn (chỉ câu nửa dev của evaluation/calc_ui)."""

from decimal import Decimal

import pytest

from query.phieu import catalog, check

# Phép có kết luận chưa vào danh mục (bước 5); khai ở đây để thử luật chung.
TUT_AP = catalog.Op(
    "tut_ap_ban",
    "độ tụt áp bàn tạo áp",
    (catalog.Var("p_max", "áp suất làm việc tối đa"), catalog.Var("tut", "độ tụt áp")),
    "verdict",
    ignore=("5 phút",),
)


def slip(phep, *bien, loai="tinh", don_vi_dich=""):
    return {
        "loai": loai,
        "phep": phep,
        "don_vi_dich": don_vi_dich,
        "bien": [{"ten": t, "so": s, "don_vi": d, "trich": ""} for t, s, d in bien],
    }


def run(question, phieu, ops=catalog.BASIC):
    return check.check(question, phieu, ops)


def values(verdict):
    return [(v.key, v.value, v.unit) for v in verdict.values]


def test_two_values_with_cues():
    q = "Áp kế của tôi chỉ 10,08 bar trong khi chuẩn là 10 bar. Sai số tuyệt đối và tương đối?"
    v = run(q, slip("sai_so", ("so_chi", "10,08", "bar"), ("chuan", "10", "bar")))
    assert v.status == "compute"
    assert values(v) == [("so_chi", Decimal("10.08"), "bar"), ("chuan", Decimal("10"), "bar")]
    assert q[slice(*v.values[0].span)] == "10,08"


def test_swapped_roles_are_asked():
    q = "Áp kế chỉ 10,08 bar trong khi chuẩn là 10 bar, sai số?"
    v = run(q, slip("sai_so", ("so_chi", "10", "bar"), ("chuan", "10,08", "bar")))
    assert (v.status, v.reason) == ("ask", "vai_tro_mo_ho")


def test_roles_without_any_cue_are_asked():
    v = run(
        "Sai số giữa 10,08 bar và 10 bar?",
        slip("sai_so", ("so_chi", "10,08", "bar"), ("chuan", "10", "bar")),
    )
    assert (v.status, v.reason) == ("ask", "vai_tro_mo_ho")


def test_symbol_assignment_beats_the_model():
    q = "so_chi = 10 bar, chuan = 10,08 bar, sai số?"
    v = run(q, slip("sai_so", ("so_chi", "10,08", "bar"), ("chuan", "10", "bar")))
    assert (v.status, v.reason) == ("ask", "vai_tro_mo_ho")


def test_a_number_cannot_fill_two_variables():
    v = run(
        "Bàn tạo áp tụt 12 bar sau 5 phút thì đạt không?",
        slip("tut_ap_ban", ("p_max", "12", "bar"), ("tut", "12", "bar")),
        (TUT_AP,),
    )
    assert (v.status, v.reason) == ("ask", "so_khong_co_trong_cau")


def test_invented_number_is_not_accepted():
    v = run(
        "Áp kế chỉ 10,08 bar", slip("sai_so", ("so_chi", "10,08", "bar"), ("chuan", "10", "bar"))
    )
    assert (v.status, v.reason) == ("ask", "so_khong_co_trong_cau")


def test_unexplained_number_is_asked():
    q = "quả cân 5kg, khối lượng thực tế 5,000 35 kg, sai số khối lượng tương đối?"
    v = run(q, slip("sai_so", ("so_chi", "5,000", "kg"), ("chuan", "5", "kg")))
    assert (v.status, v.reason) == ("ask", "so_khong_giai_thich")
    assert "35" in v.detail


def test_key_outside_the_operation_passes_through():
    q = "Quả cân chuẩn 2 000 g mà cân chỉ 2 001,2 g thì sai bao nhiêu phần trăm?"
    v = run(q, slip("phan_tram", ("so_chi", "2001,2", "g"), ("chuan", "2000", "g")))
    assert (v.status, v.reason) == ("passthrough", "json_hong")


@pytest.mark.parametrize(
    "phieu",
    [
        None,
        {},
        {"loai": "tinh", "phep": "la", "bien": []},
        {"loai": "tinh", "phep": "sai_so", "bien": [1]},
    ],
)
def test_broken_slip_passes_through(phieu):
    assert run("1 bar", phieu).status == "passthrough"


def test_lookup_question_passes_through():
    assert run("Kiểm áp kế thế nào?", slip("khong", loai="tra_cuu")).status == "passthrough"


def test_missing_variables_are_listed():
    v = run("Tính sai số van an toàn giúp tôi", slip("sai_so", loai="ngoai_danh_muc"))
    assert (v.status, v.reason) == ("ask", "thieu_bien")
    assert [m.key for m in v.missing] == ["so_chi", "chuan"]


def test_out_of_catalog_with_numbers_is_refused():
    q = "Tính tiền phí kiểm định cho 12 van an toàn 40 bar"
    v = run(q, slip("sai_so", loai="ngoai_danh_muc"))
    assert (v.status, v.reason) == ("refuse", "ngoai_danh_muc")


def test_missing_unit_is_asked():
    q = "Áp kế chỉ 10,08 bar, chuẩn 10, sai số?"
    v = run(q, slip("sai_so", ("so_chi", "10,08", "bar"), ("chuan", "10", "bar")))
    assert (v.status, v.reason) == ("ask", "don_vi_thieu")


@pytest.mark.parametrize("unit", ["N.m", "mPa"])
def test_unknown_unit_is_asked_not_dropped(unit):
    q = f"Cờ lê đọc 102 {unit}, chuẩn 100 {unit}, đạt không?"
    v = run(q, slip("sai_so", ("so_chi", "102", unit), ("chuan", "100", unit)))
    assert (v.status, v.reason) == ("ask", "don_vi_la")


def test_units_of_different_kinds():
    q = "Áp kế chỉ 10 bar, chuẩn 10 kg, sai số?"
    v = run(q, slip("sai_so", ("so_chi", "10", "bar"), ("chuan", "10", "kg")))
    assert (v.status, v.reason) == ("ask", "don_vi_khac_loai")


def test_ambiguous_dot_is_asked():
    q = "Áp kế chỉ 1.250 bar, chuẩn 1.200 bar, sai số?"
    v = run(q, slip("sai_so", ("so_chi", "1.250", "bar"), ("chuan", "1.200", "bar")))
    assert (v.status, v.reason) == ("ask", "dau_cham_mo_ho")


@pytest.mark.parametrize("prefix", ["khoảng ", "±", "≤ "])
def test_approximate_value_is_asked(prefix):
    q = f"Áp kế chỉ {prefix}10,08 bar, chuẩn 10 bar, sai số?"
    v = run(q, slip("sai_so", ("so_chi", "10,08", "bar"), ("chuan", "10", "bar")))
    assert v.status == "ask"


def test_series_shares_the_trailing_unit():
    q = "trung bình cộng của 40,02 - 40,05 - 39,98 - 40,07 bar"
    v = run(q, slip("trung_binh", *[("x", n, "bar") for n in ("40,02", "40,05", "39,98", "40,07")]))
    assert v.status == "compute"
    assert [u for _, _, u in values(v)] == ["bar"] * 4


def test_count_of_readings_is_explained():
    q = "Mình đo 3 lần được 101, 102 và 104 kPa, lấy giá trị trung bình giúp"
    v = run(q, slip("trung_binh", *[("x", n, "kPa") for n in ("101", "102", "104")]))
    assert v.status == "compute"


def test_dropped_reading_is_noticed():
    q = "trung bình của 101, 102 và 104 kPa"
    v = run(q, slip("trung_binh", ("x", "101", "kPa"), ("x", "102", "kPa")))
    assert (v.status, v.reason) == ("ask", "so_khong_giai_thich")


def test_series_and_document_code():
    op = catalog.Op(
        "d07",
        "sai số nhiệt độ",
        (
            catalog.Var("tch", "số đọc chuẩn", series=True),
            catalog.Var("tk", "số đọc thiết bị", series=True),
            catalog.Var("dch", "số hiệu chính"),
        ),
        "formula",
    )
    q = "Theo QTKĐ 1.158: chuẩn đọc 3 lần 150,1; 150,2; 150,0 °C, thiết bị đọc 150,6; 150,7; 150,8 °C, δch = 0,1 °C. Tính sai số"
    bien = [("tch", n, "°C") for n in ("150,1", "150,2", "150,0")]
    bien += [("tk", n, "°C") for n in ("150,6", "150,7", "150,8")] + [("dch", "0,1", "°C")]
    v = run(q, slip("d07", *bien), (op,))
    assert v.status == "compute" and len(v.values) == 7


def test_range_lower_bound_zero_and_tolerance_sign():
    q = "Sai số cho phép ±1,6 % toàn thang, thang đo 0 đến 250 bar thì được phép lệch bao nhiêu bar?"
    v = run(q, slip("phan_tram", ("ti_le", "1,6", "%"), ("gia_tri", "250", "bar")))
    assert v.status == "compute"
    q = "2,5 %FS của áp kế 0÷60 bar là bao nhiêu bar"
    v = run(q, slip("phan_tram", ("ti_le", "2,5", "%"), ("gia_tri", "60", "bar")))
    assert v.status == "compute"
    q = "1,6 % của thang 10 đến 250 bar"
    v = run(q, slip("phan_tram", ("ti_le", "1,6", "%"), ("gia_tri", "250", "bar")))
    assert (v.status, v.reason) == ("ask", "so_khong_giai_thich")


def test_target_unit_is_read_from_the_question():
    q = "Chênh lệch giữa 2 bar và 215 kPa là bao nhiêu kPa?"
    v = run(q, slip("chenh_lech", ("a", "2", "bar"), ("b", "215", "kPa")))
    assert (v.status, v.target) == ("compute", "kPa")


def test_conversion_without_a_target_is_asked():
    v = run("Đổi 5 bar", slip("doi_don_vi", ("x", "5", "bar"), don_vi_dich="kPa"))
    assert (v.status, v.reason) == ("ask", "don_vi_thieu")


def test_ratio_follows_the_written_order():
    q = "tỉ số 10 bar trên 2 bar"
    assert run(q, slip("ti_so", ("tu", "10", "bar"), ("mau", "2", "bar"))).status == "compute"
    v = run(q, slip("ti_so", ("tu", "2", "bar"), ("mau", "10", "bar")))
    assert (v.status, v.reason) == ("ask", "vai_tro_mo_ho")


def test_zero_reference_is_refused():
    q = "Áp kế chỉ 1 bar, chuẩn 0 bar, sai số?"
    v = run(q, slip("sai_so", ("so_chi", "1", "bar"), ("chuan", "0", "bar")))
    assert (v.status, v.reason) == ("refuse", "mien_gia_tri")


@pytest.mark.parametrize(
    "written",
    [
        "âm 5 bar",
        "trừ 5 bar",
        "5 nghìn bar",
        "5 triệu bar",
        "5 bar rưỡi",
        "5 chục bar",
        "5 phần nghìn bar",
    ],
)
def test_words_that_change_the_value_are_asked(written):
    q = f"Áp kế chỉ {written}, chuẩn 4 bar, sai số?"
    v = run(q, slip("sai_so", ("so_chi", "5", "bar"), ("chuan", "4", "bar")))
    assert (v.status, v.reason) == ("ask", "so_khong_giai_thich")


def test_percent_written_in_words():
    q = "20 phần trăm của 150 kg"
    v = run(q, slip("phan_tram", ("ti_le", "20", "%"), ("gia_tri", "150", "kg")))
    assert v.status == "compute"
