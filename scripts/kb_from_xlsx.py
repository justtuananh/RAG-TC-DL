"""Chuyển Sheet bảng tri thức của một quy trình (.xlsx) sang JSON (query/kb_xlsx.py).

python scripts/kb_from_xlsx.py Bang_tri_thuc_QTKD_1.061.xlsx config/kb/QTKD_1.061.json QTKD_1.061_2021_ND_V2_2
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from query.kb_xlsx import convert


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__)
        return 2
    data = convert(Path(argv[1]), argv[3])
    out = Path(argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(
        f"{out}: {len(data['facts'])} dòng tri thức, {len(data['lookup'])} ô bảng tra, "
        f"{len(data['aliases'])} cách hỏi, {len(data['tests'])} câu kiểm thử"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
