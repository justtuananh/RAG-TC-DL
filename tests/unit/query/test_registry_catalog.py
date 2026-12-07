"""Danh mục 877 trả lời đúng thiết bị câu hỏi nêu, hoặc nhường cho tìm kiếm văn bản - query.registry_answer.

Các ca lấy từ bộ 68 câu của kiểm định viên (K2-01, K2-04, K2-08, K2-09, K2-20, K2-23).
"""

import pytest

from knowledge.catalog_codes import parse_codes
from knowledge.catalog_units import parse_ranges
from knowledge.registry import CapabilityEntry, ProcedureEntry, RegistryData
from query import registry_answer
from retrieval import registry_match


def _procedure(
    row: int, code: str, title: str, field: str, kind: str = "kiem_dinh"
) -> ProcedureEntry:
    return ProcedureEntry(
        id=row,
        source_file="DANH MỤC QUY TRÌNH.docx",
        row=row,
        code_raw=code,
        code=parse_codes(code)[0],
        title=title,
        issuer="Cục TC - ĐL - CL",
        field=field,
        kind=kind,
    )


def _capability(
    row: int, name: str, field: str, params: str, procedures: str, kind: str = "kiem_dinh"
):
    return CapabilityEntry(
        id=100 + row,
        source_file="NĂNG LỰC.docx",
        row=row,
        kind=kind,
        name=name,
        field=field,
        params_raw=params,
        procedures_raw=procedures,
        codes=tuple(parse_codes(procedures)),
        ranges=tuple(parse_ranges(params)),
    )


_DATA = RegistryData(
    procedures=(
        _procedure(
            1,
            "QTKĐ 1.159 : 2021",
            "Áp kế Pít tông có phạm vi đo (-1 đến 5000) bar - Quy trình kiểm định",
            "Phương tiện đo áp suất",
        ),
        _procedure(
            2,
            "ĐLVN 08 : 2011",
            "Áp kế, áp chân không kế, chân không kế kiểu lò xo - Quy trình kiểm định",
            "Phương tiện đo áp suất",
        ),
        _procedure(
            3,
            "23 QTKĐ 1.0016 : 2006",
            "Đồng hồ đo áp suất, đồng hồ đo nhiệt độ trên xe tăng - Quy trình kiểm định",
            "Phương tiện đo tốc độ vòng quay",
        ),
        _procedure(
            4,
            "QTKĐ 1.190 : 2023",
            "Thiết bị hiệu chuẩn áp suất kiểu DPI 610",
            "Phương tiện đo áp suất",
        ),
        _procedure(
            5,
            "QTKĐ 1.107 : 2018",
            "Phương tiện đo độ pH - Quy trình kiểm định",
            "Phương tiện đo hóa lý",
        ),
        _procedure(
            6,
            "QTKĐ 1.021 : 2014",
            "Bình chuẩn dung tích kim loại hạng II - Quy trình kiểm định",
            "Phương tiện đo dung tích, lưu lượng",
        ),
        _procedure(
            7,
            "QTHC 1.021:2020",
            "Thiết bị chuyển đổi nhiệt độ - QTHC",
            "Phương tiện đo nhiệt độ, độ ẩm",
            "hieu_chuan",
        ),
        _procedure(
            8,
            "QTHC 1.025:2009",
            "Thiết bị kiểm tra máy đo tốc độ vòng quay TĐ2-KT - QTHC",
            "Phương tiện đo tốc độ vòng quay",
            "hieu_chuan",
        ),
    ),
    capabilities=(
        _capability(
            1,
            "Áp kế píttông",
            "Áp suất",
            "Dải đo: Từ 0 MPa đến 500 MPa; CCX: Đến 0,01",
            "QTKĐ 1.159:2021",
        ),
        _capability(
            2,
            "Áp kế lò xo, chân không kế lò xo",
            "Áp suất",
            "Dải đo: Từ - 0,1 MPa đến 160 MPa",
            "ĐLVN 08:2011",
        ),
        _capability(
            3,
            "Thiết bị hiệu chuẩn áp suất",
            "Áp suất",
            "Dải đo: Từ 0 MPa đến 100 MPa",
            "QTKĐ 1.190:2023",
        ),
        _capability(
            4, "Thiết bị đo độ pH", "Hóa lý", "Dải đo: Từ 0 pH đến 14 pH", "QTKĐ 1.107:2018"
        ),
        _capability(
            5,
            "Thiết bị đo độ pH",
            "Hóa lý",
            "Dải đo: Từ 0 pH đến 14 pH",
            "QTHC 1.026:2021",
            "hieu_chuan",
        ),
        _capability(
            6, "Thiết bị chuyển đổi nhiệt độ", "Nhiệt độ", "", "QTHC 1.021:2020", "hieu_chuan"
        ),
    ),
)


@pytest.fixture(autouse=True)
def _catalog(monkeypatch):
    snapshot = registry_match._Snapshot(data=_DATA, alts=registry_match._build_alts(_DATA))
    monkeypatch.setattr(registry_match, "_current", lambda: snapshot)
    # Kho không có văn bản nào: mọi mã của các dòng khớp là "chưa có văn bản", như khi chạy thật.
    monkeypatch.setattr(
        registry_answer,
        "_links",
        lambda entries: (
            [],
            list(dict.fromkeys(c.key for e in entries for c in registry_match.codes_of(e))),
        ),
    )


def _answer(question: str) -> str:
    plan = registry_answer.plan(question)
    assert plan is not None and plan.mode == "answer", plan
    return plan.text


def test_model_inside_a_procedure_title_names_that_procedure():
    # K2-08: "DPI 610" nằm giữa tên quy trình ("... kiểu DPI 610"), không phải đầu tên
    text = _answer("DPI 610 kiểm định theo quy trình nào, kho có văn bản chưa?")

    assert "QTKĐ 1.190" in text
    assert "QTKĐ 1.159" not in text


def test_colloquial_spring_gauge_name_finds_the_spring_gauge_procedure():
    # K2-01: "đồng hồ đo áp suất lò xo" là áp kế lò xo, không phải đồng hồ trên xe tăng
    text = _answer("Kiểm định đồng hồ đo áp suất lò xo theo quy trình nào?")

    assert "ĐLVN 08" in text
    assert "1.0016" not in text


def test_ph_meter_calibration_uses_the_ph_capability():
    # K2-04: máy đo pH hiệu chuẩn theo QTHC 1.026 (năng lực hiệu chuẩn), không liệt kê mọi QTHC
    text = _answer("Máy đo pH hiệu chuẩn theo quy trình nào?")

    assert "QTHC 1.026" in text
    assert "TĐ2-KT" not in text


@pytest.mark.parametrize(
    "question",
    [
        "Thiết bị đo độ dẫn điện kiểm định theo quy trình nào?",  # không có trong danh mục giả
        "Đơn vị có hiệu chuẩn được máy đo độ đục không?",
    ],
)
def test_unmatched_device_is_not_answered_with_a_whole_field_listing(question):
    # Câu nêu một thiết bị cụ thể mà danh mục không khớp: nhường cho tìm văn bản, không liệt kê cả lĩnh vực / trả "Có"
    assert registry_answer.plan(question) is None


def test_listing_without_a_device_still_browses():
    text = _answer("Đơn vị mình đang có những quy trình hiệu chuẩn nào?")

    assert "QTHC 1.021" in text and "QTHC 1.025" in text


def test_calibration_of_a_device_with_only_verification_capability_says_no():
    # K2-20: áp kế chỉ có năng lực kiểm định; không được trả "Có" kèm mọi năng lực hiệu chuẩn
    text = _answer("Đơn vị có hiệu chuẩn được áp kế không?")

    assert "không ghi năng lực hiệu chuẩn" in text
    assert not text.startswith("Có")
    assert "Thiết bị chuyển đổi nhiệt độ" not in text


def test_asking_both_verification_and_calibration_answers_each():
    # K2-23: kiểm định được (QTKĐ 1.190), hiệu chuẩn thì danh mục không ghi
    text = _answer("Đơn vị có kiểm định được DPI 610 không, hiệu chuẩn được không?")

    assert "Kiểm định: có" in text
    assert "Hiệu chuẩn: danh mục 877 không ghi" in text
    assert "QTKĐ 1.190" in text


def test_comparing_two_codes_shows_what_each_code_is():
    # K2-09: hai số 1.021 là hai quy trình khác hẳn nhau; kho chưa có văn bản vẫn nói được mỗi mã là gì
    text = _answer("QTKĐ 1.021 và QTHC 1.021 khác nhau thế nào?")

    assert "Bình chuẩn dung tích" in text
    assert "Thiết bị chuyển đổi nhiệt độ" in text


def test_followup_asking_calibration_of_a_verification_only_device_says_no():
    # K3-01: câu trước hỏi DPI 610 (chỉ có quy trình kiểm định); "còn hiệu chuẩn" không được tìm sâu rồi gọi là hiệu chuẩn
    plan = registry_answer.plan(
        "Còn quy trình hiệu chuẩn của thiết bị đó?", ["DPI 610 kiểm định theo quy trình nào?"]
    )

    assert plan is not None and plan.mode == "answer"
    assert "không ghi năng lực hiệu chuẩn" in plan.text
    assert "QTKĐ 1.190" in plan.text


def test_steps_for_a_missing_calibration_are_labelled_as_verification(monkeypatch):
    # K1-40: danh mục không có hiệu chuẩn áp kế pít tông; phần tìm sâu là các bước KIỂM ĐỊNH và phải nói rõ thế
    link = registry_match.DocLink(stem="QTKD_1.159", label="QTKĐ 1.159:2021")
    monkeypatch.setattr(registry_answer, "_links", lambda entries: ([link], []))

    plan = registry_answer.plan(
        "Hiệu chuẩn áp kế pít tông thì làm theo quy trình nào, các bước ra sao?"
    )

    assert plan is not None and plan.mode == "both"
    assert "quy trình kiểm định" in plan.text.split("\n")[-1]


def test_comparing_codes_with_documents_still_leads_with_what_each_code_is(monkeypatch):
    # K2-09 trên máy có văn bản QTKĐ 1.021: tìm sâu vẫn chạy, nhưng mở đầu bằng mỗi mã là quy trình gì
    link = registry_match.DocLink(stem="QTKD_1.021_2014", label="QTKĐ 1.021:2014")
    monkeypatch.setattr(registry_answer, "_links", lambda entries: ([link], []))

    plan = registry_answer.plan("QTKĐ 1.021 và QTHC 1.021 khác nhau thế nào?")

    assert plan is not None and plan.mode == "both"
    assert "Bình chuẩn dung tích" in plan.text and "Thiết bị chuyển đổi nhiệt độ" in plan.text
