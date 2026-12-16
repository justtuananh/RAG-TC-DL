#!/usr/bin/env python
"""Xuất danh sách công thức đề nghị owner duyệt tay từ một bản sao sổ công thức SQLite.

Không đổi trạng thái hay nội dung sổ; chỉ đọc ``formula_registry`` và ghi Markdown gồm:
- công thức đạt kiểm máy M1–M6 (ứng viên duyệt tay chính);
- công thức có biểu thức nhưng trượt kiểm máy (nêu lý do, chưa đủ căn cứ để tự động đề nghị);
- thống kê bản nháp chỉ là ký hiệu / chưa chuyển được biểu thức.

    python scripts/export_formula_review_list.py --registry /duong/dan/registry.sqlite3 \\
        --out docs/experiments/danh-sach-duyet-tay.md
"""

from __future__ import annotations

import argparse
import json
import sqlite3
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path


def _escape(text: str) -> str:
    return (text or '').replace('|', '\\|').replace('\n', ' ').strip()


def _load(path: Path) -> list[dict]:
    connection = sqlite3.connect(path)
    try:
        rows = connection.execute('SELECT record FROM formulas').fetchall()
    finally:
        connection.close()
    return [json.loads(row[0]) for row in rows]


def _failed_checks(record: dict) -> list[str]:
    check = record.get('machine_check') or {}
    return [
        f"{item.get('check')}: {item.get('note') or 'trượt'}"
        for item in check.get('results', [])
        if item.get('ok') is False
    ]


def _variables(proposal: dict) -> str:
    parts = []
    for variable in proposal.get('variables') or []:
        unit = variable.get('unit') or 'Thiếu đơn vị'
        label = variable.get('label') or 'Thiếu ý nghĩa'
        parts.append(f"`{variable.get('key')}` [{unit}] {label}")
    return '; '.join(parts) if parts else '—'


def _formula_block(record: dict, *, recommend: bool) -> list[str]:
    source = record.get('source') or {}
    proposal = record.get('proposal') or {}
    check = record.get('machine_check') or {}
    lines = [
        f"#### {source.get('fid', '?')} · {_escape(proposal.get('title', ''))}",
        f"- Mở trên giao diện: `#cong-thuc/{source.get('document_id', '')}/{record.get('id', '')}`",
        f"- Công thức trích nguyên văn: `{_escape(source.get('latex', ''))}`",
        f"- Biểu thức tính: `{_escape(proposal.get('expression', ''))}` · đơn vị kết quả: "
        f"`{proposal.get('unit', '') or '—'}`",
        f"- Định nghĩa biến: {_variables(proposal)}",
        "- Trạng thái kiểm máy: "
        + ('**đạt**' if check.get('passed') else '**trượt**')
        + (
            ' — ' + '; '.join(_failed_checks(record))
            if _failed_checks(record)
            else ' — M1–M6 đều đạt hoặc không áp dụng (M5 chỉ ghi chú khi chưa có ca thử)'
        ),
        f"- Trạng thái duyệt: `{record.get('status')}` (chưa ai duyệt trong sổ này trừ khi ghi `approved`)",
    ]
    if recommend:
        lines.append(
            '- Lý do khuyên duyệt tay: các biến có nhãn/đơn vị đọc được từ tài liệu, biểu thức khớp cấu trúc '
            'LaTeX và qua M3–M4; owner cần tự đối chiếu nguồn, bổ sung ca thử (nếu trống) rồi mới duyệt.'
        )
    else:
        lines.append(
            '- Lý do chưa đề nghị duyệt: còn lỗi kiểm máy ở trên; chỉ sửa/duyệt tay khi đối chiếu nguồn '
            'thấy căn cứ rõ ràng, không nới luật M1–M6.'
        )
    return lines


def render(records: list[dict], source: Path) -> str:
    docs: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        docs[record['source']['document_id']].append(record)
    passed = [r for r in records if (r.get('machine_check') or {}).get('passed')]
    expression = [r for r in records if (r.get('proposal') or {}).get('expression')]
    pending = [r for r in records if r.get('status') == 'pending_review']
    lines = [
        '# Danh sách công thức đề nghị owner duyệt tay (bước 9)',
        '',
        f'Sinh tự động từ bản sao sổ công thức `{source}` ngày {datetime.now(UTC).date().isoformat()}.',
        '**Không công thức nào được tự duyệt trong lượt này**; mọi bản ghi đang chờ duyệt vẫn giữ nguyên trạng thái.',
        '',
        f'- Tổng bản nháp: **{len(records)}** · chờ duyệt: {len(pending)} · có biểu thức: {len(expression)} · '
        f'đạt kiểm máy M1–M6: **{len(passed)}**.',
        '',
        '## Cách owner duyệt trên giao diện',
        '',
        '1. Mở `http://<máy chủ>:3000`, đăng nhập bằng tài khoản quản trị.',
        '2. Vào **Tài liệu** → chọn tài liệu → tab **Công thức và phê duyệt**. Có thể dán đoạn '
        '`#cong-thuc/<document_id>/<id>` sau địa chỉ để mở thẳng một công thức.',
        '3. Lọc **Chờ duyệt**, mở công thức, bấm **Chỉnh sửa** và hoàn thiện đủ 5 bước: (1) công thức đúng '
        'nguồn, (2) cách tính + đơn vị kết quả, (3) đại lượng có ý nghĩa và đơn vị, (4) điều kiện áp dụng, '
        '(5) một ca kiểm tra số liệu + đáp án. Bấm **Lưu thay đổi**.',
        '4. Đối chiếu **Mở tài liệu gốc**, ghi nhận xét/căn cứ, tick **Tôi đã đối chiếu công thức với tài liệu gốc** '
        'và bấm **Duyệt** (nút bị khoá nếu còn thiếu bước). Công thức không cần tính thì bấm ✕ / **Bỏ qua**; '
        'công thức chỉ là ký hiệu (không có dấu `=`) có thể bỏ qua hàng loạt ở menu ⋯.',
        '5. Chỉ công thức đã duyệt mới được dùng để tính trong chat; công thức chỉ đạt kiểm máy vẫn mang nhãn '
        'chưa duyệt và chỉ vào danh mục khi cờ `calc.phieu.unreviewed_formulas` bật. Người duyệt được ghi bằng '
        'tài khoản đăng nhập; sửa công thức đã duyệt sẽ thu hồi phê duyệt để duyệt lại.',
        '',
        '## Tổng hợp theo tài liệu',
        '',
        '| Tài liệu | Bản nháp | Có biểu thức | Đạt kiểm máy |',
        '|---|---:|---:|---:|',
    ]
    for document_id, rows in sorted(
        docs.items(),
        key=lambda item: (
            -sum((r.get('machine_check') or {}).get('passed', False) for r in item[1]),
            item[0],
        ),
    ):
        lines.append(
            f'| `{_escape(document_id)}` | {len(rows)} | '
            f'{sum(bool((r.get("proposal") or {}).get("expression")) for r in rows)} | '
            f'{sum((r.get("machine_check") or {}).get("passed", False) for r in rows)} |'
        )
    lines += [
        '',
        '## 1. Ứng viên nên duyệt tay trước (đạt kiểm máy M1–M6)',
        '',
        'Đây là các công thức đã có biểu thức, biến, ý nghĩa và đơn vị đọc được từ tài liệu, qua kiểm máy. '
        'Đạt kiểm máy không thay thế việc đối chiếu nguồn và không bắt được dấu/công thức gõ sai ngay trong tài liệu.',
        '',
    ]
    for document_id, rows in sorted(docs.items()):
        chosen = sorted(
            (r for r in rows if (r.get('machine_check') or {}).get('passed')),
            key=lambda r: (r['source']['fid'], r.get('id', '')),
        )
        if not chosen:
            continue
        lines += [f'### `{_escape(document_id)}` ({len(chosen)} công thức)', '']
        for record in chosen:
            lines += _formula_block(record, recommend=True)
            lines.append('')
    lines += [
        '## 2. Có biểu thức nhưng chưa đạt kiểm máy — chưa đủ căn cứ để đề nghị duyệt',
        '',
        'Các trường hợp dưới đây không được đề nghị duyệt tự động. Owner chỉ nên sửa tay và duyệt nếu tìm thấy '
        'căn cứ rõ trong tài liệu gốc; KHÔNG nới luật M1–M6 (hằng số 60/500/0,01, đơn vị thiếu/sai, danh sách chặn).',
        '',
    ]
    failed_expression = sorted(
        (
            r
            for r in records
            if (r.get('proposal') or {}).get('expression')
            and not (r.get('machine_check') or {}).get('passed')
        ),
        key=lambda r: (r['source']['document_id'], r['source']['fid'], r.get('id', '')),
    )
    current_doc = None
    for record in failed_expression:
        document_id = record['source']['document_id']
        if document_id != current_doc:
            lines += [f'### `{_escape(document_id)}`', '']
            current_doc = document_id
        lines += _formula_block(record, recommend=False)
        lines.append('')
    if not failed_expression:
        lines += ['(Không có.)', '']
    lines += [
        '## 3. Bản nháp không có biểu thức (ký hiệu / chưa chuyển được)',
        '',
        'Các bản nháp này không nên duyệt để tính: phần lớn chỉ là ký hiệu rời (không có dấu `=`) hoặc biểu thức '
        'chưa chuyển được. Quản trị có thể bỏ qua hàng loạt bằng menu ⋯ → **Bỏ qua các công thức chỉ là ký hiệu**.',
        '',
        '| Tài liệu | Chưa có biểu thức | Không có dấu `=` | Chưa chạy kiểm máy |',
        '|---|---:|---:|---:|',
    ]
    for document_id, rows in sorted(docs.items()):
        no_expr = [r for r in rows if not (r.get('proposal') or {}).get('expression')]
        if not no_expr:
            continue
        lines.append(
            f'| `{_escape(document_id)}` | {len(no_expr)} | '
            f'{sum("=" not in (r["source"].get("latex") or "") for r in no_expr)} | '
            f'{sum(not r.get("machine_check") for r in no_expr)} |'
        )
    lines += [
        '',
        '## 4. Trường hợp chưa đủ căn cứ đáng lưu ý',
        '',
        '- Tài liệu ghi đơn vị mơ hồ/sai (ví dụ `kg/cm3`, `kPa/MPa` không kèm dải đo cụ thể): analyzer chỉ chọn '
        'đơn vị đầu tiên khi các lựa chọn cùng loại đại lượng và hợp lệ; không tự sửa `kg/cm3` thành `kg/m3`.',
        '- Hằng số đổi đơn vị như `60`, `500` hoặc hệ số `0,01` bị M4 coi là hằng số có đơn vị ẩn/hệ số thang lệch: '
        'giữ nguyên luật, owner quyết định duyệt tay sau khi đối chiếu nguồn và thêm ca thử.',
        '- Công thức nằm trong danh sách chặn nghi sai (M6) không được đề nghị duyệt dù sửa được nhãn/đơn vị.',
        '- Công thức chỉ có lời văn (prose-rule) hoặc tài liệu `.doc` chưa có Markdown/authored draft: cần bổ sung '
        'bản nháp có định vị nguồn trước khi duyệt.',
        '',
    ]
    return '\n'.join(lines).rstrip() + '\n'


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--registry',
        type=Path,
        default=Path('.formula-registry/registry.sqlite3'),
        help='Bản sao sổ công thức SQLite (chỉ đọc)',
    )
    parser.add_argument('--out', type=Path, help='Ghi Markdown; bỏ trống để in ra stdout')
    args = parser.parse_args()
    records = _load(args.registry)
    text = render(records, args.registry)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding='utf-8')
    else:
        print(text, end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
