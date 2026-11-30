from retrieval import doc_titles
from retrieval.context_builder import _source_header


def test_parse_title_multiline_until_procedure_marker():
    head = [
        "QTKĐ QUY TRÌNH KIỂM ĐỊNH",
        "",
        "QTKĐ 1.160 : 2021",
        "ÁP KẾ CHUẨN HIỆN SỐ VÀ LÒ XO",
        "CÓ PHẠM VI ĐO (-1 ĐẾN 5 000) bar,",
        "QUY TRÌNH KIỂM ĐỊNH",
        "Hà Nội",
    ]
    assert (
        doc_titles.parse_title(head)
        == "ÁP KẾ CHUẨN HIỆN SỐ VÀ LÒ XO CÓ PHẠM VI ĐO (-1 ĐẾN 5 000) bar,"
    )


def test_parse_title_without_code_line_is_empty():
    assert doc_titles.parse_title(["Mục lục", "1 Phạm vi áp dụng"]) == ""


def test_title_for_unknown_stem_is_empty():
    assert doc_titles.title_for("khong_ton_tai_xyz") == ""


def test_source_header_has_title_only_when_known(monkeypatch):
    monkeypatch.setattr(doc_titles, "title_for", lambda s: "THIẾT BỊ A" if s == "S1" else "")
    assert (
        _source_header(2, {"file_stem": "S1", "section_path": "5.1"})
        == "[2] Nguồn: S1 (THIẾT BỊ A) — 5.1\n---\n"
    )
    assert (
        _source_header(3, {"file_stem": "S2", "section_path": "5.1"})
        == "[3] Nguồn: S2 — 5.1\n---\n"
    )


def test_scope_title_when_document_has_no_cover_page():
    from knowledge.procedure import scope_title

    assert (
        scope_title(
            [
                "# Quy trình này quy định quy trình kiểm định ban đầu, kiểm định định kỳ "
                "các nhiệt kế chỉ thị kim có phạm vi đo - 80 oC đến 700 oC."
            ]
        )
        == "Nhiệt kế chỉ thị kim"
    )
    assert (
        scope_title(
            [
                "Quy trình này quy định quy trình kiểm định các loại Áp kế chuẩn hiện số và "
                "lò xo (gọi chung là Áp kế) có phạm vi đo"
            ]
        )
        == "Áp kế chuẩn hiện số và lò xo"
    )
    assert (
        scope_title(
            [
                "Quy trình này quy định quy trình hiệu chuẩn các thiết bị chuyển đổi nhiệt độ "
                "loại điện áp (transducer)"
            ]
        )
        == "Thiết bị chuyển đổi nhiệt độ"
    )
    assert scope_title(["Không có câu phạm vi."]) == ""


def test_source_header_names_the_document_by_its_code(monkeypatch):
    # LLM gọi tài liệu là "QTKĐ 1.071:2022" thay cho tên tệp "QTKD_1.071_2022_FINAL_2".
    monkeypatch.setattr(doc_titles, "title_for", lambda s: "ÁP KẾ PÍT TÔNG")
    monkeypatch.setattr(doc_titles, "code_for", lambda s: "QTKĐ 1.071:2022")
    assert (
        _source_header(1, {"file_stem": "S9", "section_path": "6 Xử lý chung"})
        == "[1] Nguồn: QTKĐ 1.071:2022 - ÁP KẾ PÍT TÔNG — 6 Xử lý chung\n---\n"
    )
