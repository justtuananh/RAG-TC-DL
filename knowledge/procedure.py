"""Đọc đầu mục QTKĐ, suy luận loại thiết bị và sinh bản ghi ``procedure``.

Dùng bởi ``scripts/generate_procedures.py`` để sinh bản ghi ``procedure`` cho các
QTKĐ đang có, và bởi ``ingestion.jobs`` sau khi nhúng một tài liệu QTKĐ mới (để
router văn bản luôn có dòng ``procedure``). Các hàm thuần nhận text Markdown +
danh sách ứng viên; ``ensure_procedure`` là điểm ghi DB duy nhất ở đây.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from knowledge.reference import device_type_aliases, normalize_alias
from knowledge.seed_data import KNOWN_PROCEDURE_DEVICE_TYPES

# Dòng mã QTKĐ: "QTKĐ 1.061 : 2021" / "QTKD 1.062 :2021" (K11: nhận cả không dấu Đ),
# hoặc mã quy trình hiệu chuẩn "QTHC 1.024 : 2021".
_HEADER_RE = re.compile(
    r"(QTK[ĐD]|QTHC)\s*([0-9]+(?:\.[0-9]+)?)\s*[:\-]?\s*(\d{4})",
    re.IGNORECASE,
)
_STOP_RE = re.compile(r"^(QUY TRÌNH KIỂM ĐỊNH|HÀ NỘI|HỒ CHÍ MINH)\b", re.IGNORECASE)
# Mã của QTKĐ KHÁC: gạch đầu dòng / mục "[n]" của danh sách viện dẫn, câu "kiểm định theo QTKĐ ...".
# QTKĐ 1.141 không có dòng mã ở bìa nên mã đầu tiên trong tệp là "- QTKĐ 1.137 : 2020 ..." (viện dẫn).
_REFERENCE_RE = re.compile(
    r"^(?:[-–•*+]|\[\d+\])|(?:theo|xem|tham khảo)\s+QTK[ĐD]\s*\d", re.IGNORECASE
)
_STEM_RE = re.compile(r"QTKD[_\s]*([0-9.]+)[_\s]+(\d{4})[_\s]+(.+)$", re.IGNORECASE)

# QTHC và QTKĐ là hai dãy số riêng: QTHC 1.024 không phải phiên bản của QTKĐ 1.024.
# Số QTHC lưu kèm tiền tố ("QTHC 1.024") để cột ``procedure.number`` (unique) và
# luật "mỗi số một phiên bản" không trộn hai dãy; số QTKĐ giữ nguyên dạng "1.061".
QTHC_PREFIX = "QTHC "
_QTHC_SKIP_RE = re.compile(r"^QUY TRÌNH HIỆU CHUẨN\b", re.IGNORECASE)


# Câu đầu mục "Phạm vi áp dụng" của mọi QTKĐ/QTHC: "Quy trình này quy định quy trình kiểm định
# [ban đầu, định kỳ, ...] [đối với|các [loại]] <đối tượng> [(gọi chung ...)|có ...|loại ...|, ...]".
_SCOPE_RE = re.compile(
    r"Quy trình này quy định\s+(?:quy trình|phương pháp(?: và phương tiện)?)?\s*"
    r"(?:kiểm định|hiệu chuẩn)"
    r"(?:\s+(?:ban đầu|định kỳ|sau sửa chữa)|\s*,\s*(?:kiểm định|hiệu chuẩn)|\s+và\s+(?:kiểm định|hiệu chuẩn))*"
    r"\s+(?:đối với\s+)?(?:các loại\s+|các\s+)?"
    r"(?P<obj>.+?)(?=\s*\(|\s+có\s|\s+loại\s|\s*,|\s*\.|$)",
    re.IGNORECASE,
)
_APPENDIX_RE = re.compile(r"^#*\s*Phụ lục\b", re.IGNORECASE)


def scope_title(lines: list[str]) -> str:
    """Tên đối tượng rút từ câu phạm vi áp dụng; dùng khi tài liệu không có trang bìa
    (mã QTKĐ chỉ xuất hiện trong biểu mẫu ở phụ lục). Rỗng nếu không thấy câu phạm vi."""
    for line in lines:
        match = _SCOPE_RE.search(line)
        if match:
            obj = " ".join(match.group("obj").split()).strip(" -:")
            if 3 <= len(obj) <= 120:
                return obj[0].upper() + obj[1:]
    return ""


def is_qthc_number(number: str) -> bool:
    return (number or "").startswith(QTHC_PREFIX)


def bare_number(number: str) -> str:
    """Phần số "1.024" của một số procedure (bỏ tiền tố QTHC nếu có)."""
    return number[len(QTHC_PREFIX) :] if is_qthc_number(number) else number


def procedure_label(number: str) -> str:
    """Nhãn hiển thị: "QTHC 1.024" hoặc "QTKĐ 1.061"."""
    return number if is_qthc_number(number) else f"QTKĐ {number}"


@dataclass(frozen=True)
class ProcedureHeader:
    """Đầu mục một QTKĐ rút từ Markdown."""

    number: str
    year: int | None
    title: str
    edition: str | None = None


def parse_procedure_header(text: str) -> ProcedureHeader | None:
    """Rút số, năm và tiêu đề QTKĐ/QTHC từ Markdown; ``None`` nếu không thấy mã."""
    lines = [line.strip() for line in (text or "").splitlines()]
    number: str | None = None
    year: int | None = None
    index = -1
    for i, line in enumerate(lines):
        match = _HEADER_RE.search(line)
        if match and not _REFERENCE_RE.search(line):
            number, year = match.group(2), int(match.group(3))
            if match.group(1).upper() == "QTHC":
                number = QTHC_PREFIX + number
            index = i
            break
    if number is None:
        return None
    if is_qthc_number(number):
        # Mã QTHC chỉ có trong biên bản/giấy chứng nhận ở phụ lục; các dòng sau nó
        # là nội dung biểu mẫu. Tiêu đề là các dòng đầu tài liệu, trước mục đầu tiên.
        title = _leading_title(lines) or scope_title(lines)
        return ProcedureHeader(number=number, year=year, title=title)
    if any(_APPENDIX_RE.match(line) for line in lines[:index]):
        # Không có trang bìa: mã chỉ nằm trong biểu mẫu phụ lục, các dòng sau nó là nội dung
        # biểu mẫu chứ không phải tên đối tượng.
        return ProcedureHeader(number=number, year=year, title=scope_title(lines))

    title_lines: list[str] = []
    for line in lines[index + 1 :]:
        if not line:
            continue
        if _STOP_RE.match(line):
            break
        title_lines.append(line)
    title = " ".join(title_lines).strip()
    return ProcedureHeader(number=number, year=year, title=title)


def _leading_title(lines: list[str]) -> str:
    """Các dòng đầu tài liệu trước mục đầu tiên hoặc "Mục lục" (bỏ "Quy trình hiệu chuẩn")."""
    title_lines: list[str] = []
    for line in lines:
        if not line or _QTHC_SKIP_RE.match(line):
            continue
        if line.startswith("#") or line.casefold().startswith("mục lục"):
            break
        title_lines.append(line)
    return " ".join(title_lines).strip()


def parse_edition(stem: str) -> str | None:
    """Rút phần phiên bản sau năm từ file_stem, ví dụ ``ND_V2`` hay ``FINAL``."""
    match = _STEM_RE.search(stem or "")
    if not match:
        return None
    edition = match.group(3).strip(" _")
    return edition or None


def infer_device_type(title: str, candidates) -> str | None:
    """Khớp tiêu đề với tên/alias loại thiết bị, chọn khớp dài nhất.

    ``candidates`` là iterable ``(key, aliases)``; trả ``key`` khớp tốt nhất.
    Khớp dài nhất giúp ưu tiên alias đặc thù (``h3000``) hơn tên chung.
    """
    normalized_title = normalize_alias(title)
    best: str | None = None
    best_length = 0
    for key, aliases in candidates:
        for alias in aliases:
            normalized = normalize_alias(alias)
            if normalized and normalized in normalized_title and len(normalized) > best_length:
                best, best_length = key, len(normalized)
    return best


# Hai tiêu đề được coi là CÙNG đối tượng khi tỷ lệ từ chung (Jaccard) đạt ngưỡng này. Bản sửa đổi của
# một QTKĐ chỉ đổi phạm vi/cấp chính xác nên vẫn chung phần lớn từ; "Bàn tạo áp" và "Cột đo xăng dầu" gần như không chung.
_SUBJECT_MIN_OVERLAP = 0.3
_WORD_RE = re.compile(r"[a-z]{3,}")


def _subject_words(title: str | None) -> set[str]:
    folded = unicodedata.normalize("NFD", (title or "").lower().replace("đ", "d"))
    return set(_WORD_RE.findall("".join(c for c in folded if not unicodedata.combining(c))))


def same_subject(title_a: str | None, title_b: str | None) -> bool:
    """Hai tiêu đề QTKĐ có nói về cùng một loại thiết bị không.

    Thiếu tiêu đề thì coi là cùng đối tượng, giữ nguyên hành vi cũ (xét theo số và năm).
    """
    a, b = _subject_words(title_a), _subject_words(title_b)
    if not a or not b:
        return True
    return len(a & b) / len(a | b) >= _SUBJECT_MIN_OVERLAP


def newer_version_document_id(session, document, header: ProcedureHeader) -> str | None:
    """``document_id`` của phiên bản MỚI HƠN đang giữ số QTKĐ này, nếu có.

    Mỗi số QTKĐ chỉ có một dòng ``procedure`` trỏ tới phiên bản hiện hành. Tài
    liệu có năm ban hành nhỏ hơn năm của bản đang giữ là bản cũ; cùng năm hoặc
    thiếu năm thì bản xử lý sau thắng (phiên bản sửa đổi trong năm).
    Hai tài liệu trùng số nhưng khác thiết bị là hai quy trình riêng, không phải hai phiên bản.
    """
    from db.models import Procedure

    current = session.query(Procedure).filter(Procedure.number == header.number).one_or_none()
    if current is None or current.document_id in (None, document.id):
        return None
    if not same_subject(current.title, header.title):
        return None
    if current.year is not None and header.year is not None and current.year > header.year:
        return current.document_id
    return None


def ensure_procedure(session, document, text: str):
    """Tìm procedure của tài liệu; tạo mới từ đầu mục Markdown nếu chưa có.

    Giữ ``procedure.document_id`` để truy nguyên P1. Trả ``None`` nếu văn bản
    không có mã QTKĐ - khi đó router văn bản không ghim được file, nhưng tài liệu
    vẫn được nhúng bình thường - hoặc nếu tài liệu là phiên bản cũ hơn bản đang
    giữ số QTKĐ (dòng procedure giữ nguyên, trỏ bản mới).
    """
    from db.models import DeviceType, Procedure

    procedure = session.query(Procedure).filter(Procedure.document_id == document.id).one_or_none()
    if procedure is not None:
        return procedure

    header = parse_procedure_header(text)
    if header is None:
        return None
    if newer_version_document_id(session, document, header) is not None:
        return None

    procedure = session.query(Procedure).filter(Procedure.number == header.number).one_or_none()
    if (
        procedure is not None
        and procedure.document_id not in (None, document.id)
        and not same_subject(procedure.title, header.title)
    ):
        return (
            None  # trùng số với thiết bị khác: giữ nguyên chủ của dòng procedure, không giành lấy
        )
    if procedure is None:
        procedure = Procedure(number=header.number)
        session.add(procedure)
    procedure.year = header.year
    procedure.title = header.title
    procedure.document_id = document.id
    procedure.edition = parse_edition(document.file_stem)

    candidates = [
        (item.name_vi, device_type_aliases(item)) for item in session.query(DeviceType).all()
    ]
    device_type_name = infer_device_type(header.title, candidates)
    if device_type_name is None:
        device_type_name = KNOWN_PROCEDURE_DEVICE_TYPES.get(header.number)
    device_type = (
        session.query(DeviceType).filter(DeviceType.name_vi == device_type_name).one_or_none()
        if device_type_name
        else None
    )
    procedure.device_type_id = device_type.id if device_type is not None else None
    session.flush()
    return procedure
