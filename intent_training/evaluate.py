"""Chấm bộ phân loại câu hỏi trên tập giữ riêng ``data/test.jsonl``.

    python -m intent_training.evaluate [--model DIR_hoặc_id] [--report FILE.md]

Mặc định chấm mô hình đã fine-tune (``paths.intent_model_dir``); ``--model chinhnc/Quyet-1.0-Small`` chấm mô hình gốc
(zero-shot, cùng nhãn và mô tả) để so. Dự đoán đi đúng đường runtime: ``state`` → ``questions()`` →
``intent_from_answers``. Nhãn trong ``accept`` của câu hỏi ghép hai ý cũng tính là đúng.
"""

from __future__ import annotations

import argparse
import time
from collections import Counter
from pathlib import Path

from core.settings_loader import get_settings
from intent_training.data import TEST_PATH, Example, check_labels, read_jsonl
from query import intent_model, registry_answer
from query.intent_model import Intent


def predicted_label(intent: Intent | None) -> str:
    if intent is None:
        return "?"
    return f"{intent.group}/{intent.type}" if intent.type else intent.group


def _ok_labels(e: Example) -> set[str]:
    return {e.label, *e.accept}


def _ok_groups(e: Example) -> set[str]:
    return {lab.split("/", 1)[0] for lab in _ok_labels(e)}


def _ratio(num: int, den: int) -> float | None:
    return round(num / den, 4) if den else None


def _accuracy(pairs: list[tuple[Example, Intent | None]]) -> dict:
    label_ok = sum(predicted_label(i) in _ok_labels(e) for e, i in pairs)
    group_ok = sum(i is not None and i.group in _ok_groups(e) for e, i in pairs)
    return {
        "n": len(pairs),
        "label_accuracy": _ratio(label_ok, len(pairs)),
        "group_accuracy": _ratio(group_ok, len(pairs)),
    }


def score(examples: list[Example], intents: list[Intent | None], min_confidence: float) -> dict:
    """Độ chính xác nhãn đầy đủ / nhóm, độ phủ và độ chính xác khi mô hình đủ chắc, theo nhãn, theo nguồn câu hỏi."""
    pairs = list(zip(examples, intents, strict=True))
    confident = [(e, i) for e, i in pairs if i is not None and i.confidence >= min_confidence]
    predicted = Counter(predicted_label(i) for _, i in pairs)
    per_label = {}
    for label in sorted({e.label for e in examples}):
        gold = [(e, i) for e, i in pairs if e.label == label]
        hits = sum(predicted_label(i) in _ok_labels(e) for e, i in gold)
        right_preds = sum(predicted_label(i) == label and label in _ok_labels(e) for e, i in pairs)
        per_label[label] = {
            "n": len(gold),
            "recall": _ratio(hits, len(gold)),
            "precision": _ratio(right_preds, predicted[label]),
        }
    return {
        **_accuracy(pairs),
        "confident_coverage": _ratio(len(confident), len(pairs)),
        "confident_group_accuracy": _accuracy(confident)["group_accuracy"],
        "subsets": {
            src: _accuracy([(e, i) for e, i in pairs if e.source == src])
            for src in sorted({e.source for e in examples})
        },
        "per_label": per_label,
        # đi sai đường lúc chạy: chat bỏ qua danh mục 877 cho câu hỏi vốn không thuộc nhóm được bỏ qua
        "false_bypass": [
            e.question
            for e, i in pairs
            if registry_answer.skips_registry(e.question, i)
            and not _ok_groups(e) & set(get_settings().intent_model.bypass_registry)
        ],
        "errors": [
            {
                "id": e.id,
                "question": e.question,
                "gold": e.label,
                "predicted": predicted_label(i),
                "confidence": None if i is None else round(i.confidence, 3),
                "type_confidence": None
                if i is None or i.type is None
                else round(i.type_confidence, 3),
            }
            for e, i in pairs
            if predicted_label(i) not in _ok_labels(e)
        ],
    }


def predict(model, examples: list[Example]) -> list[Intent | None]:
    questions = intent_model.questions()
    requests = [
        {"state": intent_model.state(e.question, e.previous), "questions": questions}
        for e in examples
    ]
    return [intent_model.intent_from_answers(r["answers"]) for r in model.predict_many(requests)]


def report(name: str, s: dict, seconds: float) -> str:
    lines = [
        f"## {name}",
        "",
        f"- Số câu: {s['n']}; nhãn đầy đủ đúng: {s['label_accuracy']:.1%}; nhóm đúng: {s['group_accuracy']:.1%}",
        f"- Đủ chắc (≥ ngưỡng): phủ {s['confident_coverage']:.1%} số câu, nhóm đúng {s['confident_group_accuracy'] or 0:.1%}",
        f"- Bỏ qua danh mục 877 nhầm: {len(s['false_bypass'])} câu",
        f"- Thời gian: {seconds / max(s['n'], 1) * 1000:.0f} ms/câu",
        "",
        "| Nguồn | Số câu | Nhãn đúng | Nhóm đúng |",
        "|---|---|---|---|",
        *(
            f"| {src} | {v['n']} | {v['label_accuracy']:.1%} | {v['group_accuracy']:.1%} |"
            for src, v in s["subsets"].items()
        ),
        "",
        "| Nhãn | Số câu | Recall | Precision |",
        "|---|---|---|---|",
        *(
            f"| {lab} | {v['n']} | {v['recall']:.1%} | "
            + ("-" if v["precision"] is None else f"{v['precision']:.1%}")
            + " |"
            for lab, v in s["per_label"].items()
        ),
        "",
        "Câu sai:",
        "",
        *(
            f"- {e['id']} `{e['gold']}` → `{e['predicted']}` (nhóm {e['confidence']}, dạng {e['type_confidence']}): {e['question']}"
            for e in s["errors"]
        ),
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    import quyet  # noqa: PLC0415 - gói tùy chọn

    cfg = get_settings()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", default=str(cfg.paths.intent_model_dir))
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    examples = read_jsonl(TEST_PATH)
    check_labels(examples, cfg.intent_model)
    model = quyet.load(args.model)
    t0 = time.time()
    intents = predict(model, examples)
    text = report(
        f"{getattr(model, 'name', args.model)} ({args.model})",
        score(examples, intents, cfg.intent_model.min_confidence),
        time.time() - t0,
    )
    print(text)
    if args.report:
        args.report.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
