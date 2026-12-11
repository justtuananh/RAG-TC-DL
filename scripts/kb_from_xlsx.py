"""Chuyển Sheet bảng tri thức của một quy trình (.xlsx) sang JSON mà query/kb_answer.py đọc.

    python scripts/kb_from_xlsx.py Bang_tri_thuc_QTKD_1.061.xlsx config/kb/QTKD_1.061.json QTKD_1.061_2021_ND_V2_2

Tham số cuối là file_stem của tài liệu nguồn trong paths.markdown_dir; giá trị băm của Markdown được ghi lại,
tài liệu đổi sau đó thì mọi dòng về chờ duyệt.

Lược đồ JSON theo thiết kế bảng tri thức (kb_fact, kb_lookup, kb_alias, kb_test). Cột "Điều kiện áp dụng"
của Sheet là văn xuôi, nên phần điều kiện có cấu trúc (chiều bắt buộc, điều kiện chọn dòng, dòng tổng hợp,
thông số cần tính) đặt ở ``STRUCTURE`` dưới đây, theo từng mã dòng; quy trình mới thêm khối của nó.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import openpyxl

from core.settings_loader import get_settings
from query.kb_answer import doc_hash

STATUS = {"Bản nháp": "draft", "Chờ duyệt": "review", "Đã duyệt": "approved", "Trả lại": "returned"}

# Điều kiện có cấu trúc của từng dòng (QTKĐ 1.061). Chiều: dn, pcd (bar), bore (đường kính trong, mm),
# incompressible (môi chất là chất lỏng không chịu nén), non_adjustable (van không điều chỉnh được độ chênh áp).
STRUCTURE: dict[str, dict] = {
    "1061-07": {"is_summary": True},
    "1061-11": {"calc_dims": ["pcd"]},
    "1061-14": {"is_summary": True},
    "1061-16": {"required_dims": ["dn", "pcd"], "lookup": "bang_3"},
    "1061-18": {"calc_dims": ["pcd"]},
    "1061-19": {"group": "chenh_ap", "select": {}},
    "1061-20": {"group": "chenh_ap", "select": {"bore_lt": 15}},
    "1061-21": {"group": "chenh_ap", "select": {"pcd_lt": 3}},
    "1061-22": {"group": "chenh_ap", "select": {"non_adjustable": True}},
    "1061-23": {"group": "chenh_ap", "select": {"incompressible": True}},
    "1061-24": {"group": "chenh_ap", "is_summary": True},
}
# Dòng tổng hợp thay cho nhóm khi câu hỏi không nêu điều kiện nào của nhóm.
GROUP_CODES = {"1061-19 … 1061-24": "chenh_ap"}


def _rows(ws, min_row: int):
    for row in ws.iter_rows(min_row=min_row, values_only=True):
        if any(c not in (None, "") for c in row):
            yield ["" if c is None else str(c).strip() for c in row]


def convert(path: Path, stem: str) -> dict:
    wb = openpyxl.load_workbook(path, data_only=True)
    facts = []
    for r in _rows(wb["Tri thức"], 2):
        code, param, cond, value, tpl, ref, quote, status, note, proc = r[:10]
        facts.append(
            {
                "fact_id": code,
                "procedure": proc,
                "param": param,
                "condition_text": "" if cond == "—" else cond,
                "value_text": value,
                "answer_tpl": tpl,
                "source_ref": ref,
                "quote": quote,
                "status": STATUS.get(status, "draft"),
                "review_note": note,
                **STRUCTURE.get(code, {}),
            }
        )
    lookup = []
    rows = list(_rows(wb["Bảng 3 – thời gian thử"], 1))
    start = next(i for i, r in enumerate(rows) if r[0].startswith("DN lớn hơn")) + 1
    for r in rows[start:]:
        dn_gt, dn_le, p_gt, p_le, minutes, cell = r[:6]
        lookup.append(
            {
                "table": "bang_3",
                "fact_id": "1061-16",
                "dn_gt": float(dn_gt),
                "dn_le": float(dn_le),
                "pcd_gt": float(p_gt),
                "pcd_le": float(p_le),
                "value": float(minutes),
                "unit": "phút",
                "source_cell": cell,
            }
        )
    aliases = []
    for phrases, meaning, code in (r[:3] for r in _rows(wb["Cách hỏi"], 2)):
        target = GROUP_CODES.get(code, code)
        kind = (
            "procedure"
            if code.startswith("QTKĐ")
            else ("group" if target in GROUP_CODES.values() else "fact")
        )
        for p in [p.strip() for p in phrases.split(";") if p.strip()] + [meaning.split(" (")[0]]:
            aliases.append({"phrase": p, "kind": kind, "target": target})
    tests = []
    for r in _rows(wb["Câu hỏi kiểm thử"], 2):
        tt, question, behavior, answer, codes, note = r[:6]
        tests.append(
            {
                "tt": int(float(tt)),
                "question": question,
                "behavior": behavior,
                "answer": answer,
                "codes": codes,
                "note": note,
            }
        )
    proc = facts[0]["procedure"] if facts else ""
    markdown = (get_settings().paths.markdown_dir / f"{stem}.md").read_text(encoding="utf-8")
    return {
        "procedure": proc,
        "source_file": path.name,
        "file_stem": stem,
        "doc_hash": doc_hash(markdown),
        "facts": facts,
        "lookup": lookup,
        "aliases": aliases,
        "tests": tests,
    }


def main(argv: list[str]) -> int:
    src, out, stem = Path(argv[1]), Path(argv[2]), argv[3]
    data = convert(src, stem)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(
        f"{out}: {len(data['facts'])} dòng tri thức, {len(data['lookup'])} ô bảng tra, "
        f"{len(data['aliases'])} cách hỏi, {len(data['tests'])} câu kiểm thử"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
