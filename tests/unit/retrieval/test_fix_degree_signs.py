from retrieval.retriever import fix_degree_signs


def _hit():
    return {
        "payload": {"text": "Đo ở 20 oC", "file_stem": "a"},
        "parent_payload": {"text": "Mục: nhiệt độ 20 oC đến 30 ºC"},
        "anchor_texts": ["20 oC", "0 ℃"],
        "rerank_score": 0.9,
    }


def test_degree_signs_fixed_in_payload_parent_and_anchors():
    [out] = fix_degree_signs([_hit()])

    assert out["payload"]["text"] == "Đo ở 20 °C"
    assert out["parent_payload"]["text"] == "Mục: nhiệt độ 20 °C đến 30 °C"
    assert out["anchor_texts"] == ["20 °C", "0 °C"]
    assert out["payload"]["file_stem"] == "a"
    assert out["rerank_score"] == 0.9


def test_original_hit_is_not_mutated():
    hit = _hit()

    fix_degree_signs([hit])

    assert hit["payload"]["text"] == "Đo ở 20 oC"
    assert hit["parent_payload"]["text"].startswith("Mục: nhiệt độ 20 oC")


def test_hit_without_parent_or_anchors_is_kept():
    [out] = fix_degree_signs([{"payload": {"text": "35 oC"}}])

    assert out["payload"]["text"] == "35 °C"
    assert "parent_payload" not in out
