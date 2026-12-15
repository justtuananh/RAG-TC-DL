"""Công thức của tài liệu trong danh mục phiếu (spec mục 8 và 10). Hàm thuần: bản ghi do nơi gọi đưa vào.

Đã duyệt: dùng như cũ. Chưa duyệt: chỉ bản đã qua kiểm máy (``Registry.machine_checked``), có cờ riêng
``calc.phieu.unreviewed_formulas``, câu trả lời luôn mang dòng ⚠. Chọn công thức cho một câu dùng cùng bộ lọc với
``chat_calc`` (văn bản được nêu, tên chung, mức khớp biến và tên) để danh mục gửi model luôn ngắn.
"""

from __future__ import annotations

from decimal import Decimal

from core.settings_loader import get_settings
from formula_lab.engine import Invalid, calculate
from formula_registry.validation import executable_spec
from query import chat_calc, units
from query.phieu.catalog import Op, Var

PREFIX = "ct:"  # id phép của công thức: ct:<id bản ghi>


def to_op(record: dict, *, unreviewed: bool) -> Op:
    p = record["proposal"]
    variables = tuple(
        Var(
            v["key"],
            v.get("label") or v["key"],
            series=v.get("kind") == "series",
            declared=v["unit"],
        )
        for v in p["variables"]
    )
    title = p["title"].split(" — ", 1)[-1]
    return Op(
        PREFIX + record["id"],
        f"{title} (công thức trong {record['source']['file']})",
        variables,
        "formula",
        formula=record,
        unreviewed=unreviewed,
    )


def select(
    message: str, approved: list[dict], machine_checked: list[dict], *, allow_unreviewed: bool
) -> tuple[Op, ...]:
    """Công thức khớp câu hỏi, đã duyệt trước, không trùng; mỗi công thức một ``Op``."""
    cfg = get_settings().calc
    pool = [(r, False) for r in approved]
    if allow_unreviewed:
        pool += [(r, True) for r in machine_checked]
    by_id = {r["id"]: unreviewed for r, unreviewed in pool}
    records = list({r["id"]: r for r, _ in pool}.values())
    records = chat_calc._of_named_documents(message, records)
    records = chat_calc._generic_applies(message, records, cfg)
    return tuple(
        to_op(r, unreviewed=by_id[r["id"]]) for r in chat_calc._rank(message, records, cfg)
    )


def compute(op: Op, values: dict[str, list[tuple[Decimal, str]]]) -> dict:
    """Kết quả của bộ tính Decimal cho công thức ``op``; ``Invalid`` khi ngoài miền / điều kiện.

    ``values``: khoá biến -> [(giá trị, đơn vị query.units)]. Số được quy đổi về đơn vị khai của biến."""
    record = op.formula
    proposal = record["proposal"]
    inputs = {}
    for var in proposal["variables"]:
        items = values[var["key"]]
        declared = var["unit"]
        converted = [_convert(x, u, declared) for x, u in items]
        value = [str(x) for x in converted] if var.get("kind") == "series" else str(converted[0])
        inputs[var["key"]] = {"value": value, "unit": declared}
    spec = executable_spec(proposal, record["id"], record["revision"])
    # Điều kiện áp dụng được liệt kê trong câu trả lời để người dùng đối chiếu, giống nhánh công thức đã duyệt.
    return calculate(spec, inputs, dict.fromkeys(spec["conditions"], True))


def _convert(value: Decimal, unit: str, declared: str) -> Decimal:
    if not unit or declared in ("1", "%", "%RH") or unit == declared:
        return value
    try:
        return units.convert(value, unit, declared)
    except Exception as exc:  # noqa: BLE001 - đơn vị ngoài bảng quy đổi của pint, khác loại...
        raise Invalid(f"không quy đổi được {unit} sang {declared}") from exc


def convertible(unit: str, declared: str) -> bool:
    """Số viết với ``unit`` đưa được về đơn vị khai ``declared`` của biến."""
    try:
        _convert(Decimal(1), unit, declared)
    except Invalid:
        return False
    return True
