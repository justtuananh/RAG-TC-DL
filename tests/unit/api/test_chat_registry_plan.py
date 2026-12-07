"""Chat dùng kế hoạch sổ đăng ký danh mục 877 thế nào khi câu hỏi nêu mã tài liệu - api.services.chat_stream."""

from api.services import chat_stream
from query.registry_answer import RegistryPlan


def _routed(monkeypatch, routed: bool):
    monkeypatch.setattr(chat_stream, "_routed", lambda message: routed)


def test_document_code_wins_over_a_catalog_deep_plan(monkeypatch):
    # Số trong danh mục có thể là văn bản khác cùng số: câu nêu mã mà kho ghim được thì mã thắng (như trước)
    plan = RegistryPlan(mode="deep", stems=frozenset({"QTKD_1.061_2016"}))
    monkeypatch.setattr(chat_stream.registry_answer, "plan", lambda message, prior: plan)
    _routed(monkeypatch, True)

    assert chat_stream._registry_plan("QTKĐ 1.061 quy định chu kỳ thế nào?", []) is None


def test_standard_selection_keeps_its_list_when_the_question_names_a_code(monkeypatch):
    # K1-24: danh sách chuẩn lọc theo lĩnh vực và dải đo không phụ thuộc số hiệu; chỉ bỏ vùng ghim của danh mục
    plan = RegistryPlan(
        mode="both",
        text="Theo danh mục 877, có **6** chuẩn mẫu ...",
        stems=frozenset({"QTKD_1.160"}),
        catalog_block="...",
        routing_hint="QTKĐ 1.160:2021",
        kind="selection",
    )
    monkeypatch.setattr(chat_stream.registry_answer, "plan", lambda message, prior: plan)
    _routed(monkeypatch, True)

    kept = chat_stream._registry_plan(
        "Cần kiểm định theo QTKĐ 1.160, danh mục có chuẩn nào đáp ứng?", []
    )

    assert kept is not None
    assert kept.text == plan.text and kept.mode == "both"
    assert kept.stems == frozenset() and kept.routing_hint == "" and kept.catalog_block == ""


def test_standard_selection_without_documents_still_searches_when_the_code_is_routed(monkeypatch):
    # Danh mục không nối được văn bản (lệch số hiệu) nhưng router ghim được: vẫn tìm văn bản sau danh sách chuẩn
    plan = RegistryPlan(
        mode="answer", text="Theo danh mục 877 ...", no_document=True, kind="selection"
    )
    monkeypatch.setattr(chat_stream.registry_answer, "plan", lambda message, prior: plan)
    _routed(monkeypatch, True)

    kept = chat_stream._registry_plan(
        "Cần kiểm định theo QTKĐ 1.160, danh mục có chuẩn nào đáp ứng?", []
    )

    assert kept is not None and kept.mode == "both" and not kept.no_document


def test_document_question_replaces_the_user_question_for_search_and_llm():
    plan = RegistryPlan(
        mode="both", text="...", document_question="Yêu cầu chuẩn khi kiểm định Van an toàn?"
    )

    assert (
        chat_stream._document_question("Nên chọn chuẩn nào trong kho?", plan)
        == plan.document_question
    )
    assert chat_stream._document_question("Câu hỏi khác", None) == "Câu hỏi khác"
