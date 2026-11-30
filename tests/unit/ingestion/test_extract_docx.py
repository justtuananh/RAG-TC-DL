"""Helpers OOXML — ingestion.extract_docx (thuần lxml, không Ruby/Docker).

_heading_level chỉ tin style heading rõ ràng (KHÓA bug QTKD_1.071: bullet/list-item
từng bị nhận nhầm là heading). _table_md dựng Markdown + escape '|'.
"""

import pytest
from lxml import etree

from ingestion.extract_docx import (
    _fix_degree_text,
    _heading_level,
    _load_styles,
    _local,
    _q,
    _table_md,
)

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _p(style):
    if style is None:
        return etree.fromstring(f'<w:p xmlns:w="{W}"><w:r><w:t>hi</w:t></w:r></w:p>')
    return etree.fromstring(f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="{style}"/></w:pPr></w:p>')


def test_heading_level_from_explicit_style():
    assert _heading_level(_p("heading1")) == 1
    assert _heading_level(_p("heading2")) == 2
    assert _heading_level(_p("Heading3")) == 3  # không phân biệt hoa thường


def test_heading_level_rejects_toc_and_title():
    assert _heading_level(_p("toc1")) is None
    assert _heading_level(_p("title")) is None
    assert _heading_level(_p("tieude")) is None


def test_heading_level_none_without_pstyle():
    assert _heading_level(_p(None)) is None


def test_heading_level_localized_name():
    """K13: style có ``w:name`` là "heading N" vẫn là heading dù styleId khác."""
    assert _heading_level(_p("TieuDeMuc1"), {"TieuDeMuc1": ("heading 1", "Normal")}) == 1


def test_heading_level_follows_based_on_chain():
    """K13: đi theo chuỗi ``basedOn`` để lấy cấp của style heading gốc."""
    styles = {"MucCon2": ("Muc con 2", "TieuDeMuc1"), "TieuDeMuc1": ("heading 2", "Normal")}
    assert _heading_level(_p("MucCon2"), styles) == 2


def test_heading_level_excludes_toc_even_when_based_on_heading():
    """K13: style TOC (styleId/tên bắt đầu ``toc``) không thành heading."""
    styles = {"TOCHeading": ("TOC Heading", "Heading1"), "Heading1": ("heading 1", "Normal")}
    assert _heading_level(_p("TOCHeading"), styles) is None


def test_heading_level_unresolved_style_is_none():
    styles = {"Khach": ("Khach hang", "Normal")}
    assert _heading_level(_p("Khach"), styles) is None


def test_load_styles_reads_name_and_based_on(tmp_path):
    """K13: ``_load_styles`` đọc ``w:name``/``w:basedOn`` của style đoạn văn."""
    import zipfile

    styles_xml = (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<w:styles xmlns:w="{W}">'
        '<w:style w:type="paragraph" w:styleId="TieuDeMuc1">'
        '<w:name w:val="heading 1"/><w:basedOn w:val="Normal"/>'
        "</w:style>"
        '<w:style w:type="character" w:styleId="Heading1Char">'
        '<w:name w:val="Heading 1 Char"/>'
        "</w:style>"
        "</w:styles>"
    )
    path = tmp_path / "styles.docx"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/styles.xml", styles_xml)
    with zipfile.ZipFile(path) as archive:
        styles = _load_styles(archive)

    assert styles["TieuDeMuc1"] == ("heading 1", "Normal")
    assert "Heading1Char" not in styles  # chỉ style đoạn văn


def test_q_expands_and_local_strips():
    assert _q("w:t") == f"{{{W}}}t"
    assert _local(f"{{{W}}}t") == "t"
    assert _local("plain") == "plain"


def test_table_md_basic_grid():
    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}">'
        "<w:tr><w:tc><w:p><w:r><w:t>A</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>B</w:t></w:r></w:p></w:tc></w:tr>"
        "<w:tr><w:tc><w:p><w:r><w:t>C</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>D</w:t></w:r></w:p></w:tc></w:tr>"
        "</w:tbl>"
    )
    lines = _table_md(tbl, {}, [], [], [0]).split("\n")
    assert lines[0] == "| A | B |"
    assert lines[1] == "| --- | --- |"
    assert lines[2] == "| C | D |"


def test_table_md_escapes_pipe():
    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}">'
        "<w:tr><w:tc><w:p><w:r><w:t>a|b</w:t></w:r></w:p></w:tc></w:tr>"
        "</w:tbl>"
    )
    assert "a\\|b" in _table_md(tbl, {}, [], [], [0])


# ── Guard: body giả dạng heading ──────────────────────────────────────────────

from ingestion.extract_docx import _is_body_masquerading_as_heading  # noqa: E402


def test_guard_demotes_sentence_heading():
    # Chuỗi THẬT từ QTKD_1.071: câu tiêu chí bị style Heading1 trong .docx,
    # hoisted khỏi mục 5.3 → fact ±0,1 % không còn trong parent 5.3.
    assert _is_body_masquerading_as_heading(
        "Sai số tương đối của H3000 không được vượt quá ± 0,1 %."
    )


def test_guard_demotes_figure_caption():
    assert _is_body_masquerading_as_heading("Hình 1. Sơ đồ kết nối AKC và H3000 cần kiểm định")
    assert _is_body_masquerading_as_heading("Bảng 3 - Số loạt đo, số lượng điểm đo")


def test_guard_demotes_bullets_and_long_sentences():
    assert _is_body_masquerading_as_heading("- Nhiệt độ môi trường: (23 ± 5) oC;")
    assert _is_body_masquerading_as_heading(
        "Sau khi đã tiến hành các bước kiểm tra tại 5.2, tạo áp suất tới áp suất "
        "giới hạn và chịu tải 15 min. Độ tụt áp suất phải đạt yêu cầu"
    )


def test_guard_keeps_real_headings():
    for h in [
        "1 Phạm vi áp dụng",
        "6.2.3 Kiểm tra thời gian quay tự do của píttông",
        "Phụ lục A",
        "(Quy định)",
        "Mẫu biên bản kiểm định (không đạt cấp cho đơn vị)",
        "Đánh giá độ không đảm bảo đo",
        "Áp kế pít tông kiểu H3000-SP-70/700",
    ]:
        assert not _is_body_masquerading_as_heading(h), h


def test_table_md_k07_honors_gridspan_and_vmerge():
    """K07: ô gridSpan chiếm N cột (văn bản ở cột đầu, N-1 cột rỗng); ô vMerge
    tiếp nối để trống, giữ đúng vị trí cột cho bảng Markdown."""
    xml = (
        f'<w:tbl xmlns:w="{W}">'
        "<w:tr>"
        '<w:tc><w:tcPr><w:gridSpan w:val="3"/></w:tcPr>'
        "<w:p><w:r><w:t>Áp suất</w:t></w:r></w:p></w:tc>"
        '<w:tc><w:tcPr><w:vMerge w:val="restart"/></w:tcPr>'
        "<w:p><w:r><w:t>Ghi chú</w:t></w:r></w:p></w:tc>"
        "</w:tr>"
        "<w:tr>"
        "<w:tc><w:p><w:r><w:t>Mở</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>Đóng</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>Độ chênh</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:tcPr><w:vMerge/></w:tcPr>"
        "<w:p><w:r><w:t>bị bỏ</w:t></w:r></w:p></w:tc>"
        "</w:tr>"
        "</w:tbl>"
    )
    md = _table_md(etree.fromstring(xml), {}, [], [], [0])
    lines = md.split("\n")
    assert lines[0] == "| Áp suất |  |  | Ghi chú |"
    assert lines[2] == "| Mở | Đóng | Độ chênh |  |"


def test_table_md_keeps_paragraph_boundary_inside_cell():
    """Ô nhiều đoạn (Biểu 7: tên + năm sinh; Biểu 1: nhiều mã quy trình) không được
    dính chữ ("Nguyễn Đăng Vinh1970", "2001QTKĐ 1.019")."""
    tbl = etree.fromstring(
        f'<w:tbl xmlns:w="{W}">'
        "<w:tr><w:tc><w:p><w:r><w:t>Nguyễn Đăng Vinh</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>1970</w:t></w:r></w:p><w:p/></w:tc>"
        "<w:tc><w:p><w:r><w:t>23 QTKĐ 1.039 : 2001</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>QTKĐ 1.019 : 2014</w:t></w:r></w:p></w:tc></w:tr>"
        "</w:tbl>"
    )
    first = _table_md(tbl, {}, [], [], [0]).split("\n")[0]
    assert first == "| Nguyễn Đăng Vinh / 1970 | 23 QTKĐ 1.039 : 2001 / QTKĐ 1.019 : 2014 |"


def test_doluong_font_glyph_becomes_less_or_equal():
    """Font đo lường "Doluong" vẽ ký tự "Û" thành "≤" (QTKĐ 1.071, 1.159, 1.160: "Độ ẩm
    tương đối: ≤ 80 %", "0,1 < P ≤ 6"); đọc chữ thô thì văn bản ra "Û 80 %"."""
    from ingestion.extract_docx import _inline

    p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:r><w:t xml:space="preserve">Độ ẩm tương đối: </w:t></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="Doluong" w:hAnsi="Doluong"/></w:rPr><w:t>Û</w:t></w:r>'
        "<w:r><w:t xml:space=\"preserve\"> 80 % Û</w:t></w:r></w:p>"
    )
    # "Û" ngoài font Doluong (chữ Việt / tên riêng) giữ nguyên.
    assert _inline(p, {}, [], [], counter=[0]) == "Độ ẩm tương đối: ≤ 80 % Û"


def test_superscript_o_before_c_becomes_degree_sign():
    """Ký hiệu độ trong QTKĐ 1.017 là chữ "o" chỉ số trên + "C" (vertAlign=superscript); đọc chữ thô
    ra "oC" thay vì "°C". Chữ "o" thường và "o" chỉ số trên không đứng trước C/F giữ nguyên."""
    from ingestion.extract_docx import _inline

    p = etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:r><w:t xml:space="preserve">Đến 2 000 </w:t></w:r>'
        '<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>o</w:t></w:r>'
        "<w:r><w:t>C</w:t></w:r>"
        '<w:r><w:t xml:space="preserve"> và </w:t></w:r>'
        '<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>o</w:t></w:r>'
        "<w:r><w:t>F</w:t></w:r>"
        '<w:r><w:t xml:space="preserve"> ; o</w:t></w:r>'
        '<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>2</w:t></w:r></w:p>'
    )
    assert _inline(p, {}, [], [], counter=[0]) == "Đến 2 000 °C và °F ; o2"


def _p_outline(level: int, text: str, style: str = "ColorfulList-Accent11"):
    return etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:pStyle w:val="{style}"/><w:outlineLvl w:val="{level}"/>'
        f"</w:pPr><w:r><w:t>{text}</w:t></w:r></w:p>"
    )


def test_numbered_paragraph_with_direct_outline_level_is_a_heading():
    """QTKĐ 1.159: "6.3.2 Xác định diện tích hiệu dụng" dùng style danh sách + outlineLvl 2
    (Word đưa vào mục lục như Heading 3). Bỏ qua nó thì cả mục 6.3.2 (công thức diện tích
    hiệu dụng (10)) bị gộp vào 6.3.1 và không truy hồi được."""
    assert _heading_level(_p_outline(2, "6.3.2 Xác định diện tích hiệu dụng"), {}) == 3


def test_direct_outline_level_without_matching_section_number_is_not_a_heading():
    """Khóa bug QTKD_1.071: dòng gạch đầu dòng / chữ thường có outlineLvl vẫn là body."""
    assert _heading_level(_p_outline(2, "- Kiểm tra độ kín của hệ thống"), {}) is None
    assert _heading_level(_p_outline(2, "Áp kế píttông chuẩn"), {}) is None
    assert _heading_level(_p_outline(2, "6.3 Kiểm tra đo lường"), {}) is None  # sai độ sâu


def test_omml_mean_overline_is_not_a_hat():
    from ingestion.omml import M, omml_to_latex

    node = etree.fromstring(
        f'<m:oMath xmlns:m="{M}"><m:acc><m:accPr><m:chr m:val="̅"/></m:accPr><m:e><m:r><m:t>x</m:t></m:r></m:e></m:acc></m:oMath>'
    )
    assert omml_to_latex(node) == r'\overline{x}'


def test_omml_braces_are_valid_latex_delimiters():
    from ingestion.omml import M, omml_to_latex

    node = etree.fromstring(
        f'<m:oMath xmlns:m="{M}"><m:d><m:dPr><m:begChr m:val="{{"/><m:endChr m:val="}}"/></m:dPr><m:e><m:r><m:t>x</m:t></m:r></m:e></m:d></m:oMath>'
    )
    assert omml_to_latex(node) == r'\left\{ x \right\}'


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Phạm vi đo từ 35 oC đến 42 oC.", "Phạm vi đo từ 35 °C đến 42 °C."),
        ("| Loại | (20300) oC .(10-6C-1) |", "| Loại | (20300) °C .(10-6C-1) |"),
        ("Đo 2 oFx không đổi", "Đo 2 oFx không đổi"),
        ("Đơn vị tính: oC | L | oC", "Đơn vị tính: °C | L | °C"),
        ("Mục ngoC không đổi", "Mục ngoC không đổi"),
    ],
)
def test_plain_o_after_number_before_c_or_f_becomes_degree_sign(text, expected):
    assert _fix_degree_text(text) == expected


def _docx_with_paragraphs(tmp_path, paragraphs):
    """.docx tối thiểu: đoạn thường (không style heading); "$x$" là một công thức OMML ``x``."""
    import zipfile

    m = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    body = []
    for text in paragraphs:
        if text.startswith("$"):
            run = f'<m:oMath><m:r><m:t>{text.strip("$")}</m:t></m:r></m:oMath>'
        else:
            run = f"<w:r><w:t>{text}</w:t></w:r>"
        body.append(f"<w:p>{run}</w:p>")
    xml = f'<w:document xmlns:w="{W}" xmlns:m="{m}"><w:body>{"".join(body)}</w:body></w:document>'
    path = tmp_path / "t.docx"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", xml)
    return str(path)


def test_formula_section_from_numbered_paragraphs_without_heading_styles(tmp_path):
    """Tài liệu đánh số mục bằng đoạn thường (T01–T10): công thức thuộc "2. Công thức", không phải "(root)"."""
    from ingestion.extract_docx import extract_docx

    path = _docx_with_paragraphs(
        tmp_path,
        ["TIÊU ĐỀ", "$a=b$", "1. Khái niệm", "Nội dung", "2. Công thức", "$y=a+b$", "3. Tham số"],
    )
    sections = [f.section for f in extract_docx(path).formulas]
    assert sections == ["(root)", "2. Công thức"]


def test_only_equation_ole_objects_are_formulas(tmp_path):
    """Ảnh Paintbrush nhúng dạng OLE (QTKĐ 1.141 phụ lục A) không phải công thức; Equation.3 / DSMT4 là."""
    import zipfile

    from ingestion.extract_docx import extract_docx

    o = "urn:schemas-microsoft-com:office:office"
    r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

    def obj(prog_id):
        return f'<w:p><w:r><w:object><o:OLEObject ProgID="{prog_id}" r:id="rId1"/></w:object></w:r></w:p>'

    xml = (
        f'<w:document xmlns:w="{W}" xmlns:o="{o}" xmlns:r="{r}"><w:body>'
        + obj("Equation.3")
        + obj("PBrush")
        + obj("Equation.DSMT4")
        + "</w:body></w:document>"
    )
    path = tmp_path / "ole.docx"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", xml)
    res = extract_docx(str(path))
    assert [f.fid for f in res.formulas] == ["F001", "F002"]
    assert "⟦F003⟧" not in res.markdown
