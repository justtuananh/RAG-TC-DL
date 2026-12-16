#!/usr/bin/env python
"""Nạp / làm mới bản nháp công thức từ corpus đã trích xuất; không bao giờ tự duyệt.

Mặc định đọc ``build/spike_a/extraction_report.json`` và Markdown có sẵn của từng corpus
(root chứa ``TC_DL/`` và ``build/spike_a/``), nên không cần chạy lại Ruby/LibreOffice.
``--from-docx`` gọi ``formula_registry.drafts.generate_from_docx`` cho từng DOCX.

- Tạo bản nháp còn thiếu (kể cả khi bản ghi cũ đã ``stale`` được khôi phục như ``Registry.add``).
- Với bản nháp ``pending_review`` do máy tạo và chưa ai sửa/duyệt/từ chối, cập nhật lại
  ngữ cảnh + gợi ý của bộ phân tích hiện tại (tăng ``revision``, ghi lịch sử ``draft_refreshed``).
  Không đụng bản đã duyệt, đã từ chối, hoặc đã được người dùng chỉnh sửa.
- Chạy kiểm máy M1–M6 và lưu kết quả (trừ khi ``--no-check``).
- Ghi báo cáo JSON theo tài liệu + công thức của bộ gold còn thiếu (``--report``).

Chạy trên bản sao sổ công thức khi đo: ``--registry /duong/dan/registry.sqlite3``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from formula_lab.engine import REGISTRY_UNITS as UNITS
from formula_registry import machine_check
from formula_registry.drafts import generate_from_docx, register_extraction
from formula_registry.store import ROOT, Registry, digest, timestamp
from ingestion.spike_a import _safe

_REFRESHABLE_HISTORY = {'draft_created', 'draft_refreshed', 'source_restored_for_review'}


class _Capture:
    def add(self, source_path, document_id, source_hash, candidates):
        self.candidates = candidates
        return len(candidates)


def _is_generated(record: dict) -> bool:
    """Bản nháp do máy tạo, chưa bị người dùng sửa/duyệt/từ chối."""
    if record.get('status') != 'pending_review' or record.get('review'):
        return False
    actions = {entry.get('action') for entry in record.get('history', [])}
    return actions <= _REFRESHABLE_HISTORY


def _source_path(record: dict) -> Path:
    path = Path(record.get('_source_path', ''))
    return path if path.is_absolute() else ROOT / path


def _fresh(record: dict) -> bool:
    try:
        return (
            hashlib.sha256(_source_path(record).read_bytes()).hexdigest()
            == record['source']['sha256']
        )
    except OSError:
        return False


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _doc_maps(records: list[dict]) -> tuple[dict[str, str], dict[str, str]]:
    by_sha: dict[str, str] = {}
    by_file: dict[str, str] = {}
    for record in records:
        source = record['source']
        by_sha.setdefault(source.get('sha256', ''), source['document_id'])
        by_file.setdefault(str(source.get('file', '')).lower(), source['document_id'])
    return by_sha, by_file


def _document_id(stem: str, sha: str, name: str, by_sha: dict, by_file: dict) -> str:
    return by_sha.get(sha) or by_file.get(name.lower()) or stem


def _candidates(source_path, document_id, sha, entry, markdown, use_templates):
    capture = _Capture()
    register_extraction(
        source_path, document_id, sha, entry, markdown, capture, use_templates=use_templates
    )
    return capture.candidates


def _refresh(registry: Registry, document_id: str, sha: str, candidates: list[dict]) -> int:
    """Cập nhật bản nháp pending do máy tạo nếu ngữ cảnh/gợi ý đã đổi; trả số bản ghi được làm mới."""
    refreshed = 0
    with registry.connection() as db:
        for candidate in candidates:
            fid = candidate['source']['fid']
            id_ = digest([document_id, sha, fid])[:32]
            try:
                record = registry._load(db, id_)
            except KeyError:
                continue
            if not _is_generated(record):
                continue
            source = record['source']
            new_source = candidate['source']
            changed = (
                source.get('context') != new_source.get('context')
                or source.get('latex') != new_source.get('latex')
                or source.get('section') != new_source.get('section')
                or source.get('kind') != new_source.get('kind')
                or record.get('proposal') != candidate['proposal']
                or record.get('warnings') != candidate['warnings']
            )
            if not changed:
                continue
            for key in ('fid', 'kind', 'latex', 'section', 'context'):
                if key in new_source:
                    source[key] = new_source[key]
            record['proposal'] = candidate['proposal']
            record['warnings'] = candidate['warnings']
            record['revision'] += 1
            record['status'] = 'pending_review'
            record['review'] = None
            record['_approved_digest'] = None
            record.pop('machine_check', None)
            record['history'].append(
                dict(
                    action='draft_refreshed',
                    at=timestamp(),
                    revision=record['revision'],
                    proposal_digest=digest(candidate['proposal']),
                    source_sha256=sha,
                )
            )
            registry._write(db, record)
            refreshed += 1
    return refreshed


def _markdown_for(roots: list[Path], document_id: str) -> str | None:
    for root in roots:
        path = root / 'build' / 'spike_a' / f'{_safe(document_id)}.md'
        if path.exists():
            return path.read_text(encoding='utf-8')
    return None


def _check_machine(registry: Registry, markdowns: dict[str, str | None]) -> None:
    records = registry._all()
    by_doc: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        by_doc[record['source']['document_id']].append(record)
    with registry.connection() as db:
        for document_id, rows in by_doc.items():
            markdown = markdowns.get(document_id)
            siblings = {row['source']['fid']: row['source']['latex'] for row in rows}
            for record in rows:
                if record.get('status') == 'approved':
                    continue
                record['machine_check'] = machine_check.run(
                    record,
                    fresh=_fresh(record),
                    markdown=markdown,
                    siblings=siblings,
                )
                registry._write(db, record)


def _counts(records: list[dict]) -> dict:
    pending = [r for r in records if r.get('status') == 'pending_review']
    complete = 0
    expression = 0
    passed = 0
    for record in records:
        proposal = record.get('proposal', {})
        variables = proposal.get('variables') or []
        if proposal.get('expression'):
            expression += 1
            if (
                proposal.get('unit') in UNITS
                and variables
                and all(v.get('label') and v.get('unit') in UNITS for v in variables)
            ):
                complete += 1
        if (record.get('machine_check') or {}).get('passed'):
            passed += 1
    return {
        'drafts': len(records),
        'pending_review': len(pending),
        'approved': sum(r.get('status') == 'approved' for r in records),
        'rejected': sum(r.get('status') == 'rejected' for r in records),
        'stale': sum(r.get('status') == 'stale' for r in records),
        'expression': expression,
        'labels_units_complete': complete,
        'machine_check_passed': passed,
    }


def _squash(latex: str) -> str:
    return re.sub(r'\s+|\(\d+\)$', '', (latex or '').strip())


def _gold_report(records: list[dict], gold_path: Path | None) -> dict:
    if gold_path is None or not gold_path.exists():
        return {}
    by_doc: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        document_id = record['source']['document_id']
        by_doc[document_id].append(record)
        # Bản sao đã tải lại cùng tài liệu có thể mang đuôi _2/_3; gold dùng tên gốc.
        base = re.sub(r'_\d{1,2}$', '', document_id)
        if base != document_id:
            by_doc[base].append(record)
    report = {}
    for item in json.loads(gold_path.read_text(encoding='utf-8')):
        key = item['key']
        latex = item.get('latex') or ''
        if not latex:
            report[key] = {'doc': item.get('doc'), 'status': 'prose', 'reason': 'không có LaTeX'}
            continue
        matches = [
            r
            for r in by_doc.get(item['doc'], [])
            if _squash(latex) in _squash(r['source'].get('latex'))
        ]
        if not matches:
            report[key] = {
                'doc': item.get('doc'),
                'status': 'no_draft',
                'reason': 'chưa có bản nháp',
            }
            continue
        chosen = next(
            (r for r in matches if (r.get('machine_check') or {}).get('passed')), matches[0]
        )
        checks = chosen.get('machine_check') or {}
        if checks.get('passed'):
            report[key] = {
                'doc': item['doc'],
                'status': 'passed',
                'fid': chosen['source']['fid'],
            }
            continue
        failed = [
            f"{step['check']}: {step['note']}"
            for step in checks.get('results', [])
            if step.get('ok') is False
        ]
        report[key] = {
            'doc': item['doc'],
            'status': 'failed',
            'fid': chosen['source']['fid'],
            'reason': '; '.join(failed[:2]) or 'chưa chạy kiểm máy',
            'failed': failed,
        }
    return report


def _backfill_from_artifacts(
    registry: Registry,
    roots: list[Path],
    *,
    refresh: bool,
    use_templates: bool,
    markdowns: dict[str, str | None],
) -> dict[str, int]:
    stats = {'created': 0, 'refreshed': 0, 'documents': 0, 'skipped': 0}
    by_sha, by_file = _doc_maps(registry._all())
    seen: set[str] = set()
    entries = []
    for rank, root in enumerate(roots):
        docs = root / 'build' / 'spike_a'
        report_path = docs / 'extraction_report.json'
        if not report_path.exists():
            print(f'Bỏ qua {root}: không có {report_path}', file=sys.stderr)
            continue
        report = json.loads(report_path.read_text(encoding='utf-8'))
        for index, entry in enumerate(report.get('files', [])):
            name = entry.get('file', '')
            stem = _safe(Path(name).stem)
            entries.append((bool(re.search(r'_\d{1,2}$', stem)), rank, index, root, stem, entry))
    entries.sort(key=lambda item: (item[0], item[1], item[2]))
    for _suffixed, _rank, _index, root, stem, entry in entries:
        source_path = root / 'TC_DL' / entry['file']
        if not source_path.exists():
            print(f'Thiếu nguồn {source_path}', file=sys.stderr)
            stats['skipped'] += 1
            continue
        if source_path.suffix.lower() != '.docx':
            stats['skipped'] += 1
            continue
        sha = _sha(source_path)
        if sha in seen:
            continue
        markdown_path = root / 'build' / 'spike_a' / f'{stem}.md'
        if not markdown_path.exists():
            print(f'Thiếu Markdown {markdown_path}', file=sys.stderr)
            stats['skipped'] += 1
            continue
        seen.add(sha)
        markdown = markdown_path.read_text(encoding='utf-8')
        document_id = _document_id(stem, sha, source_path.name, by_sha, by_file)
        by_sha.setdefault(sha, document_id)
        markdowns[document_id] = markdown
        candidates = _candidates(source_path, document_id, sha, entry, markdown, use_templates)
        stats['created'] += registry.add(source_path, document_id, sha, candidates)
        if refresh:
            stats['refreshed'] += _refresh(registry, document_id, sha, candidates)
        stats['documents'] += 1
    return stats


def _backfill_from_docx(
    registry: Registry,
    roots: list[Path],
    *,
    use_templates: bool,
    markdowns: dict[str, str | None],
) -> dict[str, int]:
    stats = {'created': 0, 'refreshed': 0, 'documents': 0, 'skipped': 0}
    by_sha, by_file = _doc_maps(registry._all())
    seen: set[str] = set()
    for root in roots:
        source_dir = root / 'TC_DL'
        for source_path in sorted(source_dir.glob('*.docx')):
            sha = _sha(source_path)
            if sha in seen:
                continue
            seen.add(sha)
            stem = _safe(source_path.stem)
            document_id = _document_id(stem, sha, source_path.name, by_sha, by_file)
            result = generate_from_docx(
                source_path, document_id, registry, use_templates=use_templates
            )
            stats['created'] += result.get('created', 0)
            stats['documents'] += 1
            markdowns[document_id] = _markdown_for(roots, document_id)
    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--registry', type=Path, help='SQLite sổ công thức (mặc định theo cấu hình)'
    )
    parser.add_argument(
        '--corpus',
        action='append',
        type=Path,
        help='Root có TC_DL/ và build/spike_a/; lặp lại được (mặc định thư mục dự án)',
    )
    parser.add_argument(
        '--from-docx', action='store_true', help='Trích lại từ DOCX bằng generate_from_docx'
    )
    parser.add_argument('--no-refresh', action='store_true', help='Chỉ thêm bản nháp còn thiếu')
    parser.add_argument(
        '--ignore-templates', action='store_true', help='Không dùng gợi ý template lab cũ'
    )
    parser.add_argument('--no-check', action='store_true', help='Không chạy kiểm máy M1–M6')
    parser.add_argument(
        '--gold', type=Path, help='Bộ công thức gold (mặc định evaluation/calc/formulas.json)'
    )
    parser.add_argument('--report', type=Path, help='Ghi báo cáo JSON')
    args = parser.parse_args()

    roots = [path.resolve() for path in (args.corpus or [ROOT])]
    registry = Registry(args.registry)
    markdowns: dict[str, str | None] = {}
    if args.from_docx:
        stats = _backfill_from_docx(
            registry, roots, use_templates=not args.ignore_templates, markdowns=markdowns
        )
    else:
        stats = _backfill_from_artifacts(
            registry,
            roots,
            refresh=not args.no_refresh,
            use_templates=not args.ignore_templates,
            markdowns=markdowns,
        )
    records = registry._all()
    for document_id in {record['source']['document_id'] for record in records}:
        if document_id not in markdowns:
            markdowns[document_id] = _markdown_for(roots, document_id)
    if not args.no_check:
        _check_machine(registry, markdowns)
    records = registry._all()
    by_doc: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        by_doc[record['source']['document_id']].append(record)
    report = {
        'registry': str(registry.path),
        'corpora': [str(root) for root in roots],
        'run': stats,
        'totals': _counts(records),
        'documents': {document_id: _counts(rows) for document_id, rows in sorted(by_doc.items())},
        'gold': _gold_report(records, args.gold or ROOT / 'evaluation' / 'calc' / 'formulas.json'),
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
        )
    totals = report['totals']
    print(
        f"Tài liệu {stats['documents']} | tạo {stats['created']} | làm mới {stats['refreshed']}"
        f" | bản nháp {totals['drafts']} | đủ nhãn+đơn vị {totals['labels_units_complete']}"
        f" | đạt kiểm máy {totals['machine_check_passed']}/{totals['drafts']}"
    )
    if args.report:
        print(f'Báo cáo: {args.report}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
