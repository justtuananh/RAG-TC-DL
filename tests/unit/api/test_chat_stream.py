"""Chat stream chỉ còn nhánh văn bản: không phân loại intent, ``done`` không có branch/data.

Giữ hành vi nhánh văn bản (SSE sources/delta/done, xử lý mơ hồ thiết bị) và khoá
việc gỡ bộ phân loại intent: module ``query.router`` không còn tồn tại.
"""

from __future__ import annotations

import importlib
import json

import pytest

from api.schemas import ChatRequest
from api.services import chat_stream
from llm.guards import CALCULATION_GUIDE


@pytest.fixture(autouse=True)
def _no_faq(monkeypatch):
    """Bộ câu hỏi - đáp án chỉ bật trong test riêng của nó."""
    monkeypatch.setattr(chat_stream.faq, "try_faq_answer", lambda question: None)


def test_faq_match_answers_first_without_retrieval_or_llm(monkeypatch):
    from query.faq import FaqAnswer

    hit = _hit("BO_HOI_DAP", "Câu hỏi: X là gì?\n\nĐáp án: X là Y.")
    answer = "X là Y theo định nghĩa trong bộ câu hỏi."
    monkeypatch.setattr(chat_stream.faq, "try_faq_answer", lambda q: FaqAnswer(answer, [hit]))
    sleeps: list[float] = []
    monkeypatch.setattr(chat_stream.time, "sleep", sleeps.append)

    def fail(*args, **kwargs):
        raise AssertionError("không được truy xuất hay gọi LLM")

    monkeypatch.setattr("retrieval.retriever.retrieve", fail)
    monkeypatch.setattr("llm.generator.stream_ollama", fail)

    events = _events(list(chat_stream.chat_stream_events(ChatRequest(message="X là gì?"), None)))

    faq_cfg = chat_stream.get_settings().faq
    deltas = [e["text"] for e in events if e["type"] == "delta"]
    assert len(deltas) > 1 and events[-1]["type"] == "done"
    assert "".join(deltas) == events[-1]["answer"]
    assert sleeps[0] == faq_cfg.answer_delay_s
    if faq_cfg.show_sources:
        assert events[-1]["answer"] == answer + " [1]"
        assert events[-1]["sources"][0]["file_stem"] == "BO_HOI_DAP"
    else:
        assert events[-1]["answer"] == answer
        assert events[-1]["sources"] == []
        assert all(e["type"] != "sources" for e in events)


def _events(events) -> list[dict]:
    return [json.loads(line[6:]) for line in events if line.startswith("data: ")]


def _hit(file_stem: str, text: str, *, parent: str | None = None) -> dict:
    item = {
        "payload": {
            "file_stem": file_stem,
            "section_path": "6 Tiến hành",
            "kind": "paragraph",
            "text": text,
        },
        "rerank_score": 0.9,
    }
    if parent is not None:
        item["parent_payload"] = {"text": parent}
    return item


def test_done_event_has_only_text_fields(monkeypatch):
    monkeypatch.setattr(
        "retrieval.retriever.retrieve",
        lambda *a, **k: [_hit("QTKD_1.061", "Sai số cho phép là 0,5 %.")],
    )
    monkeypatch.setattr(
        "llm.generator.stream_ollama", lambda messages: iter(["Sai số là 0,5 % [1]"])
    )

    events = _events(list(chat_stream.chat_stream_events(ChatRequest(message="Sai số?"), None)))

    assert [event["type"] for event in events] == ["status", "sources", "status", "delta", "done"]
    done = events[-1]
    assert set(done) == {"type", "answer", "sources"}
    assert done["answer"].startswith("Sai số là 0,5 % [1]\n\nNguồn:\n- [1] QTKD_1.061")
    assert done["sources"][0]["file_stem"] == "QTKD_1.061"


def test_empty_retrieval_done_has_no_data_branch(monkeypatch):
    monkeypatch.setattr("retrieval.retriever.retrieve", lambda *a, **k: [])

    events = _events(list(chat_stream.chat_stream_events(ChatRequest(message="hỏi"), None)))

    assert events == [
        {"type": "status", "text": "⏳ Đang nhúng câu hỏi (embedding)…"},
        {
            "type": "done",
            "answer": "Không tìm thấy thông tin liên quan trong tài liệu QTKĐ.",
            "sources": [],
        },
    ]


def test_calculation_guard_returns_refusal_before_retrieval(monkeypatch):
    def _boom(*a, **k):  # pragma: no cover - không được gọi
        raise AssertionError("retrieve không được gọi khi câu hỏi là tính toán")

    monkeypatch.setattr("retrieval.retriever.retrieve", _boom)

    events = _events(
        list(chat_stream.chat_stream_events(ChatRequest(message="tính giúp 2 + 3 = ?"), None))
    )

    assert events == [{"type": "done", "answer": CALCULATION_GUIDE, "sources": []}]


def test_intent_router_module_is_gone():
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("query.router")


def test_refusal_with_available_source_tries_verified_quote(monkeypatch):
    from query import extractive

    monkeypatch.setattr(
        chat_stream.retriever, 'retrieve', lambda *a, **k: [_hit('A', 'Chất lỏng cần thay.')]
    )
    monkeypatch.setattr(chat_stream, '_object_out_of_scope', lambda *a: False)
    monkeypatch.setattr(
        chat_stream.generator, 'stream_ollama', lambda *a: iter([chat_stream.REFUSAL_SENTENCE])
    )
    calls = []

    def quoted(*args, **kwargs):
        calls.append(kwargs)
        return 'Chất lỏng cần thay. [1]'

    monkeypatch.setattr(extractive, 'answer', quoted)
    events = _events(chat_stream.chat_stream_events(ChatRequest(message='Chất lỏng?'), None))
    assert calls == [{'allow_single': True, 'replaces_refusal': True}]
    assert events[-1]['answer'].startswith('Chất lỏng cần thay. [1]')


def test_extractive_multi_document_skips_llm_and_preserves_sources(monkeypatch):
    from query import extractive, multi_document

    hits = [_hit('A', 'Giới hạn 8 bar.'), _hit('B', 'Giới hạn 9 bar.')]
    monkeypatch.setattr(chat_stream.retriever, 'retrieve', lambda *a, **k: hits)
    monkeypatch.setattr(chat_stream, '_object_out_of_scope', lambda *a: False)
    monkeypatch.setattr(
        chat_stream, '_document_plan', lambda *a: multi_document.group_by_document(['A', 'B'])
    )
    monkeypatch.setattr(
        extractive,
        'answer',
        lambda *a: '- **A**: Giới hạn 8 bar. [1]\n- **B**: Giới hạn 9 bar. [2]',
    )

    def fail(*args):
        raise AssertionError('extractive answers must not call LLM')

    monkeypatch.setattr(chat_stream.generator, 'stream_ollama', fail)
    events = _events(chat_stream.chat_stream_events(ChatRequest(message='Giới hạn?'), None))
    assert events[-1]['type'] == 'done'
    assert 'Giới hạn 8 bar. [1]' in events[-1]['answer']
    assert len(events[-1]['sources']) == 2


def test_generic_device_question_answers_every_type(data_db, monkeypatch):
    from db.models import DeviceType, Procedure

    session, _ = data_db
    h3000 = DeviceType(name_vi="Áp kế píttông kiểu H3000", aliases=["h3000"])
    standard = DeviceType(name_vi="Áp kế píttông tiêu chuẩn", aliases=[])
    session.add_all([h3000, standard])
    session.flush()
    session.add_all(
        [
            Procedure(number="1.071", year=2022, device_type_id=h3000.id),
            Procedure(number="1.159", year=2021, device_type_id=standard.id),
        ]
    )
    session.commit()

    captured: dict = {}

    def fake_retrieve(message, *args, **kwargs):
        captured["query"] = message
        return [
            _hit("QTKD_1.159_2021_ND_FINAL", "phạm vi đo (-0,1 đến 100) MPa"),
            _hit("QTKD_1.071_2022_FINAL", "phạm vi đo từ 10 bar đến 700 bar"),
        ]

    def fake_stream(messages):
        captured["messages"] = messages
        return iter(["- Áp kế píttông tiêu chuẩn: (-0,1 đến 100) MPa [1]"])

    monkeypatch.setattr("retrieval.retriever.retrieve", fake_retrieve)
    monkeypatch.setattr("llm.generator.stream_ollama", fake_stream)

    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(message="Áp kế pít tông có phạm vi đo bao nhiêu?"), session
            )
        )
    )
    done = events[-1]

    assert "1.071" in captured["query"] and "1.159" in captured["query"]
    assert "KHÔNG chọn một loại" in captured["messages"][-1]["content"]
    assert done["answer"].startswith("Câu hỏi chưa nêu rõ loại **áp kế píttông** nào.")
    assert "Áp kế píttông kiểu H3000 (QTKĐ 1.071)" in done["answer"]
    assert "Áp kế píttông tiêu chuẩn (QTKĐ 1.159)" in done["answer"]
    assert set(done) == {"type", "answer", "sources"}


def test_source_quote_carries_the_formula_a_definition_refers_to(monkeypatch):
    definition = "$A_{0s}$ là diện tích hiệu dụng của píttông chuẩn, m2;"
    formula = "| $P_{s,i} = \\frac{F}{A_{0s}}$ |  |\n| --- | --- |"
    parent = "\n\n".join(
        ["Áp suất chuẩn được tính theo công thức sau:", formula, "trong đó:", definition]
    )
    monkeypatch.setattr(
        "retrieval.retriever.retrieve",
        lambda *a, **k: [
            {
                "payload": {
                    "file_stem": "QTKD_1.159",
                    "section_path": "6.3.2 Xác định diện tích hiệu dụng",
                    "kind": "paragraph",
                    "text": definition,
                },
                "anchor_texts": [definition],
                "parent_payload": {"text": parent},
                "rerank_score": 0.9,
            }
        ],
    )
    monkeypatch.setattr("llm.generator.stream_ollama", lambda messages: iter(["A0s [1]"]))

    events = _events(list(chat_stream.chat_stream_events(ChatRequest(message="Diện tích?"), None)))

    source = events[-1]["sources"][0]
    assert source["child_text"] == definition
    assert formula in source["quote"]
    assert source["quote"].endswith(definition)


# ── Nhánh văn bản giữ nguyên (port từ test_chat_router_routes.py) ────────────


def test_text_branch_unchanged(monkeypatch):
    """Câu hỏi thường đi thẳng nhánh văn bản: SSE có sources + delta, done có câu trả lời."""
    monkeypatch.setattr(
        "retrieval.retriever.retrieve",
        lambda *a, **k: [_hit("QTKD_1.061", "Sai số cho phép là 0,5 %.")],
    )
    monkeypatch.setattr(
        "llm.generator.stream_ollama", lambda messages: iter(["Sai số là 0,5 % [1]"])
    )
    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(message="Sai số cho phép là bao nhiêu?"), None
            )
        )
    )
    types = [event["type"] for event in events]
    assert "sources" in types and "delta" in types
    done = events[-1]
    assert done["type"] == "done"
    assert done["answer"].startswith("Sai số là 0,5 % [1]\n\nNguồn:\n- [1] QTKD_1.061")
    assert done["sources"][0]["file_stem"] == "QTKD_1.061"


def test_text_branch_uses_unchanged_retrieve_pipeline(monkeypatch):
    """Nhánh văn bản gọi đúng phễu retrieve của production: ``retrieve()`` trần.

    Độ rộng phễu đọc từ settings.retrieval nên API không truyền top_k/top_n; test
    khóa đúng lời gọi đó (không hồi quy).
    """
    captured: dict = {}

    def fake_retrieve(message, *args, **kwargs):
        captured["message"] = message
        captured["kwargs"] = kwargs
        return []

    monkeypatch.setattr("retrieval.retriever.retrieve", fake_retrieve)
    list(chat_stream.chat_stream_events(ChatRequest(message="Sai số cho phép là bao nhiêu?"), None))
    assert captured["kwargs"] == {}


# ── Câu hỏi nêu loại thiết bị chung chung (khớp nhiều QTKĐ) ───────────────────

GENERIC_PISTON_QUESTION = "Áp kế pít tông có phạm vi đo và cấp chính xác là bao nhiêu?"


@pytest.fixture
def piston_procedures(data_factory):
    """Thêm hai loại áp kế píttông, mỗi loại một QTKĐ, như kho thật (1.071 và 1.159)."""
    from db.models import DeviceType, Procedure

    factory, _ = data_factory
    session = factory()
    try:
        h3000 = DeviceType(name_vi="Áp kế píttông kiểu H3000", aliases=["h3000"])
        standard = DeviceType(name_vi="Áp kế píttông tiêu chuẩn", aliases=[])
        session.add_all([h3000, standard])
        session.flush()
        session.add_all(
            [
                Procedure(number="1.071", year=2022, device_type_id=h3000.id),
                Procedure(number="1.159", year=2021, device_type_id=standard.id),
            ]
        )
        session.commit()
        yield session
    finally:
        session.close()


def test_ambiguous_device_question_answers_text_branch(piston_procedures, monkeypatch):
    """Câu hỏi nêu loại thiết bị chung chung vẫn được trả lời ở nhánh văn bản.

    Bộ phân loại intent/data đã gỡ nên không còn nhánh số liệu trả bảng của một
    QTKĐ; ``done`` chỉ còn trường văn bản (không ``branch``/``data``).
    """
    monkeypatch.setattr(
        "retrieval.retriever.retrieve",
        lambda *a, **k: [_hit("QTKD_1.159_2021_ND_FINAL", "phạm vi đo (-0,1 đến 100) MPa")],
    )
    monkeypatch.setattr(
        "llm.generator.stream_ollama",
        lambda messages: iter(["- Áp kế píttông tiêu chuẩn: (-0,1 đến 100) MPa [1]"]),
    )
    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(message=GENERIC_PISTON_QUESTION), piston_procedures
            )
        )
    )
    done = events[-1]
    assert done["type"] == "done"
    assert set(done) == {"type", "answer", "sources"}
    assert done["answer"].startswith("Câu hỏi chưa nêu rõ loại **áp kế píttông** nào.")
    assert "(-0,1 đến 100) MPa [1]" in done["answer"]
    assert done["sources"][0]["file_stem"] == "QTKD_1.159_2021_ND_FINAL"


def test_specific_device_question_has_no_ambiguity_preface(piston_procedures, monkeypatch):
    monkeypatch.setattr(
        "retrieval.retriever.retrieve",
        lambda *a, **k: [_hit("QTKD_1.071_2022_FINAL", "phạm vi đo từ 10 bar đến 700 bar")],
    )
    monkeypatch.setattr(
        "llm.generator.stream_ollama", lambda messages: iter(["10 bar đến 700 bar [1]"])
    )
    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(message="Áp kế píttông kiểu H3000 có phạm vi đo bao nhiêu?"),
                piston_procedures,
            )
        )
    )
    done = events[-1]
    assert done["answer"].startswith(
        "10 bar đến 700 bar [1]\n\nNguồn:\n- [1] QTKD_1.071_2022_FINAL"
    )


def test_done_answer_shows_the_source_formula_verbatim(monkeypatch):
    """7b thêm \\left( \\right) khi chép công thức; câu trả lời cuối phải là bản của nguồn."""
    source = r"M = P \times A_{0} \times (1 + \frac{\rho_{a}}{\rho_{Mt}})"
    monkeypatch.setattr(
        "retrieval.retriever.retrieve",
        lambda *a, **k: [_hit("QTKD_1.159_2021_ND_FINAL", f"Theo công thức: ${source}$")],
    )
    rewritten = r"\[ M = P \times A_{0} \times \left(1 + \frac{\rho_{a}}{\rho_{Mt}}\right) \] [1]"
    monkeypatch.setattr("llm.generator.stream_ollama", lambda messages: iter([rewritten]))
    events = _events(
        list(
            chat_stream.chat_stream_events(ChatRequest(message="Công thức tính M của 1.159?"), None)
        )
    )
    done = events[-1]
    assert done["answer"].startswith(f"$${source}$$ [1]\n\nNguồn:")


def test_unique_typed_table_cell_answers_without_device_ambiguity_or_generation(
    piston_procedures, monkeypatch, settings_override
):
    settings_override({'llm.multi_document.extractive_enabled': True})
    table = (
        'Bảng 7 - Thời gian quay tự do\n\nĐơn vị: min\n\n'
        '| Giới hạn đo, / MPa | Cấp chính xác (%) |  |\n'
        '| --- | --- | --- |\n|  | 0,03 | 0,1 |\n| Từ 0 đến 6 | 7 | 2 |'
    )
    monkeypatch.setattr(
        chat_stream.retriever,
        'retrieve',
        lambda *a, **k: [
            _hit('QTKD_1.071_2022_FINAL', 'Không có bảng phù hợp.'),
            _hit('QTKD_1.159_2021_ND_FINAL', table),
        ],
    )
    monkeypatch.setattr(chat_stream, '_object_out_of_scope', lambda *a: False)
    monkeypatch.setattr(
        chat_stream.generator,
        'stream_ollama',
        lambda *a: (_ for _ in ()).throw(AssertionError('unique cell should answer directly')),
    )
    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(
                    message='Áp kế píttông cấp chính xác 0,03, giới hạn đo trên 4 MPa, thời gian quay tự do ít nhất bao nhiêu phút?'
                ),
                piston_procedures,
            )
        )
    )
    done = events[-1]
    assert '**7 min**' in done['answer'] and '[2]' in done['answer']
    assert 'Câu hỏi chưa nêu rõ' not in done['answer']
    assert any(event['type'] == 'delta' and '**7 min**' in event['text'] for event in events)


def test_unit_conversion_done_without_retrieval_or_llm(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Đổi đơn vị không gọi truy hồi hay mô hình.')

    monkeypatch.setattr('retrieval.retriever.retrieve', forbidden)
    monkeypatch.setattr('llm.generator.stream_ollama', forbidden)
    monkeypatch.setattr('query.chat_calc.try_calc', forbidden)
    events = _events(
        list(chat_stream.chat_stream_events(ChatRequest(message='Quy đổi 700 bar sang MPa.'), None))
    )
    assert len(events) == 1 and events[0]['type'] == 'done'
    assert '70 MPa' in events[0]['answer'] and events[0]['sources'] == []


def test_van_calculation_attaches_source_without_model_arithmetic(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Kết quả số không qua mô hình.')

    monkeypatch.setattr('llm.generator.stream_ollama', forbidden)
    monkeypatch.setattr(
        'retrieval.retriever.retrieve',
        lambda q: [
            _hit(
                'QTKD_1.061',
                'Sai số áp suất chỉnh đặt bằng ± 3% áp suất chỉnh đặt nhưng không nhỏ hơn ± 0,15 bar.',
            )
        ],
    )
    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(
                    message='Van an toàn chỉnh đặt 40 bar mở ở 42 bar thì sai số tương đối là bao nhiêu?'
                ),
                None,
            )
        )
    )
    assert len(events) == 1 and events[0]['type'] == 'done'
    assert '5 %' in events[0]['answer'] and 'Không đạt' in events[0]['answer']
    assert events[0]['sources'][0]['file_stem'] == 'QTKD_1.061'


def test_calc_follow_up_cites_the_formula_document(monkeypatch):
    """Lượt chỉ bổ sung số liệu: ngữ cảnh và nguồn lấy từ tài liệu chứa công thức đã duyệt, theo câu đã ghép."""
    from query.chat_calc import CalcOutcome

    asked = 'Tính áp suất thủy tĩnh của cột chất lỏng'
    numbers = 'khối lượng riêng 1000 kg/m3, g 9.80665 m/s2, chiều cao 500 mm'
    merged = asked + '\n' + numbers
    outcome = CalcOutcome(
        'answer',
        block='KẾT QUẢ TÍNH: 4903,325 Pa',
        summary='• Áp suất thủy tĩnh → 4903,325 Pa',
        results=[{'formula': {'source': {'document_id': 'T09'}}}],
        question=merged,
    )
    monkeypatch.setattr(chat_stream.chat_calc, 'try_calc', lambda *a, **k: outcome)

    def whole_corpus(*args, **kwargs):
        raise AssertionError('Kết quả tính không tìm nguồn trên toàn kho theo câu chỉ có số.')

    pinned = []

    def retrieve_pinned(query, stems, *a, **k):
        pinned.append((query, list(stems)))
        return [_hit('T09', 'Áp suất thủy tĩnh: p = ρ·g·h')]

    monkeypatch.setattr(chat_stream.retriever, 'retrieve', whole_corpus)
    monkeypatch.setattr(chat_stream.retriever, 'retrieve_pinned', retrieve_pinned)
    monkeypatch.setattr(chat_stream, '_object_out_of_scope', lambda *a: False)
    questions = []

    def llm(messages, *a, **k):
        questions.append(messages[-1]['content'])
        return iter(['Áp suất thủy tĩnh p = 4903,325 Pa [1]'])

    monkeypatch.setattr(chat_stream.generator, 'stream_ollama', llm)
    history = [
        {'role': 'user', 'content': asked},
        {
            'role': 'assistant',
            'content': 'Chưa đủ số liệu để tính theo công thức «Áp suất thủy tĩnh».',
        },
    ]
    events = _events(
        chat_stream.chat_stream_events(ChatRequest(message=numbers, history=history), None)
    )
    assert pinned == [(merged, ['T09'])]
    assert asked in questions[0]
    assert '4903,325' in events[-1]['answer']
    assert {s['file_stem'] for s in events[-1]['sources']} == {'T09'}


def test_recheck_answer_is_deterministic(monkeypatch, settings_override):
    settings_override({"calc.phieu.enabled": False})
    """Báo tính sai: trả kết quả của bộ tính, không qua model (model hay nhận số người dùng nêu là đúng)."""
    from query.chat_calc import CalcOutcome

    outcome = CalcOutcome(
        'answer',
        block='KẾT QUẢ TÍNH:\n• Áp suất thủy tĩnh → kết quả = 4903,325 Pa',
        summary='• Áp suất thủy tĩnh → kết quả = 4903,325 Pa',
        results=[{'formula': {'source': {'document_id': 'T09'}}}],
        question='Tính áp suất ...\nSai rồi, phải là 4903325 Pa',
        recheck=True,
    )
    monkeypatch.setattr(chat_stream.chat_calc, 'try_calc', lambda *a, **k: outcome)

    def forbidden(*a, **k):
        raise AssertionError('Lượt tính lại không qua model.')

    monkeypatch.setattr(chat_stream.generator, 'stream_ollama', forbidden)
    monkeypatch.setattr(
        chat_stream.retriever,
        'retrieve_pinned',
        lambda q, stems, *a, **k: [_hit('T09', 'p = ρ·g·h'), _hit('X', 'y')],
    )
    events = _events(
        chat_stream.chat_stream_events(ChatRequest(message='Sai rồi, phải là 4903325 Pa'), None)
    )
    assert len(events) == 1 and '4903,325 Pa' in events[0]['answer']
    assert [s['file_stem'] for s in events[0]['sources']] == ['T09']


def test_sse_fixes_degree_signs_in_text_and_answer_but_not_sources():
    import json

    from api.services.chat_stream import _sse

    line = _sse(
        {
            "type": "done",
            "answer": "Từ 35 oC",
            "text": "20 ºC",
            "sources": [{"parent_text": "35 oC"}],
        }
    )
    event = json.loads(line[len("data: ") :])

    assert event["answer"] == "Từ 35 °C"
    assert event["text"] == "20 °C"
    assert event["sources"] == [{"parent_text": "35 oC"}]


def test_sources_payload_fixes_degree_signs_for_hits_that_skip_the_retriever():
    from api.services.chat_stream import _build_sources_payload

    hit = {
        "payload": {
            "text": "Đo 20 oC",
            "file_stem": "QTKĐ_1.021_2014",
            "section_path": "1",
            "kind": "paragraph",
        },
        "rerank_score": 1.0,
    }

    [source] = _build_sources_payload([hit])

    assert "oC" not in source["child_text"]
    assert "20 °C" in source["child_text"]


def _pending_formula():
    return {
        "id": "abc123",
        "status": "pending_review",
        "source": {"file": "QTHC_1.025.docx", "document_id": "QTHC_1.025 (bản 2)"},
        "proposal": {"title": "Giá trị trung bình [x̄c] (1)"},
    }


def test_admin_gets_a_link_to_the_unapproved_formula(monkeypatch):
    monkeypatch.setattr("retrieval.retriever.retrieve", lambda *a, **k: [])
    monkeypatch.setattr(
        chat_stream.chat_calc, "pending_matches", lambda m, **k: [_pending_formula()]
    )

    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(message="tính giúp 2 + 3 = ?"), None, is_admin=True
            )
        )
    )

    answer = events[-1]["answer"]
    assert events[-1]["type"] == "done" and events[-1]["sources"] == []
    assert "chờ phê duyệt" in answer
    assert (
        "[Giá trị trung bình (x̄c) (1)](#cong-thuc/QTHC_1.025%20%28b%E1%BA%A3n%202%29/abc123)"
        in answer
    )
    assert "QTHC_1.025.docx" in answer


def test_viewer_gets_the_guide_without_links(monkeypatch):
    monkeypatch.setattr("retrieval.retriever.retrieve", lambda *a, **k: [])
    monkeypatch.setattr(
        chat_stream.chat_calc, "pending_matches", lambda m, **k: [_pending_formula()]
    )

    events = _events(
        list(chat_stream.chat_stream_events(ChatRequest(message="tính giúp 2 + 3 = ?"), None))
    )

    assert events == [{"type": "done", "answer": CALCULATION_GUIDE, "sources": []}]


def test_admin_without_pending_match_gets_the_guide(monkeypatch):
    monkeypatch.setattr("retrieval.retriever.retrieve", lambda *a, **k: [])
    monkeypatch.setattr(chat_stream.chat_calc, "pending_matches", lambda m, **k: [])

    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(message="tính giúp 2 + 3 = ?"), None, is_admin=True
            )
        )
    )

    assert events == [{"type": "done", "answer": CALCULATION_GUIDE, "sources": []}]


SCREEN_Q = (
    "Theo QTKĐ 1.021:2014, giá trị nhiệt độ chuẩn trung bình là bao nhiêu khi lần lượt thu được "
    "các giá trị tại các lần đo khác nhau là: 10.2, 10.3, 10.4, 10.2, 10.1?"
)
GREEK_Q = "Cho δmax=0.2;δmin=0.1.Tính giá trị γ?"


def _gamma() -> dict:
    return {
        "id": "F037",
        "revision": 1,
        "status": "approved",
        "source": {"file": "QTKD_1.042_2009.docx", "section": "6.3.2.4", "document_id": "D1042"},
        "proposal": {
            "title": "Độ lặp lại γ (2)",
            "expression": "delta_max-delta_min",
            "unit": "%",
            "variables": [
                {"key": "delta_max", "label": "Sai số tương đối lớn nhất", "unit": "%"},
                {"key": "delta_min", "label": "Sai số tương đối nhỏ nhất", "unit": "%"},
            ],
            "conditions": [],
        },
    }


class GammaRegistry:
    def __init__(self, formulas):
        self.formulas = formulas

    def approved(self):
        return self.formulas

    def pending(self):
        return []

    def compute(self, fid, revision, inputs, confirmations):
        from decimal import Decimal

        value = Decimal(inputs["delta_max"]["value"]) - Decimal(inputs["delta_min"]["value"])
        return {"status": "ok", "value": str(value), "unit": "%"}


def _forbid_model(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Phép tính tất định không gọi mô hình.")

    monkeypatch.setattr("llm.generator.chat_once", forbidden)
    monkeypatch.setattr("llm.generator.stream_ollama", forbidden)


def test_mean_question_is_answered_without_the_model(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Trung bình cộng không gọi truy hồi hay mô hình.")

    monkeypatch.setattr("retrieval.retriever.retrieve", forbidden)
    monkeypatch.setattr("llm.generator.stream_ollama", forbidden)
    events = _events(chat_stream.chat_stream_events(ChatRequest(message=SCREEN_Q), None))
    assert len(events) == 1 and events[0]["type"] == "done"
    assert "**10,24**" in events[0]["answer"] and "10,4 " not in events[0]["answer"]


def _temperature_mean() -> dict:
    return {
        "id": "F-k",
        "revision": 1,
        "status": "approved",
        "source": {
            "file": "QTKĐ_1.021_2014_3.docx",
            "section": "5.3",
            "document_id": "QTKĐ_1.021_2014_3",
        },
        "proposal": {
            "title": "Giá trị nhiệt độ chuẩn trung bình t̄c (3) - QTKĐ 1.021",
            "expression": "mean(t_ci)",
            "unit": "°C",
            "variables": [
                {
                    "key": "t_ci",
                    "label": "tci - giá trị nhiệt độ chuẩn tại lần đo thứ i",
                    "unit": "°C",
                    "kind": "series",
                }
            ],
            "conditions": [],
        },
    }


class MeanRegistry:
    def __init__(self, formulas):
        self.formulas, self.calls = formulas, []

    def approved(self):
        return self.formulas

    def pending(self):
        return []

    def compute(self, fid, revision, inputs, confirmations):
        self.calls.append(fid)
        return {"status": "ok", "value": "10.24", "unit": "°C"}


def test_approved_mean_formula_of_the_named_document_wins_over_basic_calc(
    monkeypatch, settings_override
):
    settings_override({"calc.phieu.enabled": False})
    """Không patch basic_calc: câu trung bình nêu QTKĐ 1.021 đi qua công thức đã duyệt của văn bản đó."""
    registry = MeanRegistry([_temperature_mean()])
    monkeypatch.setattr(chat_stream.chat_calc, "Registry", lambda: registry)
    monkeypatch.setattr(
        chat_stream.chat_calc.router,
        "route_files",
        lambda q: frozenset({"QTKĐ_1.021_2014_3"}),
    )
    monkeypatch.setattr(
        "llm.generator.chat_once",
        lambda *a, **k: json.dumps(
            {"F1": {"t_ci": {"value": ["10.2", "10.3", "10.4", "10.2", "10.1"], "unit": "°C"}}}
        ),
    )

    def whole_corpus(*args, **kwargs):
        raise AssertionError("Kết quả tính tìm nguồn trong tài liệu của công thức.")

    monkeypatch.setattr(chat_stream.retriever, "retrieve", whole_corpus)
    monkeypatch.setattr(
        chat_stream.retriever,
        "retrieve_pinned",
        lambda query, stems, *a, **k: [
            _hit("QTKĐ_1.021_2014_3", "Giá trị trung bình t̄c = Σ tci / n")
        ],
    )
    monkeypatch.setattr(chat_stream, "_object_out_of_scope", lambda *a: False)
    contexts: list[str] = []

    def llm(messages, *a, **k):
        contexts.append("\n".join(m["content"] for m in messages))
        return iter(["t̄c = 10,24 °C [1]"])

    monkeypatch.setattr(chat_stream.generator, "stream_ollama", llm)
    events = _events(chat_stream.chat_stream_events(ChatRequest(message=SCREEN_Q), None))

    assert registry.calls == ["F-k"]
    assert "KẾT QUẢ TÍNH" in contexts[0] and "10,24" in contexts[0]
    assert "10,24" in events[-1]["answer"] and "Trung bình cộng" not in events[-1]["answer"]
    assert [s["file_stem"] for s in events[-1]["sources"]] == ["QTKĐ_1.021_2014_3"]


def test_mean_question_without_approved_formula_falls_back_to_basic_calc(monkeypatch):
    _forbid_model(monkeypatch)
    monkeypatch.setattr(chat_stream.chat_calc, "Registry", lambda: MeanRegistry([]))

    def forbidden(*args, **kwargs):
        raise AssertionError("Trung bình cộng không gọi truy hồi.")

    monkeypatch.setattr("retrieval.retriever.retrieve", forbidden)
    events = _events(chat_stream.chat_stream_events(ChatRequest(message=SCREEN_Q), None))

    assert len(events) == 1 and events[0]["type"] == "done"
    assert "**10,24**" in events[0]["answer"] and "#cong-thuc/" not in events[0]["answer"]


def test_admin_gets_the_basic_mean_and_the_pending_formula_link(monkeypatch):
    _forbid_model(monkeypatch)
    monkeypatch.setattr(chat_stream.chat_calc, "Registry", lambda: MeanRegistry([]))
    monkeypatch.setattr(
        chat_stream.chat_calc, "pending_matches", lambda m, **k: [_pending_formula()]
    )

    events = _events(
        chat_stream.chat_stream_events(ChatRequest(message=SCREEN_Q), None, is_admin=True)
    )

    answer = events[-1]["answer"]
    assert "**10,24**" in answer and "chờ phê duyệt" in answer and "#cong-thuc/" in answer


def test_greek_question_reaches_the_approved_formula(monkeypatch, settings_override):
    settings_override({"calc.phieu.enabled": False})
    _forbid_model(monkeypatch)
    monkeypatch.setattr(chat_stream.chat_calc, "Registry", lambda: GammaRegistry([_gamma()]))

    def whole_corpus(*args, **kwargs):
        raise AssertionError("Kết quả tính tìm nguồn trong tài liệu của công thức.")

    monkeypatch.setattr(chat_stream.retriever, "retrieve", whole_corpus)
    monkeypatch.setattr(
        chat_stream.retriever,
        "retrieve_pinned",
        lambda query, stems, *a, **k: [_hit("D1042", "γ = δmax − δmin")],
    )
    monkeypatch.setattr(chat_stream, "_object_out_of_scope", lambda *a: False)
    prompts: list[str] = []
    contexts: list[str] = []

    def llm(messages, *a, **k):
        prompts.append(messages[-1]["content"])
        contexts.append("\n".join(m["content"] for m in messages))
        return iter(["γ = 0,1 % [1]"])

    monkeypatch.setattr(chat_stream.generator, "stream_ollama", llm)
    events = _events(chat_stream.chat_stream_events(ChatRequest(message=GREEK_Q), None))
    assert events[-1]["answer"] != CALCULATION_GUIDE
    # Khối kết quả nằm trong ngữ cảnh; bản tóm tắt đã xác minh nằm ở lượt người dùng cuối.
    assert "KẾT QUẢ TÍNH" in contexts[0] and "0,1 %" in contexts[0]
    assert "Bộ tính đã tính sẵn" in prompts[0] and "0,1 %" in prompts[0]


def test_greek_question_without_approved_formula_still_guides(monkeypatch):
    _forbid_model(monkeypatch)
    monkeypatch.setattr(chat_stream.chat_calc, "Registry", lambda: GammaRegistry([]))
    events = _events(chat_stream.chat_stream_events(ChatRequest(message=GREEK_Q), None))
    assert events[-1]["answer"] == CALCULATION_GUIDE


def test_mean_modifier_question_reaches_the_approved_gamma_formula(monkeypatch, settings_override):
    settings_override({"calc.phieu.enabled": False})
    """I1: "sai số trung bình lớn nhất/nhỏ nhất" là bổ ngữ; basic_calc không trả trung bình 0,15 %."""
    monkeypatch.setattr(chat_stream.chat_calc, "Registry", lambda: GammaRegistry([_gamma()]))
    monkeypatch.setattr(
        "llm.generator.chat_once",
        lambda *a, **k: json.dumps(
            {
                "F1": {
                    "delta_max": {"value": "0.2", "unit": "%"},
                    "delta_min": {"value": "0.1", "unit": "%"},
                }
            }
        ),
    )
    monkeypatch.setattr(
        chat_stream.retriever,
        "retrieve_pinned",
        lambda query, stems, *a, **k: [_hit("D1042", "γ = δmax − δmin")],
    )
    monkeypatch.setattr(chat_stream, "_object_out_of_scope", lambda *a: False)
    contexts: list[str] = []

    def llm(messages, *a, **k):
        contexts.append("\n".join(m["content"] for m in messages))
        return iter(["γ = 0,1 % [1]"])

    monkeypatch.setattr(chat_stream.generator, "stream_ollama", llm)
    question = "Tính γ, biết sai số trung bình lớn nhất và nhỏ nhất lần lượt là 0,2 và 0,1 %"
    events = _events(chat_stream.chat_stream_events(ChatRequest(message=question), None))
    assert "Trung bình cộng" not in events[-1]["answer"] and "0,15" not in events[-1]["answer"]
    assert "KẾT QUẢ TÍNH" in contexts[0] and "0,1 %" in contexts[0]


# --- Chế độ Tính toán: chỉ bộ tính, không tra tài liệu ---


def test_chat_request_mode_defaults_to_auto_and_is_validated():
    from pydantic import ValidationError

    assert ChatRequest(message="x").mode == "auto"
    assert ChatRequest(message="x", mode="calc").mode == "calc"
    with pytest.raises(ValidationError):
        ChatRequest(message="x", mode="tinh")


def _forbid_document_answers(monkeypatch):
    def forbidden(*a, **k):
        raise AssertionError("Chế độ Tính toán không trả lời bằng tài liệu.")

    monkeypatch.setattr(chat_stream.faq, "try_faq_answer", forbidden)
    monkeypatch.setattr(chat_stream, "_registry_plan", forbidden)
    monkeypatch.setattr(chat_stream.doc_catalog, "try_catalog_answer", forbidden)
    monkeypatch.setattr(chat_stream.doc_sections, "try_section_answer", forbidden)
    monkeypatch.setattr(chat_stream.doc_overview, "try_document_answer", forbidden)
    monkeypatch.setattr(chat_stream.retriever, "retrieve", forbidden)


def test_calc_mode_computes_without_document_branches(monkeypatch, settings_override):
    settings_override({"calc.phieu.enabled": False})
    from query.chat_calc import CalcOutcome

    _forbid_document_answers(monkeypatch)
    seen = []
    outcome = CalcOutcome(
        "answer",
        block="KẾT QUẢ TÍNH: γ = 0,1 %",
        summary="• Độ lặp lại γ → kết quả = 0,1 %",
        results=[{"formula": {"source": {"document_id": "QTKD_1.042"}}}],
        question="δmax = 0,2; δmin = 0,1. γ?",
    )

    def try_calc(message, **kwargs):
        seen.append(kwargs.get("forced"))
        return outcome

    monkeypatch.setattr(chat_stream.chat_calc, "try_calc", try_calc)
    monkeypatch.setattr(
        chat_stream.retriever,
        "retrieve_pinned",
        lambda q, stems, *a, **k: [_hit("QTKD_1.042", "γ = δmax − δmin")],
    )
    monkeypatch.setattr(chat_stream, "_object_out_of_scope", lambda *a: False)
    monkeypatch.setattr(
        chat_stream.generator, "stream_ollama", lambda messages, *a, **k: iter(["γ = 0,1 % [1]"])
    )

    req = ChatRequest(message="δmax = 0,2; δmin = 0,1. γ?", mode="calc")
    events = _events(chat_stream.chat_stream_events(req, None))

    assert seen == [True]
    assert events[-1]["type"] == "done" and "0,1 %" in events[-1]["answer"]
    assert [s["file_stem"] for s in events[-1]["sources"]] == ["QTKD_1.042"]


def test_calc_mode_without_an_approved_formula_says_so(monkeypatch):
    from llm.guards import CALC_MODE_NO_FORMULA

    _forbid_document_answers(monkeypatch)
    monkeypatch.setattr(chat_stream.chat_calc, "try_calc", lambda *a, **k: None)
    monkeypatch.setattr(chat_stream.chat_calc, "pending_matches", lambda m, **k: [])

    req = ChatRequest(message="Độ lặp lại của đồng hồ xăng dầu", mode="calc")
    events = _events(chat_stream.chat_stream_events(req, None))

    assert events == [{"type": "done", "answer": CALC_MODE_NO_FORMULA, "sources": []}]


def test_calc_mode_admin_gets_the_pending_formula_link(monkeypatch):
    _forbid_document_answers(monkeypatch)
    monkeypatch.setattr(chat_stream.chat_calc, "try_calc", lambda *a, **k: None)
    seen = []

    def pending(message, **kwargs):
        seen.append(kwargs.get("forced"))
        return [_pending_formula()]

    monkeypatch.setattr(chat_stream.chat_calc, "pending_matches", pending)

    req = ChatRequest(message="Giá trị trung bình của 1; 2; 3", mode="calc")
    events = _events(chat_stream.chat_stream_events(req, None, is_admin=True))

    # Không công thức đã duyệt: bộ tính cơ bản trả trung bình, quản trị thấy thêm link công thức chờ duyệt.
    answer = events[-1]["answer"]
    assert seen == [True]
    assert "**2**" in answer
    assert "chờ phê duyệt" in answer and "#cong-thuc/" in answer
    assert answer.index("**2**") < answer.index("chờ phê duyệt")


def test_calc_mode_viewer_gets_the_basic_mean_without_links(monkeypatch):
    _forbid_document_answers(monkeypatch)
    monkeypatch.setattr(chat_stream.chat_calc, "try_calc", lambda *a, **k: None)
    monkeypatch.setattr(
        chat_stream.chat_calc, "pending_matches", lambda m, **k: [_pending_formula()]
    )

    req = ChatRequest(message="Giá trị trung bình của 1; 2; 3", mode="calc")
    events = _events(chat_stream.chat_stream_events(req, None))

    assert len(events) == 1 and "**2**" in events[0]["answer"]
    assert "#cong-thuc/" not in events[0]["answer"]


# --- Lưới an toàn: model tự tính (QTKĐ 1.021:2014, 10,2 + ... + 10,1 = 52) thì không đưa ra kết quả ---

Q_MEAN = "Theo QTKĐ 1.021:2014, nhiệt độ trung bình là bao nhiêu khi đo được 10.2, 10.3, 10.4, 10.2, 10.1?"
MODEL_SUM = "Giá trị trung bình: $\\overline{t_c} = \\frac{10.2+10.3+10.4+10.2+10.1}{5} = \\frac{52}{5} = 10.4$ [1]"


def _model_computes(monkeypatch):
    # Câu trung bình không có công thức đã duyệt thì basic_calc trả lời trước khi tới model
    # (test_mean_question_without_approved_formula_falls_back_to_basic_calc): tắt nó để thử riêng
    # lưới an toàn phía sau cho trường hợp model vẫn tự tính.
    monkeypatch.setattr(chat_stream.basic_calc, "try_basic_calc", lambda *a, **k: None)
    monkeypatch.setattr(chat_stream.chat_calc, "try_calc", lambda *a, **k: None)
    monkeypatch.setattr(chat_stream, "_object_out_of_scope", lambda *a: False)
    monkeypatch.setattr(
        "retrieval.retriever.retrieve",
        lambda *a, **k: [
            _hit("QTKD_1.021", "Giá trị trung bình $\\overline{t_c} = \\frac{\\sum t_{ci}}{n}$")
        ],
    )
    monkeypatch.setattr("llm.generator.stream_ollama", lambda messages: iter([MODEL_SUM]))


def test_model_computation_is_replaced_by_the_calculation_guide(monkeypatch):
    _model_computes(monkeypatch)
    monkeypatch.setattr(
        chat_stream.chat_calc, "pending_matches", lambda m, **k: [_pending_formula()]
    )

    events = _events(chat_stream.chat_stream_events(ChatRequest(message=Q_MEAN), None))

    assert events[-1]["type"] == "done"
    assert events[-1]["answer"] == CALCULATION_GUIDE
    assert "52" not in events[-1]["answer"]


def test_admin_sees_the_pending_formula_instead_of_the_model_computation(monkeypatch):
    _model_computes(monkeypatch)
    monkeypatch.setattr(
        chat_stream.chat_calc, "pending_matches", lambda m, **k: [_pending_formula()]
    )

    events = _events(
        chat_stream.chat_stream_events(ChatRequest(message=Q_MEAN), None, is_admin=True)
    )

    assert "chờ phê duyệt" in events[-1]["answer"] and "52" not in events[-1]["answer"]


# --- Bảng tri thức đã duyệt: đứng trước mọi nhánh trừ bộ câu hỏi - đáp án ---


def test_knowledge_table_answer_is_returned_before_calc_and_retrieval(monkeypatch):
    from query.kb_answer import KbAnswer

    hit = {
        "payload": {"text": "Chu kỳ ... 12 tháng;", "file_stem": "VAN", "section_path": "Mục 7"},
        "rerank_score": 1.0,
    }
    seen = []

    def fake(message, note=None):
        seen.append(message)
        return KbAnswer("**Tra bảng đã duyệt**\n\n12 tháng", [hit], ["1061-02"], "answer")

    def forbidden(*a, **k):
        raise AssertionError("Câu đã tra bảng không đi tiếp.")

    monkeypatch.setattr(chat_stream.kb_answer, "try_kb_answer", fake)
    monkeypatch.setattr(chat_stream.basic_calc, "try_basic_calc", forbidden)
    monkeypatch.setattr(chat_stream.retriever, "retrieve", forbidden)
    # "độ kín" được thêm tên gọi tài liệu sau bước này: bảng tri thức nhận đúng câu người dùng gõ.
    events = _events(
        chat_stream.chat_stream_events(ChatRequest(message="Chu kỳ kiểm định độ kín van?"), None)
    )
    assert seen == ["Chu kỳ kiểm định độ kín van?"]
    assert events[-1]["type"] == "done" and events[-1]["answer"].endswith("12 tháng")
    assert events[-1]["sources"][0]["file_stem"] == "VAN"


def test_knowledge_table_none_falls_through(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(chat_stream.kb_answer, "try_kb_answer", lambda m, note=None: None)
    monkeypatch.setattr(chat_stream.faq, "try_faq_answer", lambda m: None)
    monkeypatch.setattr(
        chat_stream.standard_requirement,
        "try_answer",
        lambda m: SimpleNamespace(text="nhánh sau", hits=[]),
    )
    events = _events(chat_stream.chat_stream_events(ChatRequest(message="x"), None))
    assert events[-1]["answer"] == "nhánh sau"


def test_missing_required_point_is_appended_verbatim_before_the_source_list(monkeypatch):
    seal = "Trên van phải có áp suất thử, phải có chỗ niêm phong."
    hit = _hit("QTKD_1.061", seal)
    hit["payload"]["section_path"] = "6 Tiến hành > 6.1 Kiểm tra bên ngoài"
    monkeypatch.setattr("retrieval.retriever.retrieve", lambda *a, **k: [hit])
    monkeypatch.setattr("llm.generator.stream_ollama", lambda messages: iter(["Áp suất thử [1]."]))
    events = _events(
        chat_stream.chat_stream_events(ChatRequest(message="Van phải có ký hiệu gì?"), None)
    )
    answer = events[-1]["answer"]
    added = f"Bổ sung theo nguồn [1]: «{seal}»"
    assert added in answer
    assert answer.index("Áp suất thử") < answer.index(added) < answer.index("Nguồn:")


def test_method_question_is_answered_from_documents_even_with_formula_numbers(monkeypatch):
    """Công thức trong tài liệu có hằng số ("× 100"): câu hỏi phương pháp không bị coi là model tự tính."""
    answer = 'Sai số tương đối: δ = Δ / P × 100 [1].'
    monkeypatch.setattr('llm.generator.stream_ollama', lambda messages: iter([answer]))
    monkeypatch.setattr(
        'retrieval.retriever.retrieve',
        lambda q: [_hit('QTKD_1.160', 'Sai số tương đối được xác định theo công thức.')],
    )
    events = _events(
        list(
            chat_stream.chat_stream_events(
                ChatRequest(message='Phương pháp xác định sai số thiết bị đo áp suất số?'), None
            )
        )
    )
    assert '× 100' in events[-1]['answer']
