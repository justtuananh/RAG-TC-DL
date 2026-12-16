"""Tính và viết câu trả lời / câu hỏi lại theo khuôn tất định (không gọi model lần hai)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from formula_lab.engine import Invalid
from query import units
from query.numbers import format_plain, format_significant

if TYPE_CHECKING:
    from query.phieu.check import Value, Verdict

_WARNING = (
    "⚠ Tính bằng công thức CHƯA được người duyệt (đã qua kiểm tra máy). "
    "Hãy đối chiếu với tài liệu trước khi dùng."
)
_NO_LIMIT = "Chưa đủ nguồn xác định giới hạn cho phép nên không kết luận đạt hay không đạt."
_ASK = {
    "so_khong_co_trong_cau": "Số {detail} không có trong câu hỏi hoặc đã dùng cho đại lượng khác. Bạn ghi rõ giá trị của từng đại lượng giúp mình.",
    "so_khong_giai_thich": "Mình chưa rõ số {detail} dùng làm gì (hoặc đó là giá trị xấp xỉ). Bạn ghi rõ giá trị chính xác của từng đại lượng giúp mình.",
    "vai_tro_mo_ho": "Mình chưa chắc số nào là đại lượng nào. Bạn ghi rõ giúp: {labels}.",
    "dau_cham_mo_ho": "Số {detail} là thập phân hay phân cách hàng nghìn? Bạn viết thập phân bằng dấu phẩy giúp mình.",
    "don_vi_la": "Đơn vị “{detail}” chưa hỗ trợ. Bạn cho lại số liệu với đơn vị khác.",
    "don_vi_thieu": "Còn thiếu đơn vị ({detail}). Bạn ghi kèm đơn vị giúp mình.",
    "don_vi_khac_loai": "Các đơn vị {detail} không cùng loại đại lượng. Bạn kiểm tra lại đơn vị giúp mình.",
}
_REFUSE = {
    "ngoai_danh_muc": "Mình chưa hỗ trợ phép tính này, hoặc kho không có tài liệu về nó.",
    "khong_co_cong_thuc": "Chưa có công thức phù hợp để tính.",
    "dai_luong_khac": "Mình chưa có phép tính đúng cho “{detail}”, và không thay bằng một phép gần giống (hiệu, trung bình...) vì sẽ ra con số sai nghĩa. Công thức của đại lượng này cần được duyệt trước khi tính; bạn xem công thức trong tài liệu.",
    "don_vi_khac_loai": "Không quy đổi được: {detail} không cùng loại đại lượng.",
    "mien_gia_tri": "Không tính được: {detail}",
}


@dataclass(frozen=True)
class Line:
    label: str
    expression: str
    result: Decimal
    unit: str


def _in(value: Value, target: str) -> Decimal:
    if not target or not value.unit:
        return value.value
    if value.unit.startswith("%"):
        return value.value
    return units.convert(value.value, value.unit, target)


def _number(d: Decimal) -> str:
    text = format_significant(d)
    return f"({text.replace('-', '−')})" if d < 0 else text


def compute(verdict: Verdict) -> list[Line]:
    """Kết quả của phép cơ bản; ``Invalid`` khi ngoài miền (chia cho 0)."""
    op, target = verdict.op.id, verdict.target
    if verdict.op.formula is not None:
        return _formula_lines(verdict)
    if op == "phan_tram":
        rate = next(v for v in verdict.values if v.key == "ti_le")
        base = next(v for v in verdict.values if v.key == "gia_tri")
        x = _in(base, target)
        return [
            Line("Giá trị", f"{_number(rate.value)} % × {_number(x)}", rate.value * x / 100, target)
        ]
    by_key = {
        v.key: _in(v, target or next((x.unit for x in verdict.values if x.unit), ""))
        for v in verdict.values
    }
    if op == "sai_so":
        x, ref = by_key["so_chi"], by_key["chuan"]
        if ref == 0:
            raise Invalid("giá trị chuẩn bằng 0 nên không tính được sai số tương đối.")
        error = x - ref
        return [
            Line(
                "Sai số tuyệt đối", f"số chỉ − chuẩn = {_number(x)} − {_number(ref)}", error, target
            ),
            Line(
                "Sai số tương đối",
                f"{_number(error)} / {_number(ref)} × 100",
                error / ref * 100,
                "%",
            ),
        ]
    if op == "chenh_lech":
        a, b = by_key["a"], by_key["b"]
        return [Line("Chênh lệch", f"|{_number(a)} − {_number(b)}|", abs(a - b), target)]
    if op == "trung_binh":
        items = [_in(v, target) for v in verdict.values]
        total = " + ".join(_number(x) for x in items)
        return [Line("Trung bình", f"({total}) / {len(items)}", sum(items) / len(items), target)]
    if op == "ti_so":
        a, b = by_key["tu"], by_key["mau"]
        if b == 0:
            raise Invalid("mẫu số bằng 0.")
        return [Line("Tỉ số", f"{_number(a)} / {_number(b)}", a / b, "")]
    value = verdict.values[0]
    return [Line("Kết quả", f"{_number(value.value)} {value.unit}", _in(value, target), target)]


def _formula_lines(verdict: Verdict) -> list[Line]:
    from query import chat_calc
    from query.phieu import formulas

    op = verdict.op
    grouped: dict[str, list[tuple[Decimal, str]]] = {}
    for v in verdict.values:
        grouped.setdefault(v.key, []).append((v.value, v.unit))
    done = formulas.compute(op, grouped)
    proposal = op.formula["proposal"]
    shown = chat_calc._substituted(proposal["expression"], done.get("normalized") or {})
    return [
        Line(proposal["title"].split(" — ", 1)[-1], shown, Decimal(done["value"]), done["unit"])
    ]


def _shown(verdict: Verdict, value: Value) -> str:
    label = next(v.label for v in verdict.op.variables if v.key == value.key)
    return f"{label} = {format_plain(value.value)} {value.unit}".rstrip()


def _restated(verdict: Verdict) -> str:
    """Cách hiểu đề: mỗi biến một mục, dãy gộp số (đơn vị ghi một lần khi giống nhau)."""
    parts = []
    for var in verdict.op.variables:
        values = [v for v in verdict.values if v.key == var.key]
        if not values:
            continue
        if len({v.unit for v in values}) > 1:
            shown = "; ".join(f"{format_plain(v.value)} {v.unit}".rstrip() for v in values)
        else:
            shown = f"{'; '.join(format_plain(v.value) for v in values)} {values[0].unit}".rstrip()
        parts.append(f"{var.label} = {shown}")
    return "; ".join(parts)


def _ask(verdict: Verdict) -> str:
    if verdict.reason == "thieu_bien":
        missing = ", ".join(f"**{v.label}**" for v in verdict.missing)
        text = f"Để tính *{verdict.op.title}* còn thiếu {missing}."
        known = "; ".join(_shown(verdict, v).replace(" = ", " ") for v in verdict.values)
        return f"{text} Đã có: {known}." if known else text
    labels = ", ".join(v.label for v in verdict.op.variables)
    return _ASK[verdict.reason].format(detail=verdict.detail, labels=labels)


def _formula_source(op) -> dict:
    record = op.formula
    return {
        "latex": record["proposal"].get("latex") or record["source"]["latex"],
        "document": record["source"]["file"],
        "section": record["source"].get("section") or "",
    }


def render(verdict: Verdict, *, unreviewed: bool = False, source: dict | None = None) -> str:
    """Câu trả lời của một kết luận; ``passthrough`` trả chuỗi rỗng (chat đi đường cũ)."""
    if verdict.status == "passthrough":
        return ""
    if verdict.status == "ask":
        return _ask(verdict)
    if verdict.status == "refuse":
        return _REFUSE[verdict.reason].format(detail=verdict.detail)
    op = verdict.op
    if op.formula is not None:
        unreviewed = op.unreviewed
        source = _formula_source(op)
    parts = [_WARNING] if unreviewed else []
    parts.append(f"Hiểu đề: {_restated(verdict)}.")
    for line in compute(verdict):
        unit = f" {line.unit}" if line.unit else ""
        result = format_significant(line.result).replace("-", "−")
        parts.append(f"{line.label} = {line.expression} = **{result}{unit}**")
    if any(v.unit == "kgf/cm2" for v in verdict.values):
        parts.append("(hiểu kg/cm² là kgf/cm²)")
    if verdict.asks_verdict:
        parts.append(_NO_LIMIT)
    if op.formula is not None:
        conditions = [
            c["label"] for c in op.formula["proposal"].get("conditions", []) if c.get("label")
        ]
        if conditions:
            parts.append("Điều kiện áp dụng: " + "; ".join(conditions))
    if source:
        parts.append(
            f"Công thức trong tài liệu: ${source['latex']}$ ({source['document']}"
            + (f", mục {source['section']}" if source["section"] else "")
            + ") [1]"
        )
    return "\n\n".join(parts)
