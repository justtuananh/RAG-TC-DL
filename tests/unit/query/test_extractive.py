from types import SimpleNamespace

from query import extractive, multi_document


def hit(stem, text):
    return {'payload': {'file_stem': stem, 'section_path': '4 Điều kiện', 'text': text}}


def setup(monkeypatch, **overrides):
    cfg = dict(
        extractive_enabled=True,
        evidence_per_document=3,
        evidence_candidates_per_source=12,
        evidence_max_candidates=96,
        evidence_min_score=0.35,
        evidence_relative_floor=0.35,
        evidence_table_chars=1500,
        grounding_min_coverage=0.0,
        grounding_min_coverage_refusal=0.0,
        grounding_absent_term_coverage=0.0,
        grounding_stop_words=(),
    )
    cfg.update(overrides)
    monkeypatch.setattr(
        extractive,
        'get_settings',
        lambda: SimpleNamespace(llm=SimpleNamespace(multi_document=SimpleNamespace(**cfg))),
    )
    monkeypatch.setattr(extractive.doc_titles, 'title_for', lambda stem: stem)


def test_units_keep_table_header_conditions_and_all_rows():
    text = 'Áp dụng khi dùng dầu.\n\n| Cấp | mm/min |\n| --- | --- |\n| 0,1 | 2 |\n| 0,2 | 4 |\n\nKhông áp dụng cho khí.'
    units = extractive.evidence_units(text)
    table = next(u for u in units if '| Cấp |' in u)
    assert 'Áp dụng khi dùng dầu.' in table
    assert '| 0,1 | 2 |' in table and '| 0,2 | 4 |' in table
    assert 'Không áp dụng cho khí.' in table


def test_units_keep_formula_and_definition_together():
    text = 'Hiệu chỉnh được tính theo:\n\n$$p = a+b$$\n\nTrong đó a là áp suất chuẩn.'
    units = extractive.evidence_units(text)
    assert any('$$p = a+b$$' in u and 'Trong đó a' in u for u in units)


def test_table_title_does_not_separate_applicability_condition():
    text = 'Chỉ áp dụng cho dầu.\n\n# Bảng 1\n\n| Cấp | bar |\n| --- | --- |\n| 1 | 2 |\n\nKhông áp dụng cho khí.'
    table = next(unit for unit in extractive.evidence_units(text) if '| Cấp |' in unit)
    assert 'Chỉ áp dụng cho dầu.' in table and 'Không áp dụng cho khí.' in table


def test_missing_document_evidence_is_explicit(monkeypatch):
    setup(monkeypatch)
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda *a: [0.9, 0.01])
    body = extractive.answer(
        'So sánh?',
        [hit('A', 'Giá trị A.'), hit('B', 'Giá trị B.')],
        multi_document.group_by_document(['A', 'B']),
    )
    assert '**B**' in body and 'Chưa tìm thấy đủ bằng chứng' in body


def test_answer_preserves_document_and_reference_without_numeric_merge(monkeypatch):
    setup(monkeypatch)
    results = [hit('A', 'Giới hạn 8 bar khi dùng dầu.'), hit('B', 'Giới hạn 8 MPa khi dùng khí.')]
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda q, docs: [0.9] * len(docs))
    body = extractive.answer('Giới hạn?', results, multi_document.group_by_document(['A', 'B']))
    assert '**A**' in body and '**B**' in body
    assert 'Giới hạn 8 bar khi dùng dầu. [1]' in body
    assert 'Giới hạn 8 MPa khi dùng khí. [2]' in body


def test_low_scores_or_service_error_use_existing_path(monkeypatch):
    setup(monkeypatch)
    results = [hit('A', 'Chu kỳ 8 tháng.'), hit('B', 'Chu kỳ 9 tháng.')]
    groups = multi_document.group_by_document(['A', 'B'])
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda q, docs: [0.01] * len(docs))
    assert extractive.answer('Chu kỳ?', results, groups) is None

    def fail(*args):
        raise RuntimeError('unavailable')

    monkeypatch.setattr(extractive.reranker, 'score_documents', fail)
    assert extractive.answer('Chu kỳ?', results, groups) is None


def test_candidates_bounded_and_distributed_across_documents(monkeypatch):
    setup(monkeypatch, evidence_max_candidates=4)
    results = [
        hit(stem, '\n\n'.join(f'Đoạn {i} cho {stem}.' for i in range(20))) for stem in ['A', 'B']
    ]
    calls = []

    def score(q, docs):
        calls.append(docs)
        return [0.8] * len(docs)

    monkeypatch.setattr(extractive.reranker, 'score_documents', score)
    body = extractive.answer('Đoạn?', results, multi_document.group_by_document(['A', 'B']))
    assert len(calls) == 1 and len(calls[0]) <= 4
    assert '**A**' in body and '**B**' in body


def test_disabled_does_not_call_reranker(monkeypatch):
    setup(monkeypatch, extractive_enabled=False)
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda *args: 1 / 0)
    assert extractive.answer('hỏi', [], []) is None


def test_reference_answer_keeps_the_appendix_title_and_replacement_device():
    results = [
        hit('A', '# Phụ lục K\n\n# Đánh giá sai số'),
        hit('B', 'Thiết bị B\n\nThay thế quy trình cũ.'),
    ]
    for result in results:
        result['reference_match'] = True
    body = extractive.reference_answer(results)
    assert 'Đánh giá sai số' in body and 'Thiết bị B' in body
    assert '[1]' in body and '[2]' in body


def test_single_document_refusal_fallback_requires_explicit_opt_in(monkeypatch):
    setup(monkeypatch)
    results = [hit('A', 'Thay chất lỏng tương đương chủng loại do nhà sản xuất quy định.')]
    groups = multi_document.group_by_document(['A'])
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda *a: [0.9])
    assert extractive.answer('Thay chất lỏng?', results, groups) is None
    body = extractive.answer('Thay chất lỏng?', results, groups, allow_single=True)
    assert 'nhà sản xuất quy định.' in body


def test_matched_child_late_in_parent_is_not_lost_to_candidate_cap(monkeypatch):
    setup(monkeypatch, evidence_candidates_per_source=2)
    results = [hit('A', 'Nội dung liên quan ở cuối.'), hit('B', 'Thông tin khác.')]
    results[0]['parent_payload'] = {
        'text': '\n\n'.join(
            [f'Đoạn mở đầu {i}.' for i in range(20)] + ['Nội dung liên quan ở cuối.']
        )
    }
    calls = []

    def score(query, docs):
        calls.extend(docs)
        return [0.9] * len(docs)

    monkeypatch.setattr(extractive.reranker, 'score_documents', score)
    body = extractive.answer('Nội dung?', results, multi_document.group_by_document(['A', 'B']))
    assert any('Nội dung liên quan ở cuối.' in doc for doc in calls)
    assert 'Nội dung liên quan ở cuối. [1]' in body


def test_paragraph_keeps_following_note_qualification():
    text = (
        '- Nếu chất lỏng bị bẩn thì thay chất lỏng khác.\n\n'
        'CHÚ THÍCH: Chất lỏng thay mới phải tương đương do nhà sản xuất quy định.\n\n'
        '# 5 Tiến hành kiểm định\n\nKhông tiến hành bước sau nếu không đạt.'
    )
    unit = next(u for u in extractive.evidence_units(text) if 'bị bẩn' in u)
    assert 'CHÚ THÍCH: Chất lỏng thay mới phải tương đương' in unit
    assert '# 5' not in unit


def test_list_items_keep_introductory_quantity_context():
    text = (
        'Sai số cho phép của các phép đo đối với:\n\n'
        '- Thời gian quay tự do: ± 10 s;\n\n'
        '- Nhiệt độ môi trường: ± 0,5 oC;\n\n'
        '- Vận tốc góc ban đầu: ± 1,5 r/min.\n\n'
        'Thời gian quay tự do phải lớn hơn 3 min.'
    )
    units = extractive.evidence_units(text)
    for term in ['± 10 s', '± 0,5 oC', '± 1,5 r/min']:
        assert all('Sai số cho phép của các phép đo đối với:' in u for u in units if term in u)
    assert 'Sai số cho phép' not in units[-1]


def test_qualification_enrichment_does_not_change_ranking_input(monkeypatch):
    setup(monkeypatch)
    original = '- Nếu chất lỏng bị bẩn thì thay chất lỏng khác.'
    note = 'CHÚ THÍCH: Chất lỏng thay mới phải tương đương do nhà sản xuất quy định.'
    results = [hit('A', original + '\n\n' + note)]
    scored = []

    def score(query, docs):
        scored.extend(docs)
        return [0.9 if doc.endswith(original) else 0.01 for doc in docs]

    monkeypatch.setattr(extractive.reranker, 'score_documents', score)
    body = extractive.answer(
        'Thay chất lỏng?', results, multi_document.group_by_document(['A']), allow_single=True
    )
    assert any(doc.endswith(original) for doc in scored)
    assert note in body


def test_table_ranking_focuses_component_but_quote_keeps_full_table(monkeypatch):
    setup(monkeypatch)
    text = (
        '| TT | Tên phương tiện | Phạm vi |\n| --- | --- | --- |\n'
        '| 1 | Áp kế chuẩn | 500 bar |\n'
        '| 2 | Đồng hồ bấm giây điện tử | 24 h |'
    )
    results = [hit('A', text)]
    seen = []

    def score(query, docs):
        seen.extend(docs)
        return [0.9] * len(docs)

    monkeypatch.setattr(extractive.reranker, 'score_documents', score)
    body = extractive.answer(
        'Đồng hồ bấm giây?', results, multi_document.group_by_document(['A']), allow_single=True
    )
    assert all('Áp kế chuẩn' not in doc for doc in seen)
    assert 'Áp kế chuẩn' in body and 'Đồng hồ bấm giây điện tử' in body


def test_formula_and_symbol_definitions_form_one_candidate():
    text = (
        'Tốc độ được tính theo:\n\n$$V=V_t \\eta_t/\\eta$$\n\ntrong đó:\n\n'
        '$V$ là tốc độ tiêu chuẩn;\n\n$V_t$ là tốc độ đo;\n\n'
        '$\\eta$ là độ nhớt tiêu chuẩn;\n\n$\\eta_t$ là độ nhớt đo.\n\n'
        'Tốc độ là trung bình ba lần và không vượt quá Bảng 4.'
    )
    formulas = [unit for unit in extractive.evidence_units(text) if '$' in unit]
    assert len(formulas) == 1
    assert '$V=V_t' in formulas[0] and '$\\eta_t$ là độ nhớt đo.' in formulas[0]
    assert 'trung bình ba lần' not in formulas[0]


def test_selected_table_reference_keeps_its_same_section_table_and_units(monkeypatch):
    setup(monkeypatch, evidence_candidates_per_source=1)
    statement = 'Tốc độ là trung bình ba lần, không vượt quá 5 % giá trị tại Bảng 4.'
    text = (
        statement
        + '\n\nBảng 4 - Tốc độ cho phép\n\nĐơn vị: mm/min\n\n| Cấp | Tốc độ |\n| --- | --- |\n| 0,02 | 1,5 |'
    )
    results = [hit('A', statement)]
    results[0]['parent_payload'] = {'text': text}
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda q, docs: [0.9] * len(docs))
    body = extractive.answer(
        'Tốc độ?', results, multi_document.group_by_document(['A']), allow_single=True
    )
    assert statement in body
    assert 'Bảng 4 - Tốc độ cho phép' in body and 'Đơn vị: mm/min' in body
    assert '| 0,02 | 1,5 |' in body


def test_limit_quote_keeps_explicit_measurement_conditions_in_same_section(monkeypatch):
    setup(monkeypatch, evidence_candidates_per_source=1)
    limit = 'Tốc độ hạ là trung bình ba lần đo và không vượt quá 3 mm/min.'
    text = (
        'Tốc độ hạ được xác định trong các điều kiện sau:\n\n- Ở áp suất 700 bar;\n\n- Ở nhiệt độ tiêu chuẩn;\n\n'
        + limit
    )
    results = [hit('A', limit)]
    results[0]['parent_payload'] = {'text': text}
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda q, docs: [0.9] * len(docs))
    body = extractive.answer(
        'Tốc độ?', results, multi_document.group_by_document(['A']), allow_single=True
    )
    assert 'Ở áp suất 700 bar' in body and 'Ở nhiệt độ tiêu chuẩn' in body
    assert limit in body


def test_verification_mode_quote_labels_each_applicability_column(monkeypatch):
    setup(monkeypatch)
    table = (
        '| TT | Tên phép kiểm định | Theo điều | Chế độ kiểm định |  |  |\n'
        '| --- | --- | --- | --- | --- | --- |\n'
        '|  |  |  | Ban đầu | Định kỳ | Sau sửa chữa |\n'
        '| 1 | Kiểm tra kỹ thuật | 5.2 | + |  | + |'
    )
    results = [hit('A', table)]
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda q, docs: [0.9] * len(docs))
    body = extractive.answer(
        'Kiểm tra kỹ thuật định kỳ?',
        results,
        multi_document.group_by_document(['A']),
        allow_single=True,
    )
    assert 'Chế độ kiểm định Định kỳ: không đánh dấu áp dụng (ô trống)' in body
    assert '| + |  | + |' in body and '[1]' in body


def test_ranked_units_include_own_catalog_title_without_changing_source_quotes(monkeypatch):
    setup(monkeypatch)
    titles = {'A': 'Máy thử kiểu X', 'B': 'Máy thử kiểu Y'}
    monkeypatch.setattr(extractive.doc_titles, 'title_for', titles.get)
    results = [hit('A', 'Kiểm tra X ở 350 rồi 700 bar.'), hit('B', 'Kiểm tra Y ở 50 rồi 100 %.')]
    seen = []

    def score(query, docs):
        seen.extend(docs)
        return [0.9 if doc.startswith(tuple(titles.values())) else 0.01 for doc in docs]

    monkeypatch.setattr(extractive.reranker, 'score_documents', score)
    body = extractive.answer(
        'Máy thử hoạt động ở mức nào?', results, multi_document.group_by_document(['A', 'B'])
    )
    assert body is not None
    assert all(
        doc.startswith(titles['A'] + '\n')
        if '\nA — ' in doc
        else doc.startswith(titles['B'] + '\n')
        for doc in seen
    )
    assert 'Kiểm tra X ở 350 rồi 700 bar. [1]' in body
    assert 'Kiểm tra Y ở 50 rồi 100 %. [2]' in body


STOP = ('là', 'bao', 'nhiêu', 'kiểm', 'định', 'của', 'được')


def grounded(question, quoted, corpus=(), **kw):
    args = dict(min_coverage=0.6, absent_coverage=0.9, stop_words=STOP)
    args.update(kw)
    return extractive.is_grounded(question, quoted, list(corpus), **args)


def test_grounded_when_question_terms_appear_in_quote():
    quote = '- **QTKĐ 1.061 (VAN AN TOÀN)**: Chu kỳ của van an toàn là 12 tháng. [1]'
    assert grounded('Chu kỳ kiểm định van an toàn là bao nhiêu?', quote, [quote])


def test_not_grounded_when_asked_object_is_missing_from_quote():
    quote = '- **QTKĐ 1.158 (ĐO NHIỆT ĐỘ)**: Nhiệt độ chuẩn trung bình. [1]'
    assert not grounded('Sai số cho phép của ca đong bình đong là bao nhiêu?', quote, [quote])


def test_not_grounded_when_question_cites_document_absent_from_sources():
    quote = 'Bàn tạo áp có chu kỳ kiểm định 12 tháng. [1]'
    question = 'Theo QCVN 01:2008/BLĐTBXH, chu kỳ kiểm định bàn tạo áp là bao nhiêu?'
    assert not grounded(question, quote, [quote])


def test_term_absent_from_every_source_blocks_even_with_high_coverage():
    quote = 'Áp kế lò xo cơ sai số cho phép 1,6 %. [1]'
    question = 'Áp kế lò xo cơ sai số cho phép huyết?'
    assert not grounded(question, quote, [quote], absent_coverage=0.95)
    assert grounded(question, quote, [quote + ' huyết'], absent_coverage=0.95)


def test_answer_drops_ungrounded_quotes_and_keeps_grounded(monkeypatch):
    setup(
        monkeypatch,
        grounding_min_coverage=0.6,
        grounding_min_coverage_refusal=0.8,
        grounding_absent_term_coverage=0.9,
        grounding_stop_words=STOP,
    )
    monkeypatch.setattr(extractive.reranker, 'score_documents', lambda q, docs: [0.9] * len(docs))
    results = [hit('QTKD_1.061', 'Chu kỳ của van an toàn là 12 tháng.')]
    groups = [multi_document.DocumentGroup('QTKD_1.061', [0])]
    ok = extractive.answer(
        'Chu kỳ van an toàn là bao nhiêu', results, groups, allow_single=True, replaces_refusal=True
    )
    assert ok and '12 tháng' in ok
    assert (
        extractive.answer(
            'Sai số của ca đong bình đong',
            results,
            groups,
            allow_single=True,
            replaces_refusal=True,
        )
        is None
    )


def test_lead_in_keeps_the_content_it_introduces():
    """Câu dẫn kết thúc bằng ":" phải kéo theo nội dung ngay sau (dãy giá trị, đoạn tiếp nối)."""
    from query.extractive import evidence_units

    text = (
        "Phải kiểm tra kỹ thuật theo các nội dung và yêu cầu sau:\n\n"
        "- Độ kín của hệ thống tạo áp suất;\n\n"
        "- Giá trị độ phân giải chỉ thị phải tuân theo dãy sau:\n\n"
        "1 10n 2 10n 5 10n\n\nTrong đó n là một số nguyên.\n\n"
        "## 5.3 Kiểm tra đo lường\n\n"
        "- Chu trình kiểm định B được thực hiện như Hình 5 sau:\n\n"
        "Thực hiện các loạt đo M1, M2, M3\n\nHình 5 - Chu trình kiểm định B"
    )
    units = evidence_units(text)
    intro = next(u for u in units if u.startswith("Phải kiểm tra kỹ thuật"))
    assert "Độ kín" in intro and "Trong đó n là một số nguyên." in intro
    assert "## 5.3" not in intro
    cycle = next(u for u in units if "Chu trình kiểm định B" in u)
    assert "M1, M2, M3" in cycle and "Hình 5 - Chu trình" not in cycle


def test_formula_keeps_bare_symbol_definitions():
    """Dòng định nghĩa ký hiệu không bọc $ ("ρ là ...") vẫn thuộc khối công thức."""
    from query.extractive import evidence_units

    text = (
        "Phải tính bù áp suất theo công thức:\n\n$ \\Delta P_{0}=ρ×g×h (1) $\n\ntrong đó:\n\n"
        "ΔP0 là áp suất do chênh lệch chiều cao, Pa;\n\nρ là khối lượng riêng, kg/m3;\n\n"
        "g là gia tốc, m/s2;\n\nh là chênh lệch chiều cao, m.\n\n- Mục khác."
    )
    formula = next(u for u in evidence_units(text) if "Delta" in u)
    assert "h là chênh lệch chiều cao, m." in formula and "Mục khác" not in formula


def test_large_table_units_are_single_rows_with_header():
    header = '| STT | Câu hỏi | Đáp án |\n| --- | --- | --- |'
    rows = [f'| {i} | Câu hỏi {i}? | ' + f'Đáp án {i} ' * 40 + '|' for i in range(1, 11)]
    units = extractive.evidence_units('BỘ CÂU HỎI\n\n' + header + '\n' + '\n'.join(rows))
    holder = [u for u in units if '| 7 | Câu hỏi 7? |' in u]
    assert len(holder) == 1
    assert header in holder[0]
    assert '| 6 |' not in holder[0] and '| 8 |' not in holder[0]


def test_large_table_row_keeps_its_continuation_rows():
    header = '| TT | Tên | Phạm vi |\n| --- | --- | --- |'
    rows = []
    for i in range(1, 9):
        rows.append(f'| {i} | Thiết bị {i} ' + 'mô tả ' * 40 + '| 0-10 bar |')
        rows.append('|  |  | 10-20 bar |')
    units = extractive.evidence_units(header + '\n' + '\n'.join(rows))
    holder = next(u for u in units if '| 3 | Thiết bị 3' in u)
    assert holder.count('10-20 bar') == 1
