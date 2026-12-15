"""Câu trả lời theo khuôn."""

import pytest

from query.phieu import answer, catalog, check


def rendered(question, phep, *bien, **kwargs):
    phieu = {
        "loai": "tinh",
        "phep": phep,
        "bien": [{"ten": t, "so": s, "don_vi": d, "trich": ""} for t, s, d in bien],
    }
    return answer.render(check.check(question, phieu, catalog.BASIC), **kwargs)


def test_error_answer_restates_and_substitutes():
    text = rendered(
        "Áp kế chỉ 10,08 bar, chuẩn 10 bar, sai số?",
        "sai_so",
        ("so_chi", "10,08", "bar"),
        ("chuan", "10", "bar"),
    )
    assert "Hiểu đề: số chỉ = 10,08 bar; giá trị chuẩn = 10 bar." in text
    assert "10,08 − 10 = **0,08 bar**" in text
    assert "0,08 / 10 × 100 = **0,8 %**" in text
    assert "⚠" not in text and "giới hạn" not in text


@pytest.mark.parametrize(
    "question,phep,bien,expected",
    [
        (
            "Chênh lệch giữa 2 bar và 215 kPa là bao nhiêu kPa?",
            "chenh_lech",
            [("a", "2", "bar"), ("b", "215", "kPa")],
            "**15 kPa**",
        ),
        (
            "tb của 101, 102 và 104 kPa",
            "trung_binh",
            [("x", n, "kPa") for n in ("101", "102", "104")],
            "**102,3333 kPa**",
        ),
        (
            "2,5 %FS của áp kế 0÷60 bar là bao nhiêu bar",
            "phan_tram",
            [("ti_le", "2,5", "%"), ("gia_tri", "60", "bar")],
            "**1,5 bar**",
        ),
        (
            "tỉ số 10 bar trên 200 kPa",
            "ti_so",
            [("tu", "10", "bar"), ("mau", "200", "kPa")],
            "**5**",
        ),
        ("5 kg/cm2 bằng bao nhiêu kPa", "doi_don_vi", [("x", "5", "kg/cm2")], "**490,3325 kPa**"),
        (
            "Áp kế chỉ -5 kPa, chuẩn -4 kPa, sai số?",
            "sai_so",
            [("so_chi", "-5", "kPa"), ("chuan", "-4", "kPa")],
            "(−5) − (−4) = **−1 kPa**",
        ),
    ],
)
def test_results(question, phep, bien, expected):
    assert expected in rendered(question, phep, *bien)


def test_kgf_reading_is_stated():
    assert "kg/cm² là kgf/cm²" in rendered(
        "5 kg/cm2 bằng bao nhiêu kPa", "doi_don_vi", ("x", "5", "kg/cm2")
    )


def test_verdict_question_never_gets_a_conclusion_without_a_limit():
    text = rendered(
        "Áp kế chỉ 10,08 bar, chuẩn 10 bar, đạt không?",
        "sai_so",
        ("so_chi", "10,08", "bar"),
        ("chuan", "10", "bar"),
    )
    assert "Chưa đủ nguồn xác định giới hạn" in text
    assert "**Đạt**" not in text and "Không đạt" not in text


def test_warning_only_for_unreviewed_formulas():
    args = ("Áp kế chỉ 2 bar, chuẩn 1 bar", "sai_so", ("so_chi", "2", "bar"), ("chuan", "1", "bar"))
    source = {"latex": r"\delta = x - x_0", "document": "QTKĐ 1.071", "section": "5.2.4"}
    assert rendered(*args, unreviewed=True).startswith("⚠")
    assert r"$\delta = x - x_0$ (QTKĐ 1.071, mục 5.2.4) [1]" in rendered(*args, source=source)


def test_question_back_names_what_is_missing_and_what_is_known():
    text = rendered("Áp kế chỉ 10,08 bar, sai số?", "sai_so", ("so_chi", "10,08", "bar"))
    assert "còn thiếu **giá trị chuẩn**" in text and "số chỉ 10,08 bar" in text


def test_series_is_restated_once():
    text = rendered(
        "tb của 101, 102 và 104 kPa",
        "trung_binh",
        *[("x", n, "kPa") for n in ("101", "102", "104")],
    )
    assert "Hiểu đề: giá trị trong dãy = 101; 102; 104 kPa." in text
