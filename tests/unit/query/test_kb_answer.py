"""Trả lời theo bảng tri thức đã duyệt - query.kb_answer (QTKĐ 1.061, config/kb/QTKD_1.061.json).

Độ tương đồng ngữ nghĩa (bge-m3) được thay bằng hàm giả; 16 câu kiểm thử của Sheet chạy với bge-m3 thật
ở evaluation/kb_eval.py.
"""

import json

import pytest

from core.settings_loader import REPO_ROOT, load_settings
from query import kb_answer

KB_FILE = "config/kb/QTKD_1.061.json"


def _markdown_from_quotes() -> str:
    """Markdown giả chứa đủ nguyên văn của mọi dòng (kiểm tra lúc nạp coi như qua)."""
    data = json.loads((REPO_ROOT / KB_FILE).read_text(encoding="utf-8"))
    return "\n".join(part for f in data["facts"] for part in f["quote"].split("..."))


@pytest.fixture
def kb(settings_override, monkeypatch):
    settings_override(
        {"kb.enabled": True, "kb.allow_draft": True, "kb.files": [KB_FILE], "kb.source": "files"}
    )
    monkeypatch.setattr(kb_answer, "markdown_for", lambda stem: _markdown_from_quotes())
    scores: dict[str, float] = {}
    monkeypatch.setattr(
        kb_answer, "_similarities", lambda text, phrases: [scores.get(p, 0.5) for p in phrases]
    )
    kb_answer.load_kb.cache_clear()
    yield scores
    kb_answer.load_kb.cache_clear()


@pytest.mark.parametrize(
    "question,expected",
    [
        ("Van DN50, 7 MPa", {"dn": 50.0, "pcd": 70.0}),
        ("van DN ≤ 50 ở áp suất lớn hơn 63 bar", {"dn": 50.0, "pcd_gt": 63.0}),
        ("Van DN 100, áp suất chỉnh đặt 50 bar", {"dn": 100.0, "pcd": 50.0}),
        ("van DN 50–65", {"dn": (50.0, 65.0)}),
        ("DN 500 - 600, áp suất 1 400 bar", {"dn": (500.0, 600.0), "pcd": 1400.0}),
        ("đường kính danh nghĩa 80, từ 40 đến 63 bar", {"dn": 80.0, "pcd": (40.0, 63.0)}),
        ("áp suất làm việc 10 bar, chỉnh đặt 70 bar", {"unclear": {"pcd"}}),
        ("van chỉnh đặt 250 kPa", {"pcd": 2.5}),
        ("van có đường kính trong 12 mm", {"bore": 12.0}),
        ("môi chất là chất lỏng không chịu nén", {"incompressible": True}),
        ("van không điều chỉnh được độ chênh áp", {"non_adjustable": True}),
        ("Chu kỳ kiểm định QTKĐ 1.061:2021", {}),
        (
            "van có DN từ 50 đến 65 và áp suất chỉnh đặt lớn hơn 63 bar",
            {"dn": (50.0, 65.0), "pcd_gt": 63.0},
        ),
    ],
)
def test_read_conditions(question, expected):
    assert kb_answer.read_conditions(question)[0] == expected


def test_exact_phrase_answers_from_the_template_with_understanding_line(kb):
    a = kb_answer.try_kb_answer("Chu kỳ kiểm định van an toàn là bao lâu?")
    assert a.behavior == "answer" and a.fact_ids == ["1061-02"]
    assert "Hiểu câu hỏi: QTKĐ 1.061 · Chu kỳ kiểm định" in a.text
    assert "Chu kỳ kiểm định của van an toàn là 12 tháng" in a.text
    assert a.hits[0]["payload"]["text"] == "Chu kỳ kiểm định của Van an toàn là 12 tháng;"
    assert a.hits[0]["payload"]["file_stem"] == "QTKD_1.061_2021_ND_V2_2"


def test_draft_rows_are_not_used_unless_allowed(kb, settings_override):
    settings_override({"kb.allow_draft": False})
    kb_answer.load_kb.cache_clear()
    assert kb_answer.try_kb_answer("Chu kỳ kiểm định van an toàn là bao lâu?") is None


def test_answer_label_says_draft_when_rows_are_not_approved(kb):
    a = kb_answer.try_kb_answer("Chu kỳ kiểm định van an toàn là bao lâu?")
    assert a.text.startswith("**Tra bảng (bản nháp, chưa duyệt)**")


@pytest.mark.parametrize(
    "question,minutes,cell",
    [
        (
            "Thời gian thử thủy tĩnh tối thiểu của van an toàn DN ≤ 50 ở áp suất lớn hơn 63 bar?",
            "3",
            "DN ≤ 50 · Lớn hơn 63 bar",
        ),
        (
            "Van an toàn DN 100, áp suất chỉnh đặt 50 bar, thời gian thử bao lâu?",
            "4",
            "80 < DN ≤ 100 · Lớn hơn 40 đến 63 bar",
        ),
        ("thời gian thử van an toàn DN 65, 7 MPa", "4", "50 < DN ≤ 65 · Lớn hơn 63 bar"),
        (
            "Van an toàn DN 500 đến 600, áp suất chỉnh đặt trên 63 bar, thời gian thử?",
            "24",
            "500 < DN ≤ 600 · Lớn hơn 63 bar",
        ),
    ],
)
def test_lookup_table_cell(kb, question, minutes, cell):
    a = kb_answer.try_kb_answer(question)
    assert a.behavior == "answer" and a.fact_ids == ["1061-16"]
    assert f"là {minutes} phút" in a.text and cell in a.text


def test_lookup_missing_conditions_asks_back_without_guessing(kb):
    a = kb_answer.try_kb_answer("Thử thủy tĩnh van an toàn bao lâu?")
    assert a.behavior == "ask"
    assert "cỡ van DN" in a.text and "áp suất chỉnh đặt" in a.text and "phút" not in a.text


def test_lookup_outside_the_table_says_so(kb):
    a = kb_answer.try_kb_answer(
        "Van an toàn DN 700, áp suất chỉnh đặt 20 bar, thời gian thử bao lâu?"
    )
    assert a.behavior == "out_of_range"
    assert "DN 600" in a.text and "phút" not in a.text.split("DN 600")[0][-40:]


def test_group_without_conditions_gives_the_summary_row(kb):
    a = kb_answer.try_kb_answer("Độ chênh áp cho phép của van an toàn là bao nhiêu?")
    assert a.fact_ids == ["1061-24"]
    assert "0,3 bar" in a.text and "20 %" in a.text and "15 %" in a.text


def test_group_with_a_condition_picks_the_matching_rows(kb):
    a = kb_answer.try_kb_answer(
        "Van an toàn có áp suất chỉnh đặt 2 bar thì độ chênh áp cho phép bao nhiêu?"
    )
    assert a.fact_ids == ["1061-21"]
    assert "0,3 bar" in a.text and "0,6 bar" in a.text


def test_calculation_on_a_given_set_pressure_is_left_to_the_formula_flow(kb):
    assert (
        kb_answer.try_kb_answer(
            "Van an toàn chỉnh đặt 10 bar thì sai số cho phép là bao nhiêu bar?"
        )
        is None
    )
    a = kb_answer.try_kb_answer("Sai số cho phép của áp suất chỉnh đặt van an toàn?")
    assert a.fact_ids == ["1061-18"] and "0,15 bar" in a.text


@pytest.mark.parametrize(
    "question",
    [
        "Chu kỳ kiểm định áp kế lò xo?",  # quy trình khác
        "Chu kỳ kiểm định là bao lâu?",  # không nêu phương tiện
        "Chu kỳ kiểm định van theo QTKĐ 1.159?",  # số hiệu khác thắng chữ "van"
    ],
)
def test_other_or_unknown_procedure_is_not_answered_from_this_table(kb, question):
    assert kb_answer.try_kb_answer(question) is None


@pytest.mark.parametrize(
    "question",
    [
        "Cần để van trong phòng bao lâu trước khi kiểm định?",  # "van" trơn không phải tên quy trình
        "Chu kỳ kiểm định van xả của áp kế pít tông?",
        "Chu kỳ kiểm định đồng hồ đo nước có van một chiều?",
        "Sai số cho phép của áp suất chỉnh đặt?",  # thuật ngữ không còn là tên quy trình
        "Chu kỳ kiểm định van an toàn theo QTKĐ 1.061:2016?",  # năm khác là văn bản khác
        "Chu kỳ kiểm định van an toàn theo TCVN 6165?",
    ],
)
def test_procedure_must_be_named(kb, question):
    assert kb_answer.try_kb_answer(question) is None


def test_similarity_never_answers_it_only_logs_the_candidate(kb):
    kb["chu kỳ"] = 0.99
    why: list[str] = []
    assert kb_answer.try_kb_answer("Van an toàn dùng lâu chưa phải xem lại?", why.append) is None
    assert "gần nhất 1061-02 «chu kỳ» 0.99" in why[-1]


@pytest.mark.parametrize(
    "question",
    [
        "Van an toàn DN 65, chỉnh đặt 70 bar thử ở áp suất bao nhiêu?",  # hỏi áp suất, không hỏi thời gian
        "Độ chênh áp cho phép của van an toàn tính bằng công thức nào?",
        "Vì sao phải quy định độ chênh áp cho phép của van an toàn?",
        "Chu kỳ kiểm định van an toàn không phải là 12 tháng đúng không?",
        "Sai số của áp kế hiện số chuẩn dùng kiểm định van an toàn bằng bao nhiêu phần sai số cho phép của van?",
        "Van an toàn DN 100 áp suất chỉnh đặt 50 bar, chu kỳ kiểm định?",  # điều kiện dòng không dùng
    ],
)
def test_any_unexplained_word_or_number_goes_to_rag(kb, question):
    assert kb_answer.try_kb_answer(question) is None


@pytest.mark.parametrize(
    "question",
    [
        "Theo anh/chị, khái niệm độ chênh áp ở van an toàn được hiểu như thế nào?",
        "Định nghĩa độ chênh áp của van an toàn?",
        "Độ chênh áp của van an toàn là gì?",
    ],
)
def test_definition_question_uses_only_the_definition_row(kb, question):
    assert kb_answer.try_kb_answer(question).fact_ids == ["1061-31"]


def test_definition_question_never_gets_a_value_row(kb):
    assert kb_answer.try_kb_answer("Khái niệm chu kỳ kiểm định của van an toàn?") is None


@pytest.mark.parametrize(
    "question",
    [
        "Van an toàn DN 100 áp suất làm việc 10 bar, chỉnh đặt 70 bar, thời gian thử?",
        "Van an toàn DN 100, áp suất làm việc 50 bar, thời gian thử bao lâu?",
        "Van an toàn DN 50 đến 80, áp suất chỉnh đặt 50 bar, thời gian thử bao lâu?",
        "Van an toàn DN 100, chỉnh đặt 50 bar hay 70 bar, thời gian thử?",
        "Van an toàn DN 100, chỉnh đặt trên 10 bar, thời gian thử bao lâu?",
    ],
)
def test_ambiguous_conditions_ask_back(kb, question):
    a = kb_answer.try_kb_answer(question)
    assert a is None or a.behavior == "ask"
    if a:
        assert "phút" not in a.text.split("Nguồn")[0]


def test_filler_words_never_include_words_that_change_the_meaning():
    fillers = load_settings(REPO_ROOT / "config" / "settings.yaml", {"QDRANT_API_KEY": "x"}).kb
    banned = [
        "không",
        "vì",
        "vì sao",
        "công thức",
        "khái niệm",
        "định nghĩa",
        "chuẩn",
        "áp kế",
        "phần",
    ]
    padded = [f" {f} " for f in fillers.filler_words]
    assert not [(b, f) for b in banned for f in padded if f" {b} " in f]


def test_unknown_parameter_goes_to_rag(kb):
    assert kb_answer.try_kb_answer("Sơ đồ lắp đặt hệ thống chuẩn kiểm định van an toàn?") is None


def test_rows_failing_the_load_checks_are_excluded(kb, monkeypatch):
    md = _markdown_from_quotes().replace("Chu kỳ kiểm định của Van an toàn là 12 tháng;", "")
    monkeypatch.setattr(kb_answer, "markdown_for", lambda stem: md)
    kb_answer.load_kb.cache_clear()
    loaded = kb_answer.load_kb()
    assert "1061-02" not in loaded.facts
    assert any(p.startswith("1061-02:") for p in loaded.problems)
    assert kb_answer.try_kb_answer("Chu kỳ kiểm định van an toàn là bao lâu?") is None


def test_number_in_template_must_come_from_the_quote(kb):
    fact = {
        "fact_id": "x",
        "answer_tpl": "Chu kỳ là 18 tháng (QTKĐ 1.061:2021, mục 7).",
        "quote": "Chu kỳ kiểm định của Van an toàn là 12 tháng;",
        "value_text": "18 tháng",  # cột giá trị không làm bằng chứng: số phải có trong nguyên văn
        "source_ref": "Mục 7",
    }
    assert kb_answer.check_fact(fact, "Chu kỳ kiểm định của Van an toàn là 12 tháng;") == [
        "x: số 18 trong câu trả lời mẫu không có trong nguyên văn"
    ]


def test_lookup_bands_must_not_overlap_or_leave_gaps():
    rows = [
        {"dn_gt": 0, "dn_le": 50, "pcd_gt": 0, "pcd_le": 40},
        {"dn_gt": 0, "dn_le": 50, "pcd_gt": 45, "pcd_le": 1400},
    ]
    assert kb_answer.check_lookup(rows) == ["bảng tra: DN (0, 50] hở hoặc chồng áp suất ở 40 / 45"]


def test_disabled_returns_none(kb, settings_override):
    settings_override({"kb.enabled": False})
    assert kb_answer.try_kb_answer("Chu kỳ kiểm định van an toàn là bao lâu?") is None


def test_approved_rows_return_to_review_when_the_source_document_changes(
    tmp_path, settings_override, monkeypatch
):
    data = json.loads((REPO_ROOT / KB_FILE).read_text(encoding="utf-8"))
    md = _markdown_from_quotes()
    data["facts"] = [dict(f, status="approved") for f in data["facts"] if f["fact_id"] == "1061-02"]
    data["aliases"] = [dict(a, status="approved") for a in data["aliases"]]
    data["doc_hash"] = kb_answer.doc_hash(md)
    path = tmp_path / "kb.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    settings_override(
        {"kb.enabled": True, "kb.allow_draft": False, "kb.files": [str(path)], "kb.source": "files"}
    )
    monkeypatch.setattr(kb_answer, "markdown_for", lambda stem: md)
    kb_answer.load_kb.cache_clear()
    a = kb_answer.try_kb_answer("Chu kỳ kiểm định van an toàn là bao lâu?")
    assert a.text.startswith("**Tra bảng đã duyệt**")
    monkeypatch.setattr(kb_answer, "markdown_for", lambda stem: md + "\nSửa đổi 2026.")
    kb_answer.load_kb.cache_clear()
    assert kb_answer.try_kb_answer("Chu kỳ kiểm định van an toàn là bao lâu?") is None
    assert any("đã đổi" in p for p in kb_answer.load_kb().problems)
    kb_answer.load_kb.cache_clear()


def test_two_different_parameters_go_to_rag(kb):
    # "độ chênh áp" (nhóm) và "mấy lần" (1061-25): hỏi số lần, không phải giới hạn chênh áp.
    q = "Phải tiến hành phép kiểm tra độ chênh áp mấy lần để kiểm tra khả năng tái hoạt động của van?"
    assert kb_answer.try_kb_answer(q) is None


def test_components_of_a_summary_row_give_the_summary(kb):
    q = "Nhiệt độ môi trường, độ ẩm, áp suất khí quyển khi kiểm định van an toàn là gì?"
    a = kb_answer.try_kb_answer(q)
    assert a.fact_ids == ["1061-07"] and "(65 ± 15) %" in a.text and "(20 ± 5) °C" in a.text


def test_excluded_row_keeps_its_phrases_and_sends_the_question_to_rag(kb, monkeypatch):
    md = _markdown_from_quotes().replace("CHÚ THÍCH", "")  # 1061-13 không qua kiểm tra
    monkeypatch.setattr(kb_answer, "markdown_for", lambda stem: md)
    kb_answer.load_kb.cache_clear()
    q = "Ẩm kế dùng trong kiểm định van an toàn có phạm vi đo và sai số cho phép là bao nhiêu?"
    assert "1061-13" not in kb_answer.load_kb().facts
    assert kb_answer.try_kb_answer(q) is None  # không rơi sang 1061-18 "sai số cho phép"


def test_definition_wording_is_read_as_what_is(kb):
    a = kb_answer.try_kb_answer("Độ chênh áp của van an toàn được định nghĩa thế nào?")
    assert a.fact_ids == ["1061-31"]


def test_kb_is_off_by_default():
    """Bảng tri thức chỉ bật khi đạt cổng nghiệm thu (kế hoạch 2026-12-13, bước 3): mặc định phải tắt."""
    path = REPO_ROOT / "config" / "settings.yaml"
    env = {"QDRANT_API_KEY": "x"}
    assert load_settings(path, env).kb.enabled is False
    assert load_settings(path, {**env, "KB_ENABLED": "true"}).kb.enabled is True
