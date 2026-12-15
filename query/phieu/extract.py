"""Lược đồ JSON, prompt và lượt gọi model lập phiếu. Kết quả chưa được tin: ``check`` kiểm lại."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable

from core.settings_loader import get_settings
from llm import generator
from query.phieu.catalog import Op

logger = logging.getLogger(__name__)

LOAI = ["tinh", "tra_cuu", "ngoai_danh_muc"]
_SYSTEM = (
    "Bạn lập PHIẾU TÍNH từ câu hỏi đo lường tiếng Việt. Bạn KHÔNG tính, KHÔNG đổi đơn vị, KHÔNG suy đoán.\n"
    'loai="tinh" khi người hỏi muốn tính/kết luận từ số liệu (kể cả khi còn thiếu số); "tra_cuu" khi chỉ hỏi '
    'quy định, cách làm; "ngoai_danh_muc" khi muốn tính nhưng không phép nào trong danh mục đúng.\n'
    'Mỗi số người hỏi đưa cho phép tính là một mục trong "bien": "trich" là đoạn chép NGUYÊN VĂN từ câu hỏi chứa '
    'số đó và chữ mô tả nó; "so" là số chép đúng như viết; "don_vi" là đơn vị chép đúng như viết (rỗng nếu '
    'không viết). Biến không có số trong câu thì KHÔNG ghi. "don_vi_dich" là đơn vị người hỏi muốn nhận kết quả.\n'
    'Ví dụ mục: câu "cân chỉ 3,5 kg" -> {"ten":"so_chi","so":"3,5","don_vi":"kg","trich":"cân chỉ 3,5 kg"}.\n'
    "Danh mục:\n"
)


def schema(ops: tuple[Op, ...]) -> dict:
    """Một mảng phẳng cho mọi phép: tách ``anyOf`` theo phép làm model lặp mục tới hết ``num_predict``."""
    keys = sorted({v.key for op in ops for v in op.variables})
    item = {
        "type": "object",
        "properties": {
            "ten": {"type": "string", "enum": keys},
            "so": {"type": "string", "pattern": "^[+-]?[0-9][0-9 .,]*$"},
            "don_vi": {"type": "string"},
            "trich": {"type": "string"},
        },
        "required": ["ten", "so", "don_vi", "trich"],
    }
    return {
        "type": "object",
        "properties": {
            "loai": {"type": "string", "enum": LOAI},
            "phep": {"type": "string", "enum": [op.id for op in ops] + ["khong"]},
            "bien": {"type": "array", "maxItems": 20, "items": item},
            "don_vi_dich": {"type": "string"},
        },
        "required": ["loai", "phep", "bien"],
    }


def messages(question: str, ops: tuple[Op, ...], pending: dict | None = None) -> list[dict]:
    lines = [
        f"- {op.id}: {op.title}. Biến: "
        + "; ".join(
            f"{v.key} = {v.label}{' (lặp lại mục này cho từng giá trị)' if v.series else ''}"
            for v in op.variables
        )
        for op in ops
    ]
    system = _SYSTEM + "\n".join(lines)
    if pending:
        system += (
            f"\nĐang chờ bổ sung số liệu cho phép {pending.get('phep')}. "
            f"Đã có: {'; '.join(pending.get('da_co') or []) or 'chưa có'}. "
            f"Còn thiếu: {', '.join(pending.get('thieu') or [])}."
        )
    return [{"role": "system", "content": system}, {"role": "user", "content": question}]


def extract(
    question: str,
    ops: tuple[Op, ...],
    pending: dict | None = None,
    chat: Callable[..., str] | None = None,
) -> dict | None:
    """Phiếu dạng dict, ``None`` khi model lỗi, quá giờ hoặc JSON hỏng (chat chạy như khi tắt cờ)."""
    cfg = get_settings().calc.phieu
    try:
        raw = (chat or generator.chat_once)(
            messages(question, ops, pending),
            num_predict=cfg.num_predict,
            timeout_s=cfg.timeout_s,
            schema=schema(ops),
            presence_penalty=0,  # giá trị của chat chỉ làm phiếu chậm hơn
        )
        slip = json.loads(raw)
    except Exception as exc:  # noqa: BLE001 - không có phiếu thì đi đường cũ
        logger.warning("Không lập được phiếu tính: %s", exc)
        return None
    return slip if isinstance(slip, dict) else None
