"""Bộ phân loại câu hỏi Quyet-Small hai tầng - query.intent_model (mô hình giả, không tải trọng số thật)."""

import pytest

from query import intent_model, registry_answer


class _FakeModel:
    """Trả lời mọi câu hỏi phân loại bằng ``answers[qid]`` (mặc định: nhãn đầu tiên, độ tin cậy 0,9)."""

    def __init__(self, answers=None, error=None):
        self.answers, self.error = answers or {}, error
        self.calls: list[tuple[object, dict]] = []

    def predict(self, state, questions):
        self.calls.append((state, questions))
        if self.error:
            raise self.error
        out = {}
        for qid, q in questions.items():
            choice, confidence = self.answers.get(qid, (next(iter(q["criteria"])), 0.9))
            out[qid] = {"choice": choice, "confidence": confidence}
        return {"answers": out}


@pytest.fixture(autouse=True)
def _fresh(settings_override):
    settings_override({"intent_model.enabled": True})
    intent_model.reset()
    yield
    intent_model.reset()


def _use(monkeypatch, model):
    monkeypatch.setattr(intent_model, "_load", lambda: model)
    return model


def test_questions_has_group_and_one_type_question_per_group_with_types():
    questions = intent_model.questions()

    assert set(questions["nhom"]["criteria"]) == {
        "van_ban",
        "danh_muc",
        "thiet_bi",
        "tinh_toan",
        "khac",
    }
    assert set(questions) == {"nhom", "loai:van_ban", "loai:danh_muc", "loai:thiet_bi"}
    assert set(questions["loai:danh_muc"]["criteria"]) == {
        "quy_trinh",
        "chuan_cho_thiet_bi",
        "liet_ke_quy_trinh",
        "liet_ke_chuan",
        "nang_luc",
    }
    assert all(q["type"] == "choice" for q in questions.values())


def test_classify_returns_group_and_type_of_that_group(monkeypatch):
    _use(
        monkeypatch,
        _FakeModel(
            {
                "nhom": ("danh_muc", 0.8),
                "loai:danh_muc": ("liet_ke_chuan", 0.7),
                "loai:van_ban": ("yeu_cau_chuan", 0.99),
            }
        ),
    )

    intent = intent_model.classify("Liệt kê các chuẩn mẫu lĩnh vực áp suất.")

    assert intent == intent_model.Intent("danh_muc", 0.8, "liet_ke_chuan", 0.7)


def test_group_without_types_has_no_type(monkeypatch):
    _use(monkeypatch, _FakeModel({"nhom": ("tinh_toan", 0.95)}))

    assert intent_model.classify("Đổi 1400 bar sang MPa.") == intent_model.Intent("tinh_toan", 0.95)


def test_state_is_the_message_or_previous_question_and_message():
    assert intent_model.state("Chu kỳ là bao lâu?") == {"message": "Chu kỳ là bao lâu?"}
    assert intent_model.state("Còn chu kỳ thì sao?", "DPI 610 theo quy trình nào?") == {
        "previous_question": "DPI 610 theo quy trình nào?",
        "message": "Còn chu kỳ thì sao?",
    }


def test_classify_sends_previous_question_as_context(monkeypatch):
    fake = _use(monkeypatch, _FakeModel())

    intent_model.classify("Còn chu kỳ thì sao?", "DPI 610 kiểm định theo quy trình nào?")

    assert fake.calls[0][0] == intent_model.state(
        "Còn chu kỳ thì sao?", "DPI 610 kiểm định theo quy trình nào?"
    )


def test_disabled_never_loads_the_model(settings_override, monkeypatch):
    settings_override({"intent_model.enabled": False})
    monkeypatch.setattr(
        intent_model, "_load", lambda: pytest.fail("không được tải mô hình khi đã tắt")
    )

    assert intent_model.classify("Van an toàn kiểm định thế nào?") is None


def test_model_is_loaded_from_the_configured_directory(settings_override, monkeypatch, tmp_path):
    settings_override({"paths.intent_model_dir": str(tmp_path)})
    loaded = []

    class _Quyet:
        @staticmethod
        def load(path):
            loaded.append(path)
            return _FakeModel()

    monkeypatch.setattr(intent_model, "_import_quyet", lambda: _Quyet)

    intent_model.classify("a")

    assert loaded == [str(tmp_path)]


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
    _use(monkeypatch, _FakeModel(error=RuntimeError("boom")))

    assert intent_model.classify("Van an toàn kiểm định thế nào?") is None


def test_unknown_group_from_model_gives_none(monkeypatch):
    _use(monkeypatch, _FakeModel({"nhom": ("không có nhãn này", 0.9)}))

    assert intent_model.classify("Van an toàn kiểm định thế nào?") is None


def test_same_question_is_classified_once(monkeypatch):
    fake = _use(monkeypatch, _FakeModel())

    intent_model.classify("Van an toàn kiểm định thế nào?")
    intent_model.classify("Van an toàn kiểm định thế nào?")

    assert len(fake.calls) == 1


@pytest.mark.parametrize(
    ("group", "confidence", "expected"),
    [
        ("van_ban", 0.9, True),
        ("tinh_toan", 0.9, True),
        ("van_ban", 0.3, False),  # dưới ngưỡng: không đủ chắc để bỏ qua sổ đăng ký
        ("danh_muc", 0.99, False),
        ("thiet_bi", 0.99, False),
        ("khac", 0.99, False),
    ],
)
def test_only_confident_document_or_calc_questions_bypass_registry(group, confidence, expected):
    assert intent_model.bypasses_registry(intent_model.Intent(group, confidence)) is expected


def test_no_intent_never_bypasses_registry():
    assert intent_model.bypasses_registry(None) is False


def test_registry_is_skipped_when_question_is_about_document_content(monkeypatch):
    monkeypatch.setattr(
        intent_model,
        "classify",
        lambda q, prev="": intent_model.Intent("van_ban", 0.9, "noi_dung", 0.9),
    )
    monkeypatch.setattr(
        registry_answer, "_resolve", lambda q: pytest.fail("không tra danh mục câu hỏi về nội dung")
    )

    assert registry_answer.plan("Điều kiện môi trường khi kiểm định van an toàn?") is None


def test_registry_still_runs_when_model_is_unsure(monkeypatch):
    monkeypatch.setattr(
        intent_model, "classify", lambda q, prev="": intent_model.Intent("van_ban", 0.2)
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


def test_preload_loads_the_model_in_the_background(monkeypatch):
    loaded = []
    monkeypatch.setattr(intent_model, "_load", lambda: loaded.append(1))

    thread = intent_model.preload()
    thread.join(timeout=5)

    assert loaded == [1]
    assert thread.daemon  # không giữ tiến trình API lại khi tắt


def test_preload_does_nothing_when_disabled(settings_override, monkeypatch):
    settings_override({"intent_model.enabled": False})
    monkeypatch.setattr(
        intent_model, "_load", lambda: pytest.fail("không được tải mô hình khi đã tắt")
    )

    assert intent_model.preload() is None


@pytest.mark.parametrize(
    "question",
    [
        "Chuẩn mẫu đo nhiệt độ của đơn vị gồm những thiết bị nào?",
        "Kiểm định van an toàn chỉnh đặt 100 bar thì nên chọn chuẩn nào trong kho?",
        "Trong danh mục chuẩn mẫu có áp kế chuẩn nào dùng được?",
        "Bên mình kiểm định được nhiệt kế không?",
    ],
)
def test_questions_about_the_units_holdings_never_skip_the_registry(monkeypatch, question):
    # Danh mục 877 là nguồn duy nhất biết đơn vị đang có gì: mô hình xếp nhầm vào "văn bản" cũng không được bỏ qua.
    monkeypatch.setattr(
        intent_model,
        "classify",
        lambda q, prev="": intent_model.Intent("van_ban", 0.95, "noi_dung", 0.95),
    )
    called = []
    monkeypatch.setattr(registry_answer, "_resolve", lambda q: called.append(q))
    monkeypatch.setattr(registry_answer, "_focus", lambda q, prior: ())

    registry_answer.plan(question)

    assert called == [question]
