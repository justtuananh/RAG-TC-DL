"""Tên tài liệu (đối tượng của QTKĐ) rút từ khối tiêu đề đầu file markdown nguồn.

Định dạng chung của mọi QTKĐ: dòng ``QTKĐ <mã> : <năm>``, tiếp đó là tên đối tượng
(một hoặc nhiều dòng), kết thúc ở dòng ``QUY TRÌNH KIỂM ĐỊNH``. Không có bảng tra cứng:
tài liệu nạp thêm cùng định dạng tự có tên. Không tìm được thì trả chuỗi rỗng.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from core.settings_loader import get_settings
from knowledge.procedure import scope_title

_CODE = re.compile(r"^QTK[DĐ]\s*[\d.]+\s*:\s*\d{4}", re.IGNORECASE)
_END = re.compile(r"^QUY\s+TR[ÌI]NH\s+KI[ỂE]M\s+Đ[ỊI]NH", re.IGNORECASE)
_MAX = 140


def parse_title(head_lines: list[str]) -> str:
    lines = [ln.strip() for ln in head_lines if ln.strip()]
    for i, ln in enumerate(lines):
        if _CODE.match(ln):
            parts: list[str] = []
            for nxt in lines[i + 1 : i + 6]:
                if _END.match(nxt):
                    break
                parts.append(nxt)
            return " ".join(" ".join(parts).split())[:_MAX]
    return ""


@lru_cache(maxsize=256)
def title_for(file_stem: str) -> str:
    path = Path(get_settings().paths.markdown_dir) / f"{file_stem}.md"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    # Không có trang bìa (mã QTKĐ chỉ nằm trong biểu mẫu phụ lục): lấy đối tượng từ câu phạm vi.
    return parse_title(lines[:40]) or scope_title(lines[:400]).upper()
