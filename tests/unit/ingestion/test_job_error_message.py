"""Lỗi xử lý tài liệu hiển thị cho người dùng (test chức năng tính toán, KB5 UB03/UB04)."""

import zipfile

from ingestion.jobs import user_error_message


def test_broken_docx_is_explained_in_vietnamese():
    msg = user_error_message(zipfile.BadZipFile("File is not a zip file"))
    assert "hỏng" in msg and "zip" not in msg


def test_fake_pdf_does_not_leak_server_path():
    msg = user_error_message(
        RuntimeError("Failed to open file '/app/TC_DL/DOI_DUOI.pdf' as type pdf.")
    )
    assert "PDF" in msg and "/app" not in msg


def test_system_vietnamese_message_is_kept_without_paths():
    msg = user_error_message(ValueError("Không đọc được /app/TC_DL/a.docx"))
    assert msg == "Không đọc được a.docx"


def test_unknown_english_error_becomes_generic():
    msg = user_error_message(KeyError("word/document.xml"))
    assert msg.startswith("Xử lý tài liệu thất bại")
