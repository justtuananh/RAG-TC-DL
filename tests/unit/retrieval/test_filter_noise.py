"""Lọc section template/boilerplate trước rerank - retrieval.hybrid_retriever.filter_noise."""

from retrieval.hybrid_retriever import filter_noise
from vectorstore.noise import NOISE_PATH_MARKERS as _NOISE_PATH_MARKERS


def _h(section_path):
    return {"payload": {"section_path": section_path}}


def test_removes_noise_sections():
    hits = [
        _h("6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường"),
        _h("Phụ lục A Mẫu biên bản kiểm định"),
        _h("Phụ lục B (Quy định)"),
    ]
    out = filter_noise(hits)
    assert [h["payload"]["section_path"] for h in out] == [
        "6 Tiến hành kiểm định > 6.3 Kiểm tra đo lường"
    ]


def test_removes_bare_appendix_paths():
    # 1.062/1.063: form mẫu nằm trong BODY của "# Phụ lục A/B" → path trần,
    # thoát marker chuỗi; predicate phải chặn (honeypot reranker, Q12/Q18/Q22).
    hits = [
        _h("Phụ lục A"),
        _h("Phụ lục B"),
        _h("4 Điều kiện và chuẩn bị kiểm định > 4.1 Điều kiện kiểm định"),
    ]
    out = filter_noise(hits)
    assert [h["payload"]["section_path"] for h in out] == [
        "4 Điều kiện và chuẩn bị kiểm định > 4.1 Điều kiện kiểm định"
    ]


def test_keeps_real_appendix_content():
    # Nội dung thật: tiêu đề riêng (1.160/1.190) hoặc mục lồng SÂU HƠN dưới phụ lục
    # - không được chặn oan.
    hits = [
        _h("Đánh giá độ không đảm bảo đo"),
        _h("Phụ lục D > D.1 Công thức tính"),
    ]
    assert filter_noise(hits) == hits


def test_keeps_all_clean():
    hits = [_h("1 Phạm vi áp dụng"), _h("2 Tài liệu viện dẫn")]
    assert filter_noise(hits) == hits


def test_missing_section_path_is_safe():
    assert filter_noise([{"payload": {}}]) == [{"payload": {}}]


def test_markers_cover_known_boilerplate():
    assert "Mẫu biên bản" in _NOISE_PATH_MARKERS
    assert "(Quy định)" in _NOISE_PATH_MARKERS


def test_keeps_appendix_with_real_content_but_still_drops_forms(tmp_path, settings_override):
    """Phụ lục C "Bình định mức - Yêu cầu chung" (Bảng C.1 sai số) là nội dung thật, không phải mẫu biểu."""
    (tmp_path / "DT.md").write_text(
        "# 1 Phạm vi áp dụng\nNội dung.\n"
        "# Phụ lục A\n(Quy định)\nMẫu biên bản kiểm định\n"
        "# Phụ lục C\n(Quy định)\nBình định mức – Yêu cầu chung\n| 100 | ±0,100 |\n",
        encoding="utf-8",
    )
    settings_override({"paths.markdown_dir": str(tmp_path)})
    hits = [
        {"payload": {"section_path": "Phụ lục A", "file_stem": "DT"}},
        {"payload": {"section_path": "Phụ lục C", "file_stem": "DT"}},
        {
            "payload": {"section_path": "Phụ lục C", "file_stem": "KHAC"}
        },  # không có hồ sơ: giữ quy tắc cũ
    ]
    assert [
        (h["payload"]["section_path"], h["payload"]["file_stem"]) for h in filter_noise(hits)
    ] == [("Phụ lục C", "DT")]
