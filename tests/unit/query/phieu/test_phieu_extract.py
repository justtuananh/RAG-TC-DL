"""Lược đồ phiếu và lượt gọi model (model giả)."""

import json

from query.phieu import catalog, extract


def test_basic_operations():
    assert [op.id for op in catalog.BASIC] == [
        "sai_so",
        "chenh_lech",
        "trung_binh",
        "phan_tram",
        "ti_so",
        "doi_don_vi",
    ]


def test_schema_is_one_flat_array_with_stable_key_order():
    schema = extract.schema(catalog.BASIC)
    assert schema["properties"]["phep"]["enum"] == [op.id for op in catalog.BASIC] + ["khong"]
    items = schema["properties"]["bien"]["items"]
    assert list(items["properties"]) == ["ten", "so", "don_vi", "trich"]
    assert items["properties"]["so"]["pattern"]
    assert schema["properties"]["bien"]["maxItems"] == 20
    assert "anyOf" not in json.dumps(schema)


def test_extract_sends_schema_and_no_presence_penalty():
    seen = {}

    def chat(messages, **kwargs):
        seen.update(kwargs, messages=messages)
        return '{"loai": "tra_cuu", "phep": "khong", "bien": []}'

    assert extract.extract("câu hỏi", catalog.BASIC, chat=chat)["loai"] == "tra_cuu"
    assert seen["presence_penalty"] == 0
    assert seen["schema"] == extract.schema(catalog.BASIC)
    assert seen["messages"][-1] == {"role": "user", "content": "câu hỏi"}


def test_pending_slip_is_described_to_the_model():
    pending = {"phep": "sai_so", "da_co": ["so_chi = 10,08 bar"], "thieu": ["chuan"]}
    system = extract.messages("10 bar", catalog.BASIC, pending)[0]["content"]
    assert "so_chi = 10,08 bar" in system and "chuan" in system


def test_failures_give_no_slip():
    def down(messages, **kwargs):
        raise OSError("mất kết nối")

    assert extract.extract("x", catalog.BASIC, chat=down) is None
    assert extract.extract("x", catalog.BASIC, chat=lambda *a, **k: '{"loai": ') is None
    assert extract.extract("x", catalog.BASIC, chat=lambda *a, **k: "[1]") is None


def test_chat_once_forwards_schema(monkeypatch):
    from llm import generator

    sent = {}

    class Response:
        def json(self):
            return {"message": {"content": "{}"}}

    def open_stream(url, body, timeout_s, stream):
        sent.update(body)
        return Response()

    monkeypatch.setattr(generator, "_open_chat_stream", open_stream)
    generator.chat_once([], num_predict=1, timeout_s=1, schema={"a": 1}, presence_penalty=0)
    assert sent["format"] == {"a": 1}
    assert sent["options"]["presence_penalty"] == 0
