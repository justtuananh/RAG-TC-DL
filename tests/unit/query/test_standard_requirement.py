"""Câu hỏi chuẩn mẫu phải có đặc tính đo lường thế nào - query.standard_requirement.

Chuẩn mẫu phải (1) có phạm vi đo phủ phạm vi đo của thiết bị cần kiểm và (2) có sai số cho phép không lớn
hơn tỷ số (lấy từ bảng phương tiện kiểm định của quy trình) nhân sai số cho phép của thiết bị cần kiểm,
trong đó sai số cho phép của thiết bị = (Max - Min) × cấp chính xác / 100.
"""

import pytest

from knowledge.catalog_codes import CatalogCode
from query import standard_requirement

QUESTION = (
    "Theo ĐLVN 08:2011, để kiểm định được áp kế lò xo có phạm vi đo (0 đến 10) bar, cấp chính xác 2 "
    "thì chuẩn mẫu được sử dụng phải có đặc tính đo lường như thế nào?"
)

AP_KE = """QTKĐ 1.160 : 2021
ÁP KẾ CHUẨN HIỆN SỐ VÀ LÒ XO
QUY TRÌNH KIỂM ĐỊNH
# 1 Phạm vi áp dụng
Quy trình này áp dụng cho áp kế lò xo.
# 3 Phương tiện kiểm định
Khi tiến hành kiểm định phải sử dụng các phương tiện được quy định trong Bảng 2
| TT | Tên phương tiện kiểm định | Phạm vi đo | Sai số |
| --- | --- | --- | --- |
| 1 | Áp kế chuẩn | Phù hợp với AKKĐ | - Trường hợp AKKĐ có độ chính xác 0,02 % thì ĐKĐBĐ của giá trị áp suất chuẩn ≤ 1/3 sai số cho phép của AKKĐ; / - Trường hợp AKKĐ có độ chính xác > 0,02 % thì ĐKĐBĐ của giá trị áp suất chuẩn ≤ 1/4 sai số cho phép của AKKĐ. |
| 2 | Nhiệt kế | (18 đến 28) °C | Sai số cho phép: ± 0,2 °C |
# 4 Điều kiện kiểm định
Nhiệt độ môi trường: (20 ± 2) °C.
"""

DLVN = """ÁP KẾ KIỂU LÒ XO
QUY TRÌNH KIỂM ĐỊNH
# 3 Phương tiện kiểm định
| 1 | Áp kế chuẩn | (0 đến 6) bar | Sai số nhỏ hơn hoặc bằng 1/4 sai số cho phép của áp kế cần kiểm định |
| 2 | Áp kế chuẩn | (0 đến 60) bar | Sai số nhỏ hơn hoặc bằng 1/4 sai số cho phép của áp kế cần kiểm định |
| 3 | Áp kế píttông | (0 đến 600) bar | Sai số nhỏ hơn hoặc bằng 1/4 sai số cho phép của áp kế cần kiểm định |
"""

HAI_TY_SO = """QTKĐ 9.001 : 2020
ÁP KẾ
QUY TRÌNH KIỂM ĐỊNH
# 3 Phương tiện kiểm định
| 1 | Áp kế chuẩn | Phù hợp | Sai số không lớn hơn 1/3 sai số cho phép của áp kế cần kiểm |
| 2 | Áp kế píttông | Phù hợp | Sai số không lớn hơn 1/5 sai số cho phép của áp kế cần kiểm |
"""


@pytest.fixture
def docs(tmp_path, settings_override, monkeypatch):
    files = {"AP_KE": AP_KE, "HAI": HAI_TY_SO, "ĐLVN_08-2011_Áp_kế_kiểu_lò_xo_2": DLVN}
    for stem, text in files.items():
        (tmp_path / f"{stem}.md").write_text(text, encoding="utf-8")
    settings_override({"paths.markdown_dir": str(tmp_path)})
    by_code: dict[str, set[str]] = {}
    routes: dict[str, frozenset[str]] = {}

    def docs_for_code(code: CatalogCode, title=None):
        return tuple(
            standard_requirement.registry_match.DocLink(stem, code.key)
            for stem in sorted(by_code.get(code.key, ()))
        )

    monkeypatch.setattr(standard_requirement.registry_match, "docs_for_code", docs_for_code)
    monkeypatch.setattr(standard_requirement.registry_match, "procedure_for", lambda code: None)
    monkeypatch.setattr(
        standard_requirement.router, "route_files", lambda q: routes.get(q, frozenset())
    )
    return by_code, routes


def test_ratio_from_the_named_document_gives_the_standard_limit(docs):
    by_code, _ = docs
    by_code["ĐLVN 08:2011"] = {"AP_KE"}

    answer = standard_requirement.try_answer(QUESTION)

    assert answer is not None
    assert "(0 đến 10) bar" in answer.text
    assert "(10 − 0) × 2 / 100 = **0,2 bar**" in answer.text
    # Độ chính xác 2 % > 0,02 %: chọn vế 1/4, không phải 1/3.
    assert "**1/4**" in answer.text
    assert "1/4 × 0,2 bar = **0,05 bar**" in answer.text
    assert "1/3 × 0,2" not in answer.text
    assert "[1]" in answer.text
    assert answer.hits[0]["payload"]["file_stem"] == "AP_KE"
    assert "> 0,02 %" in answer.hits[0]["payload"]["text"]


def test_named_document_missing_from_store_gives_rules_without_inventing_the_ratio(docs):
    answer = standard_requirement.try_answer(QUESTION)

    assert answer is not None
    assert "(0 đến 10) bar" in answer.text
    assert "**0,2 bar**" in answer.text
    assert "kho chưa có văn bản ĐLVN 08:2011" in answer.text
    assert "0,05" not in answer.text
    assert answer.hits == []


def test_document_routed_by_number_when_no_catalog_link(docs):
    _, routes = docs
    question = QUESTION.replace("ĐLVN 08:2011", "QTKĐ 1.160:2021")
    routes["QTKĐ 1.160:2021"] = frozenset({"AP_KE"})

    answer = standard_requirement.try_answer(question)

    assert answer is not None
    assert "**0,05 bar**" in answer.text


def test_conflicting_ratios_are_listed_without_a_number(docs):
    by_code, _ = docs
    by_code["QTKĐ 9.001:2020"] = {"HAI"}
    question = QUESTION.replace("ĐLVN 08:2011", "QTKĐ 9.001:2020")

    answer = standard_requirement.try_answer(question)

    assert answer is not None
    assert "1/3" in answer.text and "1/5" in answer.text
    assert "**0,2 bar**" in answer.text
    assert "0,0666" not in answer.text and "0,04 bar**" not in answer.text


@pytest.mark.parametrize(
    "question",
    [
        "Phương tiện kiểm định áp kế lò xo theo QTKĐ 1.160 gồm những gì?",
        # Thiếu cấp chính xác: không tính được sai số cho phép của thiết bị cần kiểm.
        "Để kiểm định áp kế lò xo phạm vi đo (0 đến 10) bar thì chuẩn mẫu phải có đặc tính thế nào?",
        "Áp kế lò xo phạm vi đo (0 đến 10) bar, cấp chính xác 2 có sai số cho phép bao nhiêu?",
    ],
)
def test_other_questions_fall_through(docs, question):
    assert standard_requirement.try_answer(question) is None


def test_range_without_parentheses_and_decimal_class(docs):
    by_code, _ = docs
    by_code["ĐLVN 08:2011"] = {"AP_KE"}
    question = (
        "Theo ĐLVN 08:2011, kiểm định áp kế từ 0 đến 2,5 MPa cấp chính xác 1,6 thì chuẩn cần có "
        "đặc tính đo lường gì?"
    )

    answer = standard_requirement.try_answer(question)

    assert answer is not None
    assert "(2,5 − 0) × 1,6 / 100 = **0,04 MPa**" in answer.text
    assert "1/4 × 0,04 MPa = **0,01 MPa**" in answer.text


def test_same_requirement_in_several_rows_is_quoted_once_under_the_asked_code(docs):
    # Máy thật: ĐLVN 08:2011 ghi cùng câu 1/4 ở 4 dòng Bảng 2; tên tệp không phải tên gọi của văn bản.
    by_code, _ = docs
    by_code["ĐLVN 08:2011"] = {"ĐLVN_08-2011_Áp_kế_kiểu_lò_xo_2"}

    answer = standard_requirement.try_answer(QUESTION)

    assert answer is not None
    assert answer.text.count("> Sai số nhỏ hơn hoặc bằng 1/4") == 1
    assert len(answer.hits) == 1
    assert "của ĐLVN 08:2011: **1/4**" in answer.text
    assert "Áp_kế" not in answer.text
    assert "1/4 × 0,2 bar = **0,05 bar**" in answer.text
