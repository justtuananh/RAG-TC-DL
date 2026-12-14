"""Nạp bảng tri thức (JSON do scripts/kb_from_xlsx.py viết từ Sheet) vào PostgreSQL.

    python scripts/kb_import.py config/kb/QTKD_1.061.json [...]

Nhập lại giữ trạng thái duyệt của dòng không đổi; dòng đổi nội dung về chờ duyệt, dòng mới là nháp (cột
trạng thái của Sheet bị bỏ qua, duyệt trên trang quản trị). Kiểm tra lúc nạp (nguyên văn có trong tài liệu, số của câu mẫu, bảng tra liền) chạy khi chat đọc kho;
``python -m evaluation.kb_eval`` in các lỗi đó cùng kết quả câu kiểm thử.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from db import SessionLocal
from query import kb_store


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    session = SessionLocal()
    try:
        for name in argv[1:]:
            bundle = json.loads(Path(name).read_text(encoding="utf-8"))
            report = kb_store.import_bundle(session, bundle, actor="kb_import")
            print(
                f"{name}: thêm {report.added}, đổi {report.changed}, giữ {report.unchanged}, "
                f"gỡ {report.removed}"
            )
            print(
                f"{name}: {len(bundle['facts'])} dòng, {len(bundle.get('lookup', []))} ô bảng tra, "
                f"{len(bundle['aliases'])} cách hỏi, {len(bundle.get('tests', []))} câu kiểm thử"
            )
        session.commit()
    finally:
        session.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
