"""Bộ phân loại ý định Quyet-Small - query.intent_model (mô hình giả, không tải trọng số thật)."""

import pytest

from query import intent_model, registry_answer


class _FakeModel:
    def __init__(self, choice="content", confidence=0.9, error=None):
        self.choice, self.confidence, self.error = choice, confidence, error
        self.calls: list[dict] = []

    def predict(self, state, questions):
        self.calls.append(state)
        if self.error:
            raise self.error
        return {"answers": {"intent": {"choice": self.choice, "confidence": self.confidence}}}


@pytest.fixture(autouse=True)
def _fresh(settings_override):
    settings_override({"intent_model.enabled": True})
    intent_model.reset()
    yield
    intent_model.reset()


@pytest.fixture
def fake(monkeypatch):
    model = _FakeModel()
    monkeypatch.setattr(intent_model, "_load", lambda: model)
    return model


def test_classify_returns_label_and_confidence(fake):
    intent = intent_model.classify("Chu kỳ kiểm định van an toàn là bao lâu?")

    assert intent == intent_model.Intent("content", 0.9)
    assert fake.calls == [{"message": "Chu kỳ kiểm định van an toàn là bao lâu?"}]


def test_classify_gives_previous_question_as_context(fake):
    intent_model.classify("Còn chu kỳ thì sao?", "DPI 610 kiểm định theo quy trình nào?")

    assert fake.calls[0] == {
        "previous_question": "DPI 610 kiểm định theo quy trình nào?",
        "message": "Còn chu kỳ thì sao?",
    }


def test_disabled_never_loads_the_model(settings_override, monkeypatch):
    settings_override({"intent_model.enabled": False})
    monkeypatch.setattr(
        intent_model, "_load", lambda: pytest.fail("không được tải mô hình khi đã tắt")
    )

    assert intent_model.classify("Van an toàn kiểm định thế nào?") is None


def test_missing_package_gives_none_and_loads_once(monkeypatch):
    attempts = []

    def failing_import():
        attempts.append(1)
        raise ImportError("no quyet")

    monkeypatch.setattr(intent_model, "_import_quyet", failing_import)

    assert intent_model.classify("a") is None
    assert intent_model.classify("b") is None
    assert len(attempts) == 1


def test_prediction_error_gives_none(monkeypatch):
    monkeypatch.setattr(intent_model, "_load", lambda: _FakeModel(error=RuntimeError("boom")))

    assert intent_model.classify("Van an toàn kiểm định thế nào?") is None


def test_unknown_label_from_model_gives_none(monkeypatch):
    monkeypatch.setattr(intent_model, "_load", lambda: _FakeModel(choice="không có nhãn này"))

    assert intent_model.classify("Van an toàn kiểm định thế nào?") is None


def test_same_question_is_classified_once(fake):
    intent_model.classify("Van an toàn kiểm định thế nào?")
    intent_model.classify("Van an toàn kiểm định thế nào?")

    assert len(fake.calls) == 1


@pytest.mark.parametrize(
    ("label", "confidence", "expected"),
    [
        ("content", 0.9, True),
        ("verdict", 0.9, True),
        ("unit", 0.9, True),
        ("content", 0.3, False),  # dưới ngưỡng: không đủ chắc để chặn sổ đăng ký
        ("procedure", 0.99, False),
        ("list", 0.99, False),
        ("standard", 0.99, False),
        ("exists", 0.99, False),
    ],
)
def test_only_confident_document_or_calc_intents_bypass_registry(label, confidence, expected):
    assert intent_model.bypasses_registry(intent_model.Intent(label, confidence)) is expected


def test_no_intent_never_bypasses_registry():
    assert intent_model.bypasses_registry(None) is False


def test_registry_is_skipped_when_question_is_about_document_content(monkeypatch):
    monkeypatch.setattr(
        intent_model, "classify", lambda q, prev="": intent_model.Intent("content", 0.9)
    )
    monkeypatch.setattr(
        registry_answer, "_resolve", lambda q: pytest.fail("không tra danh mục câu hỏi về nội dung")
    )

    assert registry_answer.plan("Điều kiện môi trường khi kiểm định van an toàn?") is None


def test_registry_still_runs_when_model_is_unsure(monkeypatch):
    monkeypatch.setattr(
        intent_model, "classify", lambda q, prev="": intent_model.Intent("content", 0.2)
    )
    called = []
    monkeypatch.setattr(registry_answer, "_resolve", lambda q: called.append(q))
    monkeypatch.setattr(registry_answer, "_focus", lambda q, prior: ())

    registry_answer.plan("Van an toàn kiểm định thế nào?")

    assert called


def test_registry_still_runs_when_model_is_unavailable(monkeypatch):
    monkeypatch.setattr(intent_model, "classify", lambda q, prev="": None)
    called = []
    monkeypatch.setattr(registry_answer, "_resolve", lambda q: called.append(q))
    monkeypatch.setattr(registry_answer, "_focus", lambda q, prior: ())

    registry_answer.plan("Liệt kê các quy trình kiểm định lĩnh vực áp suất.")

    assert called
