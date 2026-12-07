"""Chọn chuẩn mẫu trong danh mục 877 để kiểm định / hiệu chuẩn một thiết bị - query.registry_answer.

Chuẩn dùng được phải (1) cùng lĩnh vực và có phạm vi đo phủ giá trị của thiết bị cần kiểm, (2) có sai số
nhỏ hơn hoặc bằng 1/N sai số cho phép của thiết bị đó (N theo bảng phương tiện kiểm định của quy trình).
"""

import pytest

from knowledge.catalog_units import parse_ranges
from knowledge.registry import CapabilityEntry, RegistryData, StandardEntry
from query import registry_answer
from retrieval import registry_match


def _capability(row: int, name: str, field: str, params: str) -> CapabilityEntry:
    return CapabilityEntry(
        id=row,
        source_file="NĂNG LỰC KIỂM ĐỊNH.docx",
        row=row,
        kind="kiem_dinh",
        name=name,
        field=field,
        params_raw=params,
        procedures_raw="",
        codes=(),
        ranges=tuple(parse_ranges(params)),
    )


def _standard(row: int, name: str, model: str, characteristics: str, field: str) -> StandardEntry:
    return StandardEntry(
        id=row,
        source_file="DANH MỤC CHUẨN MẪU.docx",
        row=row,
        name=name,
        model=model,
        serial=str(1000 + row),
        characteristics_raw=characteristics,
        interval_raw="1 năm",
        interval_months=12,
        field=field,
        ranges=tuple(parse_ranges(characteristics)),
    )


_DATA = RegistryData(
    capabilities=(
        _capability(1, "Bàn tạo áp", "Áp suất", "Dải đo: Từ 0 MPa đến 140 MPa"),
        _capability(2, "Van an toàn", "Áp suất", "Dải đo: Từ 0 MPa đến 140 MPa; CCX: Đến 0,5"),
        _capability(3, "Nhiệt kế thủy tinh chất lỏng", "Nhiệt độ", "Dải đo: Từ - 80 °C đến 110 °C"),
        _capability(4, "Áp kế píttông", "Áp suất", "Dải đo: Từ 0 MPa đến 500 MPa; CCX: Đến 0,01"),
    ),
    standards=(
        _standard(
            1,
            "Áp kế pittông",
            "Fluke 7302",
            "Phạm vi đo: (0,2 đến 5 000) bar; U: 0,0025 %",
            "Áp suất",
        ),
        _standard(
            2,
            "Áp kế hiện số chuẩn",
            "681",
            "Phạm vi đo: (0 đến 1 400) bar; cấp chính xác: 0,05",
            "Áp suất",
        ),
        _standard(
            3, "Áp kế lò xo chuẩn", "MO-1226", "Dải đo: (0 đến 98) bar; CCX: 0,25", "Áp suất"
        ),
        _standard(
            4,
            "Bàn tạo áp suất (Nga)",
            "MBΠ-M",
            "Phạm vi làm việc đến 600 bar; độ tụt áp ≤ : 5 %",
            "Áp suất",
        ),
        _standard(
            5,
            "Nhiệt kế thuỷ ngân chuẩn (TQ)",
            "MC",
            "Phạm vi đo: (-30 đến 300) °C; Δ: 0,1 °C",
            "Nhiệt độ",
        ),
    ),
)


@pytest.fixture(autouse=True)
def _catalog(monkeypatch):
    snapshot = registry_match._Snapshot(data=_DATA, alts=registry_match._build_alts(_DATA))
    monkeypatch.setattr(registry_match, "_current", lambda: snapshot)
    monkeypatch.setattr(registry_answer, "_links", lambda entries: ([], []))  # kho không có văn bản


def _models(text: str) -> set[str]:
    """Model của các chuẩn được liệt kê ("- **tên model số …**"), không tính dòng "Không có dải chứa …"."""
    listed = [line for line in text.splitlines() if line.startswith("- **")]
    return {
        s.model for s in _DATA.standards if any(f"{s.name} {s.model}" in line for line in listed)
    }


def test_standards_that_cover_the_device_value_are_listed_not_the_device_itself():
    plan = registry_answer.plan(
        "Tôi cần kiểm định bàn tạo áp 1400 bar, trong danh mục chuẩn mẫu có áp kế chuẩn nào dùng được?"
    )

    assert plan is not None
    assert _models(plan.text) == {"Fluke 7302", "681"}
    assert (
        "Không có dải chứa 1400 bar" in plan.text
    )  # bàn tạo áp (Nga), áp kế lò xo bị loại có ghi rõ
    assert "1/N" in plan.text  # điều kiện sai số vẫn phải đối chiếu


def test_standard_range_must_reach_the_set_pressure():
    plan = registry_answer.plan(
        "Kiểm định van an toàn chỉnh đặt 100 bar thì nên chọn chuẩn nào trong kho?"
    )

    assert plan is not None
    assert _models(plan.text) == {"Fluke 7302", "681"}  # áp kế lò xo 0-98 bar không tới 100 bar


def test_without_a_value_all_standards_of_the_device_field_are_candidates():
    plan = registry_answer.plan(
        "Kiểm định bàn tạo áp cần những phương tiện nào, đơn vị có chuẩn nào đáp ứng?"
    )

    assert plan is not None
    assert "MC" not in _models(plan.text)  # khác lĩnh vực
    assert {"Fluke 7302", "681", "MO-1226"} <= _models(plan.text)


def test_temperature_device_gets_temperature_standards():
    plan = registry_answer.plan(
        "Hiệu chuẩn nhiệt kế thủy tinh chất lỏng thì dùng chuẩn mẫu nào của đơn vị?"
    )

    assert plan is not None
    assert _models(plan.text) == {"MC"}


def test_working_range_equipment_is_not_a_measuring_standard():
    # Bàn tạo áp suất (Nga) chỉ có "phạm vi làm việc" (thiết bị tạo áp), không có phạm vi đo: không phải chuẩn đo.
    plan = registry_answer.plan(
        "Kiểm định van an toàn chỉnh đặt 100 bar thì nên chọn chuẩn nào trong kho?"
    )

    assert plan is not None
    assert "MBΠ-M" not in plan.text


def test_plain_listing_of_standards_is_not_a_selection():
    assert registry_answer._selection("Liệt kê các chuẩn mẫu lĩnh vực áp suất.") is None
    assert registry_answer._selection("Đơn vị có chuẩn mẫu nào đo được tới 1400 bar?") is None


def test_standard_type_named_after_the_word_standard_is_not_the_device_under_test():
    # K1-22: "áp kế chuẩn" đứng sau "chuẩn mẫu" là loại chuẩn được hỏi, không phải thiết bị cần kiểm
    selection = registry_answer._selection(
        "Tôi cần kiểm định bàn tạo áp 1400 bar, trong danh mục chuẩn mẫu có áp kế chuẩn nào dùng được?"
    )

    assert selection is not None
    assert [registry_answer._entry_name(e) for e in selection.devices] == ["Bàn tạo áp"]


def test_selection_asks_the_documents_only_for_the_standard_requirement():
    # K1-24: LLM không thấy danh mục nên không được hỏi "danh mục có chuẩn nào"; chỉ hỏi yêu cầu chuẩn theo quy trình
    plan = registry_answer.plan(
        "Kiểm định van an toàn chỉnh đặt 100 bar thì nên chọn chuẩn nào trong kho?"
    )

    assert plan is not None
    assert "Van an toàn" in plan.document_question
    assert "1/N" in plan.document_question or "sai số" in plan.document_question
    assert "kho" not in plan.document_question
