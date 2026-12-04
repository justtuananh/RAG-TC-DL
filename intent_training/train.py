"""Fine-tune Quyet-Small phân loại câu hỏi hai tầng trên câu hỏi thật + câu sinh theo mẫu.

    python -m intent_training.train [--out DIR] [--epochs 3] [--per-label 300] [--seed 0]

Đầu vào mô hình dựng bằng đúng hàm của gói ``quyet`` (``build_item``/``collate``) từ ``query.intent_model.state`` và
``questions()``, nên mô hình lưu ra nạp lại bằng ``quyet.load`` và chạy y như lúc huấn luyện. Mỗi câu hỏi cho tối đa
hai mẫu: nhóm, và dạng câu hỏi của đúng nhóm đó. Nhiệt độ hiệu chỉnh xác suất được khớp lại trên tập dev.
Tập chấm ``data/test.jsonl`` không bao giờ dùng ở đây.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import random
import shutil
import time
from collections import defaultdict
from pathlib import Path

from core.settings_loader import get_settings
from intent_training import entities, synth
from intent_training.data import REAL_TRAIN_PATH, TEST_PATH, Example, check_labels, read_jsonl
from query import intent_model

logger = logging.getLogger(__name__)

_COPIED_FILES = (
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "LICENSE",
    "NOTICE",
)
_TEMPERATURE_GRID = [round(0.25 * 1.1**i, 4) for i in range(45)]  # 0,25 → ~18


def targets(example: Example, questions: dict) -> list[tuple[str, int]]:
    """(mã câu hỏi, vị trí nhãn đúng) cho nhóm, rồi cho dạng câu hỏi nếu nhóm có tầng 2."""
    out = [
        (
            intent_model.GROUP_QUESTION,
            list(questions[intent_model.GROUP_QUESTION]["criteria"]).index(example.group),
        )
    ]
    if example.type is not None:
        qid = intent_model.type_question(example.group)
        out.append((qid, list(questions[qid]["criteria"]).index(example.type)))
    return out


def split(
    examples: list[Example], dev_share: float, seed: int
) -> tuple[list[Example], list[Example]]:
    """Tách dev theo tỷ lệ trong từng nhãn (cố định theo ``seed``)."""
    by_label: dict[str, list[Example]] = defaultdict(list)
    for e in examples:
        by_label[e.label].append(e)
    rng = random.Random(seed)
    train_set, dev = [], []
    for label in sorted(by_label):
        items = by_label[label][:]
        rng.shuffle(items)
        n_dev = round(len(items) * dev_share)
        dev += items[:n_dev]
        train_set += items[n_dev:]
    return train_set, dev


def fit_temperature(logits: list[list[float]], gold: list[int]) -> float:
    """Nhiệt độ softmax làm NLL trên dev nhỏ nhất (tìm theo lưới)."""

    def nll(t: float) -> float:
        total = 0.0
        for row, g in zip(logits, gold, strict=True):
            z = [x / t for x in row]
            m = max(z)
            total += math.log(sum(math.exp(x - m) for x in z)) + m - z[g]
        return total

    # Không nhỏ hơn 1: dev toàn câu sinh dễ hơn câu hỏi thật, không có căn cứ làm xác suất chắc hơn mô hình thô.
    return max(1.0, min(_TEMPERATURE_GRID, key=nll))


def balanced_epoch(examples: list[Example], cap: int, rng: random.Random) -> list[int]:
    """Chỉ số câu dùng cho một epoch: mỗi nhãn tối đa ``cap`` câu, bốc lại mỗi epoch.

    Câu hỏi thật gần như toàn "nội dung văn bản": không cân bằng thì mô hình nghiêng hẳn về nhãn đó.
    """
    by_label: dict[str, list[int]] = defaultdict(list)
    for i, e in enumerate(examples):
        by_label[e.label].append(i)
    chosen: list[int] = []
    for label in sorted(by_label):
        idx = by_label[label]
        chosen += rng.sample(idx, cap) if len(idx) > cap else idx
    return chosen


def smoothed_loss(logits, gold, valid, eps: float):
    """Cross-entropy có label smoothing chỉ trên các nhãn thật của câu hỏi (bỏ ô đệm ``MASKED_LOGIT``).

    ``label_smoothing`` của torch rải xác suất lên cả ô đệm: loss phình lên hàng trăm và smoothing lệch.
    """
    import torch  # noqa: PLC0415

    logp = torch.log_softmax(logits, -1)
    nll = -logp.gather(1, gold[:, None]).squeeze(1)
    uniform = -(logp * valid).sum(-1) / valid.sum(-1)
    return ((1 - eps) * nll + eps * uniform).mean()


def question_key(question: str) -> str:
    """Khóa so trùng câu hỏi: không dấu, chữ thường, bỏ dấu câu ở hai đầu."""
    return synth.fold(question).lower().strip(" ?.")


def dataset(per_label: int, seed: int) -> list[Example]:
    """Câu hỏi thật + câu sinh, bỏ câu trùng và MỌI câu trùng tập chấm (mẫu câu chung có thể sinh trúng)."""
    examples = read_jsonl(REAL_TRAIN_PATH) + synth.generate(entities.load(), per_label, seed)
    check_labels(examples, get_settings().intent_model)
    seen = {(question_key(e.question), "") for e in read_jsonl(TEST_PATH)}
    out = []
    for e in examples:
        key = (question_key(e.question), "")
        if key not in seen:
            seen.add(key)
            out.append(e)
    return out


def _items(tokens, examples: list[Example], max_len: int) -> list[list[tuple[dict, int]]]:
    """Các mẫu (đầu vào, nhãn đúng) của từng câu hỏi: nhóm, và dạng câu hỏi nếu có."""
    from quyet.encoder import inputs as I  # noqa: PLC0415, N812 - gói tùy chọn
    from quyet.questions import parse_questions  # noqa: PLC0415

    questions = intent_model.questions()
    decisions = parse_questions(questions)
    out = []
    for e in examples:
        state_ids = tokens.encode(I.serialize_state(intent_model.state(e.question, e.previous)))
        out.append(
            [
                (I.build_item(tokens, decisions[qid], state_ids, False, max_len), gold)
                for qid, gold in targets(e, questions)
            ]
        )
    return out


def _batches(items, size: int, rng: random.Random | None):
    order = list(range(len(items)))
    if rng is not None:
        rng.shuffle(order)
    for i in range(0, len(order), size):
        yield [items[j] for j in order[i : i + size]]


def _forward(model, batch, pad_id: int, device: str):
    import torch  # noqa: PLC0415
    from quyet.encoder import inputs as I  # noqa: PLC0415, N812

    arrays = I.collate([it for it, _ in batch], pad_id)
    b = {k: torch.from_numpy(v).to(device) for k, v in arrays.items()}
    gold = torch.tensor([g for _, g in batch], device=device)
    with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device.startswith("cuda")):
        return model(b).float(), gold, b["marker_mask"]


def _dev_logits(model, items, pad_id: int, device: str) -> list[list[float]]:
    import torch  # noqa: PLC0415

    model.eval()
    out = []
    with torch.no_grad():
        for batch in _batches(items, 64, None):
            logits, _, _ = _forward(model, batch, pad_id, device)
            for (it, _), row in zip(batch, logits.cpu().tolist(), strict=True):
                out.append(row[: len(it["markers"])])
    model.train()
    return out


def _accuracy(logits: list[list[float]], items) -> float:
    return sum(
        max(range(len(r)), key=r.__getitem__) == g for r, (_, g) in zip(logits, items, strict=True)
    ) / len(items)


def _train(model, train_set, train_items, dev_items, args, pad_id: int, device: str):
    import torch  # noqa: PLC0415

    for p in model.encoder.embeddings.parameters():
        p.requires_grad = (
            False  # 262k từ vựng × 768: đóng băng để vừa 8 GB, giữ nguyên biểu diễn từ
        )
    head = [p for n, p in model.named_parameters() if n.startswith("head.") and p.requires_grad]
    body = [p for n, p in model.named_parameters() if not n.startswith("head.") and p.requires_grad]
    opt = torch.optim.AdamW(
        [{"params": body, "lr": args.lr}, {"params": head, "lr": args.lr * 5}], weight_decay=0.01
    )
    rng = random.Random(args.seed)
    epochs = [
        [it for i in balanced_epoch(train_set, args.label_cap, rng) for it in train_items[i]]
        for _ in range(args.epochs)
    ]
    steps = sum(math.ceil(len(items) / args.batch) for items in epochs)
    warm = max(1, int(steps * 0.06))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min((s + 1) / warm, max(0.0, (steps - s) / (steps - warm)))
    )
    best, best_acc = None, -1.0
    model.train()
    for epoch, epoch_items in enumerate(epochs):
        t0, total = time.time(), 0.0
        for batch in _batches(epoch_items, args.batch, rng):
            logits, gold, valid = _forward(model, batch, pad_id, device)
            loss = smoothed_loss(logits, gold, valid, args.label_smoothing)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(body + head, 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            total += loss.item() * len(batch)
        acc = _accuracy(_dev_logits(model, dev_items, pad_id, device), dev_items)
        logger.info(
            "epoch %d: loss %.4f, dev acc %.4f (%.0fs)",
            epoch + 1,
            total / len(epoch_items),
            acc,
            time.time() - t0,
        )
        if acc > best_acc:
            best_acc, best = (
                acc,
                {k: v.detach().cpu().clone() for k, v in model.state_dict().items()},
            )
    model.load_state_dict(best)
    return best_acc


def _temperatures(model, dev_items, pad_id: int, device: str, base: dict) -> dict:
    from quyet.calibration import size_bucket  # noqa: PLC0415

    logits = _dev_logits(model, dev_items, pad_id, device)
    groups: dict[str, tuple[list, list]] = defaultdict(lambda: ([], []))
    for row, (_, gold) in zip(logits, dev_items, strict=True):
        rows, golds = groups[f"choice:{size_bucket(len(row))}"]
        rows.append(row)
        golds.append(gold)
    return dict(base) | {
        bucket: fit_temperature(rows, golds) for bucket, (rows, golds) in groups.items()
    }


def _save(model, base_dir: Path, base_cfg: dict, out: Path, temps: dict, meta: dict) -> None:
    from safetensors.torch import save_file  # noqa: PLC0415

    out.mkdir(parents=True, exist_ok=True)
    state = {k: v.detach().float().contiguous().cpu() for k, v in model.state_dict().items()}
    save_file(state, str(out / "model.safetensors"))
    cfg = base_cfg | {
        "name": f"{base_cfg['name']}-QTKD",
        "version": meta["version"],
        "temperatures": temps,
    }
    (out / "quyet_config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    for name in _COPIED_FILES:
        shutil.copyfile(
            base_dir / name, out / name
        )  # Apache-2.0: giữ LICENSE và NOTICE khi phân phối bản dẫn xuất
    (out / "training_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
    )


def main(argv: list[str] | None = None) -> None:
    import torch  # noqa: PLC0415
    from quyet.encoder import inputs as I  # noqa: PLC0415, N812
    from quyet.encoder.modeling import build_model  # noqa: PLC0415
    from quyet.hub import read_config, resolve  # noqa: PLC0415
    from safetensors.torch import load_file  # noqa: PLC0415
    from transformers import AutoTokenizer  # noqa: PLC0415

    cfg = get_settings()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=cfg.paths.intent_model_dir)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--per-label", type=int, default=300)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--dev-share", type=float, default=0.1)
    parser.add_argument(
        "--label-cap", type=int, default=300, help="số câu tối đa mỗi nhãn trong một epoch"
    )
    parser.add_argument("--label-smoothing", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    random.seed(args.seed)
    torch.manual_seed(args.seed)

    base_dir = resolve(cfg.intent_model.base_model)
    base_cfg = read_config(base_dir)
    tokens = I.Tokens(AutoTokenizer.from_pretrained(str(base_dir)))
    model = build_model(base_cfg)
    model.load_state_dict(load_file(str(base_dir / "model.safetensors")), strict=True)
    model.to(args.device)

    examples = dataset(args.per_label, args.seed)
    train_set, dev = split(examples, args.dev_share, args.seed)
    max_len = int(base_cfg["max_len"])
    train_items = _items(tokens, train_set, max_len)
    dev_items = [it for items in _items(tokens, dev, max_len) for it in items]
    logger.info("%d câu huấn luyện, %d câu dev (%d mẫu)", len(train_set), len(dev), len(dev_items))
    pad_id = tokens.tok.pad_token_id
    dev_acc = _train(model, train_set, train_items, dev_items, args, pad_id, args.device)
    temps = _temperatures(model, dev_items, pad_id, args.device, base_cfg.get("temperatures") or {})
    meta = {
        "version": time.strftime("1.0.0+qtkd.%Y%m%d"),
        "base_model": cfg.intent_model.base_model,
        "questions": intent_model.questions(),
        "args": {k: str(v) for k, v in vars(args).items()},
        "train_questions": len(train_set),
        "dev_questions": len(dev),
        "dev_item_accuracy": round(dev_acc, 4),
        "labels": {
            lab: sum(e.label == lab for e in examples)
            for lab in sorted({e.label for e in examples})
        },
    }
    _save(model, base_dir, base_cfg, args.out, temps, meta)
    logger.info("Đã lưu %s (dev acc %.4f, nhiệt độ %s)", args.out, dev_acc, temps)


if __name__ == "__main__":
    main()
