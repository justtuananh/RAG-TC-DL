"""Câu hỏi có nhãn: định dạng JSONL chung cho tập huấn luyện và tập chấm.

Mỗi dòng: ``{"id", "question", "label", "previous"?, "accept"?, "source"}``. ``label`` là ``"nhom"`` hoặc
``"nhom/loai"`` theo settings ``intent_model``; ``accept`` liệt kê nhãn khác cũng tính là đúng (câu hỏi ghép hai ý,
chỉ dùng khi chấm); ``previous`` là câu hỏi liền trước khi đây là câu hỏi tiếp.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
TEST_PATH = DATA_DIR / "test.jsonl"
REAL_TRAIN_PATH = DATA_DIR / "train_real.jsonl"


@dataclass(frozen=True)
class Example:
    question: str
    label: str
    previous: str = ""
    source: str = ""
    accept: tuple[str, ...] = field(default=())
    id: str = ""

    @property
    def group(self) -> str:
        return self.label.split("/", 1)[0]

    @property
    def type(self) -> str | None:
        parts = self.label.split("/", 1)
        return parts[1] if len(parts) == 2 else None


def read_jsonl(path: Path) -> list[Example]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = json.loads(line)
            out.append(Example(**{**d, "accept": tuple(d.get("accept", ()))}))
    return out


def write_jsonl(path: Path, examples: list[Example]) -> None:
    def row(e: Example) -> dict:
        d = {k: v for k, v in asdict(e).items() if v not in ("", ())}
        return {"id": d.pop("id", ""), "question": d.pop("question"), "label": d.pop("label")} | d

    path.write_text(
        "".join(json.dumps(row(e), ensure_ascii=False) + "\n" for e in examples), encoding="utf-8"
    )


def valid_labels(cfg) -> set[str]:
    """Mọi nhãn hợp lệ theo settings ``intent_model``: nhóm không có tầng 2, hoặc ``nhom/loai``."""
    labels = {g for g in cfg.group.labels if g not in cfg.types}
    return labels | {f"{g}/{t}" for g, q in cfg.types.items() for t in q.labels}


def check_labels(examples: list[Example], cfg) -> None:
    """Báo lỗi khi có nhãn không còn trong settings (đổi nhãn mà quên sửa dữ liệu)."""
    valid = valid_labels(cfg)
    bad = sorted({lab for e in examples for lab in (e.label, *e.accept) if lab not in valid})
    if bad:
        raise ValueError(f"Nhãn không có trong settings intent_model: {bad}")
