"""Ý bắt buộc: câu trả lời thiếu cụm có trong nguồn thì nối nguyên văn câu của nguồn (kế hoạch Task 1.3)."""

import pytest

from core.settings_loader import get_settings
from llm.required_points import missing

pytestmark = pytest.mark.unit

MARKS = (
    "- Trên van an toàn phải có đầy đủ ký hiêu, mã hiệu quy định môi trường sử dụng, áp suất chỉnh đặt,"
    " phải có chỗ niêm phong; đối với van định kỳ phải còn nguyên kẹp chì."
)
PASS = (
    "Nếu đạt thì dán Tem kiểm định; ghi kết luận và đóng dấu nghiệp vụ vào lý lịch phương tiện đo;"
)
FAIL = "Nếu không đạt thì cấp Biên bản kiểm định; ghi kết luận vào lý lịch phương tiện đo; xóa bỏ Tem cũ."
SOURCES = [
    ("6 Tiến hành kiểm định > 6.1 Kiểm tra bên ngoài", MARKS),
    ("7 Xử lý chung", f"{PASS}\n\n{FAIL}"),
]


def run(question, answer, sources=SOURCES):
    return missing(question, answer, sources, get_settings().llm.required_points)


def test_missing_seal_position_is_quoted_from_the_cited_source():
    got = run("Van an toàn phải có ký hiệu, mã hiệu gì?", "Môi trường, áp suất [1].")
    assert got == [(MARKS.removeprefix("- "), 1)]


def test_failed_verification_quotes_the_not_passed_sentence_only():
    got = run("Không đạt thì lập biên bản gì, tem cũ xử lý thế nào?", "Cấp biên bản, xóa tem [2].")
    assert got == [(FAIL, 2)]


@pytest.mark.parametrize(
    "question,answer",
    [
        ("Van an toàn phải có ký hiệu gì?", "Ký hiệu và phải có chỗ niêm phong [1]."),
        ("Chu kỳ kiểm định là bao lâu?", "12 tháng [1]."),
        # câu trả lời chỉ trích nguồn 2: không lấy ý của nguồn 1 (có thể là tài liệu khác)
        ("Van an toàn phải có ký hiệu gì?", "Môi trường sử dụng [2]."),
    ],
)
def test_nothing_is_added(question, answer):
    assert run(question, answer) == []
