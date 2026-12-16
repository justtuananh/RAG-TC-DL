"""Xóa metadata cá nhân trong docx/xlsx mà không đổi nội dung tài liệu.

Chỉ sửa ``docProps/core.xml``, ``docProps/app.xml`` và ``docProps/custom.xml``
bên trong gói ZIP; mọi tệp khác (document.xml, media, OLE công thức...) được
chép nguyên byte. Mặc định xử lý các tệp .docx/.xlsx đang được git track.

    python scripts/strip_office_metadata.py            # sửa tại chỗ
    python scripts/strip_office_metadata.py --check    # chỉ kiểm, mã lỗi 1 nếu còn
    python scripts/strip_office_metadata.py path1.docx path2.xlsx
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

_OFFICE_SUFFIXES = (".docx", ".xlsx")

# Trường trong core.xml / app.xml có thể mang tên người, email, công ty.
_CORE_CLEAR = (
    "dc:creator",
    "cp:lastModifiedBy",
    "dc:description",
    "dc:subject",
    "cp:keywords",
    "cp:category",
    "cp:contentStatus",
)
_APP_CLEAR = ("Company", "Manager")


def _clear_element(xml: str, tag: str) -> str:
    pattern = re.compile(rf"(<{re.escape(tag)}\b[^>]*>).*?(</{re.escape(tag)}>)", re.DOTALL)
    return pattern.sub(r"\1\2", xml)


def _clear_custom(xml: str) -> str:
    xml = re.sub(r"<property\b[^>]*/>", "", xml, flags=re.DOTALL)
    return re.sub(r"<property\b[^>]*>.*?</property>", "", xml, flags=re.DOTALL)


def _clean_part(name: str, raw: bytes) -> bytes:
    xml = raw.decode("utf-8")
    if name == "docProps/core.xml":
        for tag in _CORE_CLEAR:
            xml = _clear_element(xml, tag)
    elif name == "docProps/app.xml":
        for tag in _APP_CLEAR:
            xml = _clear_element(xml, tag)
    elif name == "docProps/custom.xml":
        xml = _clear_custom(xml)
    else:
        return raw
    ElementTree.fromstring(xml)  # vẫn phải là XML hợp lệ
    return xml.encode("utf-8")


def strip_file(path: Path) -> bool:
    """Bỏ metadata cá nhân của một tệp; trả True nếu tệp có thay đổi."""
    with zipfile.ZipFile(path) as zin:
        updates: dict[str, bytes] = {}
        entries = zin.infolist()
        for info in entries:
            if info.filename.startswith("docProps/") and info.filename.endswith(".xml"):
                raw = zin.read(info.filename)
                cleaned = _clean_part(info.filename, raw)
                if cleaned != raw:
                    updates[info.filename] = cleaned
        if not updates:
            return False
        comment = zin.comment
        fd, tmp_name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        os.close(fd)
        try:
            with zipfile.ZipFile(tmp_name, "w") as zout:
                zout.comment = comment
                for info in entries:
                    data = updates.get(info.filename)
                    if data is None:
                        data = zin.read(info.filename)
                    zout.writestr(info, data)
            mode = path.stat().st_mode
            os.chmod(tmp_name, mode)
            os.replace(tmp_name, path)
        finally:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
    return True


def has_personal_metadata(path: Path) -> bool:
    """Kiểm tra còn trường cá nhân nào có giá trị không."""
    with zipfile.ZipFile(path) as zin:
        for info in zin.infolist():
            if not (info.filename.startswith("docProps/") and info.filename.endswith(".xml")):
                continue
            raw = zin.read(info.filename).decode("utf-8")
            if _clean_part(info.filename, raw.encode("utf-8")) != raw.encode("utf-8"):
                return True
            if info.filename == "docProps/custom.xml" and "<property" in raw:
                return True
    return False


def _tracked_office_files() -> list[Path]:
    raw = subprocess.check_output(["git", "ls-files", "-z"])
    return sorted(
        Path(p.decode()) for p in raw.split(b"\0") if p.decode().lower().endswith(_OFFICE_SUFFIXES)
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths", nargs="*", type=Path, help="tệp .docx/.xlsx (mặc định: git ls-files)"
    )
    parser.add_argument("--check", action="store_true", help="chỉ kiểm tra, không sửa")
    args = parser.parse_args(argv)

    files = args.paths or _tracked_office_files()
    files = [p for p in files if p.suffix.lower() in _OFFICE_SUFFIXES]
    if args.check:
        dirty = [str(p) for p in files if has_personal_metadata(p)]
        for name in dirty:
            print(name)
        if dirty:
            print(f"{len(dirty)} tệp còn metadata cá nhân", file=sys.stderr)
        return 1 if dirty else 0

    changed = 0
    for path in files:
        if strip_file(path):
            changed += 1
    print(f"Đã bỏ metadata cá nhân: {changed}/{len(files)} tệp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
