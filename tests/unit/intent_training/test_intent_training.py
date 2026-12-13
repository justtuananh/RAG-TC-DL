"""Dữ liệu và các phần thuần của việc fine-tune Quyet (không tải trọng số thật)."""

import math

import pytest

from core.settings_loader import get_settings
from intent_training import entities, synth, train
from intent_training.data import (
    REAL_TRAIN_PATH,
    TEST_PATH,
    Example,
    check_labels,
    read_jsonl,
    valid_labels,
)
from query import intent_model


def test_valid_labels_follow_settings():
    labels = valid_labels(get_settings().intent_model)

    assert "danh_muc/nang_luc" in labels
    assert "tinh_toan" in labels
    assert "van_ban" not in labels  # nhóm có tầng 2 thì nhãn phải ghi cả dạng câu hỏi


def test_check_labels_rejects_unknown_label():
    with pytest.raises(ValueError, match="khong_co"):
        check_labels([Example("a", "danh_muc/khong_co")], get_settings().intent_model)


def test_shipped_datasets_use_only_current_labels():
    cfg = get_settings().intent_model
    check_labels(read_jsonl(TEST_PATH), cfg)
    check_labels(read_jsonl(REAL_TRAIN_PATH), cfg)


def test_test_set_never_leaks_into_training_data():
    test = {train.question_key(e.question) for e in read_jsonl(TEST_PATH)}

    leaked = [
        e.question
        for e in train.dataset(per_label=300, seed=0)
        if train.question_key(e.question) in test
    ]

    assert leaked == []


def test_synth_is_deterministic_and_covers_every_label():
    first = synth.generate(entities.load(), per_label=40, seed=3)
    second = synth.generate(entities.load(), per_label=40, seed=3)

    assert first == second
    assert {e.label for e in first} == valid_labels(get_settings().intent_model)
    check_labels(first, get_settings().intent_model)


def test_synth_followups_carry_a_previous_question():
    followups = [e for e in synth.generate(entities.load(), per_label=200) if e.previous]

    assert followups
    assert all(e.previous[0].isupper() or not e.previous[0].isalpha() for e in followups)


def test_targets_are_group_then_type_of_that_group():
    questions = intent_model.questions()

    assert train.targets(Example("q", "danh_muc/liet_ke_chuan"), questions) == [
        ("nhom", list(questions["nhom"]["criteria"]).index("danh_muc")),
        ("loai:danh_muc", list(questions["loai:danh_muc"]["criteria"]).index("liet_ke_chuan")),
    ]
    assert train.targets(Example("q", "tinh_toan"), questions) == [
        ("nhom", list(questions["nhom"]["criteria"]).index("tinh_toan"))
    ]


def test_split_is_stratified_deterministic_and_disjoint():
    examples = [Example(f"q{i}", "tinh_toan" if i % 2 else "khac") for i in range(100)]

    train_a, dev_a = train.split(examples, dev_share=0.2, seed=1)
    train_b, dev_b = train.split(examples, dev_share=0.2, seed=1)

    assert (train_a, dev_a) == (train_b, dev_b)
    assert not set(train_a) & set(dev_a)
    assert len(train_a) + len(dev_a) == 100
    assert sum(e.label == "khac" for e in dev_a) == 10


def test_fit_temperature_softens_overconfident_logits():
    # logit chênh lớn nhưng chỉ đúng một nửa: nhiệt độ phải > 1 để xác suất bớt chắc
    logits = [[8.0, 0.0], [8.0, 0.0], [8.0, 0.0], [8.0, 0.0]]
    gold = [0, 1, 0, 1]

    t = train.fit_temperature(logits, gold)

    assert t > 4
    assert math.isfinite(t)


def test_fit_temperature_never_sharpens_below_one():
    # dev toàn câu sinh dễ hơn câu hỏi thật: không có căn cứ làm xác suất chắc hơn mô hình thô
    assert train.fit_temperature([[3.0, 0.0], [0.0, 3.0]], [0, 1]) == 1.0


def test_balanced_epoch_caps_each_label_and_rotates_examples():
    examples = [Example(f"n{i}", "van_ban/noi_dung") for i in range(50)] + [
        Example(f"k{i}", "khac") for i in range(5)
    ]
    rng = __import__("random").Random(0)

    first = train.balanced_epoch(examples, cap=10, rng=rng)
    second = train.balanced_epoch(examples, cap=10, rng=rng)

    assert sum(examples[i].label == "van_ban/noi_dung" for i in first) == 10
    assert sum(examples[i].label == "khac" for i in first) == 5  # nhãn ít câu giữ đủ
    assert set(first) != set(second)  # mỗi epoch bốc lại: qua nhiều epoch thấy hết câu thật


def test_score_counts_accepted_alternative_labels_and_confident_coverage():
    from intent_training import evaluate

    examples = [
        Example("a", "danh_muc/quy_trinh", source="kiem_dinh_vien"),
        Example("b", "danh_muc/quy_trinh", accept=("van_ban/noi_dung",)),
        Example("c", "tinh_toan"),
        Example("d", "khac"),
    ]
    intents = [
        intent_model.Intent("danh_muc", 0.9, "quy_trinh", 0.8),
        intent_model.Intent("van_ban", 0.7, "noi_dung", 0.9),  # nhãn phụ được chấp nhận
        intent_model.Intent("tinh_toan", 0.4),  # đúng nhưng dưới ngưỡng tin cậy
        intent_model.Intent("van_ban", 0.95, "noi_dung", 0.9),  # sai
    ]

    s = evaluate.score(examples, intents, min_confidence=0.6)

    assert s["label_accuracy"] == 0.75
    assert s["group_accuracy"] == 0.75
    assert s["confident_coverage"] == 0.75
    assert s["confident_group_accuracy"] == pytest.approx(2 / 3, abs=1e-4)
    assert s["subsets"]["kiem_dinh_vien"]["label_accuracy"] == 1.0
    assert s["per_label"]["khac"] == {"n": 1, "recall": 0.0, "precision": None}
    assert [e["question"] for e in s["errors"]] == ["d"]
    assert s["false_bypass"] == ["d"]  # câu "khác" bị coi là văn bản đủ chắc: bỏ qua danh mục nhầm


def test_predicted_label_of_group_without_types_is_the_group():
    from intent_training import evaluate

    assert evaluate.predicted_label(intent_model.Intent("tinh_toan", 0.9)) == "tinh_toan"
    assert (
        evaluate.predicted_label(intent_model.Intent("danh_muc", 0.9, "nang_luc", 0.5))
        == "danh_muc/nang_luc"
    )
    assert evaluate.predicted_label(None) == "?"


def test_smoothed_loss_ignores_padded_option_slots():
    # torch + quyet (requirements-quyet.txt) là phụ thuộc tuỳ chọn, CI không cài
    torch = pytest.importorskip("torch")
    MASKED_LOGIT = pytest.importorskip("quyet.encoder.modeling").MASKED_LOGIT

    logits = torch.tensor([[2.0, 0.0, MASKED_LOGIT, MASKED_LOGIT], [0.0, 1.0, 3.0, 0.0]])
    valid = torch.tensor([[True, True, False, False], [True, True, True, True]])
    gold = torch.tensor([0, 2])

    loss = train.smoothed_loss(logits, gold, valid, eps=0.1)

    logp0 = torch.log_softmax(torch.tensor([2.0, 0.0]), -1)
    logp1 = torch.log_softmax(torch.tensor([0.0, 1.0, 3.0, 0.0]), -1)
    want0 = -(0.9 * logp0[0] + 0.1 * logp0.mean())
    want1 = -(0.9 * logp1[2] + 0.1 * logp1.mean())
    assert loss.item() == pytest.approx(((want0 + want1) / 2).item(), rel=1e-5)
    assert loss.item() < 5  # không bị ô đệm (-1e4) thổi phồng
