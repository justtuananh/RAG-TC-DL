"""Thực thể thật dùng sinh câu hỏi huấn luyện: tên thiết bị, chuẩn mẫu, mã quy trình, lĩnh vực.

``data/entities.json`` là ảnh chụp sổ đăng ký danh mục 877 (để huấn luyện lặp lại được không cần Postgres) cộng tên
gọi thông thường của kiểm định viên. Làm mới: ``python -m intent_training.entities`` (cần Postgres).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ENTITIES_PATH = Path(__file__).parent / "data" / "entities.json"

# Cách kiểm định viên hay gọi thiết bị (không có trong tên chính thức của danh mục).
COLLOQUIAL_DEVICES = (
    "đồng hồ áp suất",
    "đồng hồ đo áp suất lò xo",
    "áp kế lò xo",
    "áp kế pít tông",
    "áp kế chuẩn hiện số",
    "đồng hồ chân không",
    "van an toàn",
    "bàn tạo áp",
    "bình phân ly",
    "nhiệt kế thủy tinh",
    "nhiệt kế điện tử",
    "nhiệt ẩm kế",
    "can nhiệt",
    "đầu đo nhiệt độ Pt100",
    "takhomet",
    "máy đo tốc độ vòng quay",
    "máy đo pH",
    "bút đo pH",
    "bình đong",
    "cột bơm xăng",
    "đồng hồ xăng dầu",
    "lưu lượng kế",
    "tủ sấy",
    "tủ vi khí hậu",
    "lò nhiệt",
    "huyết áp kế",
    "khí áp kế",
    "H3000",
    "DPI 610",
)
FIELDS = (
    "áp suất",
    "nhiệt độ",
    "nhiệt độ, độ ẩm",
    "độ ẩm",
    "dung tích",
    "lưu lượng",
    "dung tích, lưu lượng",
    "tốc độ vòng quay",
    "hóa lý",
    "pH",
    "khối lượng",
)
# Thiết bị có tài liệu hướng dẫn sử dụng (Nhóm 3) ngoài các chuẩn mẫu của danh mục.
GUIDE_DEVICES = (
    "Fluke 7302",
    "PG 7601",
    "MVP-2,5",
    "MP-6",
    "MP-60M",
    "MP-600",
    "MP-2500",
    "WIKA M2800",
    "WIKA T3500",
    "MPA-15",
    "DPI 610",
    "H3000",
    "TESON II",
    "Fluke 7341",
    "TESTO-645",
)


def _device_name(title: str) -> str:
    name = re.split(r" - (Quy trình|QTHC|PPHC)| có (phạm vi|lưu lượng)|,| cấp chính xác", title)[0]
    return name.strip().rstrip(";")


def build(registry) -> dict[str, list[str]]:
    """Danh sách thực thể (đã khử trùng, giữ thứ tự) từ một ``RegistryData``."""

    def unique(items) -> list[str]:
        return list(dict.fromkeys(i for i in items if i))

    devices = [_device_name(p.title) for p in registry.procedures] + [
        c.name for c in registry.capabilities
    ]
    return {
        "devices": unique([*devices, *COLLOQUIAL_DEVICES]),
        "procedures": unique(
            re.sub(r"\s*:\s*", ":", p.code_raw.removeprefix("23 ")) for p in registry.procedures
        ),
        "standards": unique([*(s.model for s in registry.standards), *GUIDE_DEVICES]),
        "standard_names": unique(s.name for s in registry.standards),
        "fields": list(FIELDS),
    }


def load() -> dict[str, list[str]]:
    return json.loads(ENTITIES_PATH.read_text(encoding="utf-8"))


def main() -> None:
    from knowledge.registry import load_approved  # noqa: PLC0415 - chỉ lệnh làm mới cần Postgres

    data = build(load_approved())
    ENTITIES_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print({k: len(v) for k, v in data.items()})


if __name__ == "__main__":
    main()
