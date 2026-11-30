"""Dọn dữ liệu test trên hệ thống đang chạy để chạy lại KB1 → KB4 từ đầu.

Chạy (tại gốc repo):
    python3 test-case/chuc-nang-tinh-toan/don_du_lieu.py              # chỉ liệt kê, không xoá
    python3 test-case/chuc-nang-tinh-toan/don_du_lieu.py --thuc-hien  # xoá thật

Chỉ đụng tới tài liệu có tên TRÙNG HOÀN TOÀN với `ten_tai_lieu` trong
bo_20_mau/01_nhan_dien/mau.json (D01…R20, T01_…T10_…), tệp KB5 tự tạo (HONG, DOI_DUOI, SAU_LOI) hoặc bản trùng tên do upload lại
(`<tên>_2`, `<tên>_3`…). Tài liệu QTKĐ thật không bao giờ khớp.

Hai bước:
1. Xoá tài liệu qua API (DELETE /api/documents/{id}), như bấm Xoá trên giao diện. Hệ thống
   xoá tệp, Markdown, chỉ mục Qdrant và bản sao phê duyệt, nhưng GIỮ công thức trong sổ ở
   trạng thái "stale".
2. Xoá hẳn các dòng công thức của những tài liệu test đó trong sổ công thức SQLite
   (sao lưu trước vào .formula-registry/registry.sqlite3.bak-<thời điểm>). Nếu không xoá,
   lần upload lại cùng file sẽ khôi phục bản nháp cũ kèm định nghĩa và lịch sử của lần
   chạy trước, làm KB2/KB3 chấm sai.

Nhật ký audit (Postgres) và hội thoại chat không bị xoá.
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
REGISTRY = REPO / '.formula-registry' / 'registry.sqlite3'
GIO_VN = timezone(timedelta(hours=7))


def _api(url, method='GET', token=None, body=None):
    req = urllib.request.Request(url, method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    req.add_header('Content-Type', 'application/json')
    if token:
        req.add_header('Authorization', 'Bearer ' + token)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        return json.loads(data) if data else None


def ten_test() -> list[str]:
    mau = json.loads((HERE / 'bo_20_mau' / '01_nhan_dien' / 'mau.json').read_text(encoding='utf-8'))
    ten = [m['ten_tai_lieu'] for m in mau['mau']]
    bo_sung = HERE / 'bo_20_mau' / '05_bo_sung' / 'mau.json'
    if bo_sung.exists():  # tệp KB5 tự tải lên (HONG, DOI_DUOI, SAU_LOI)
        ten += json.loads(bo_sung.read_text(encoding='utf-8'))['tai_lieu_tao_moi']
    return ten


def la_tai_lieu_test(doc_id: str, ten: str, danh_sach: list[str]) -> bool:
    for t in danh_sach:
        if doc_id == t or ten == t or re.fullmatch(re.escape(t) + r'_\d+', doc_id):
            return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--thuc-hien', action='store_true', help='xoá thật (mặc định chỉ liệt kê)')
    args = ap.parse_args()

    env = json.loads((HERE / '06_ui_playwright' / 'inputs' / 'moi_truong.local.json').read_text(encoding='utf-8'))
    base = env['url'].rstrip('/')
    admin = env['tai_khoan']['admin']
    token = _api(base + '/api/auth/login', 'POST', body={'username': admin['ten'], 'password': admin['mat_khau']})['access_token']

    danh_sach = ten_test()
    docs = _api(base + '/api/documents', token=token)['documents']
    xoa = [d for d in docs if la_tai_lieu_test(d['id'], d.get('name', ''), danh_sach)]

    # Dòng công thức của tài liệu test còn sót (kể cả khi tài liệu đã bị xoá trước đó).
    ids_so = set()
    if REGISTRY.exists():
        with sqlite3.connect(f'file:{REGISTRY}?mode=ro', uri=True) as db:
            for (doc_id,) in db.execute('SELECT DISTINCT document_id FROM formulas'):
                if la_tai_lieu_test(doc_id, '', danh_sach):
                    ids_so.add(doc_id)
    ids_so |= {d['id'] for d in xoa}

    print(f'Tài liệu test trên hệ thống: {len(xoa)}')
    for d in xoa:
        print(f"  - {d['id']}  ({d.get('name', '')}, {d.get('status', '')})")
    print(f'Tài liệu có công thức trong sổ cần xoá: {len(ids_so)}')
    if not args.thuc_hien:
        print('\nChưa xoá gì. Thêm --thuc-hien để xoá thật.')
        return 0

    loi = 0
    for d in xoa:
        try:
            _api(f"{base}/api/documents/{urllib.request.quote(d['id'])}", 'DELETE', token=token)
            print(f"  đã xoá tài liệu {d['id']}")
        except urllib.error.HTTPError as e:
            loi += 1
            print(f"  LỖI xoá {d['id']}: {e.code} {e.read().decode(errors='replace')[:200]}")

    if ids_so and REGISTRY.exists():
        sao_luu = REGISTRY.with_name(REGISTRY.name + '.bak-' + datetime.now(GIO_VN).strftime('%Y-%m-%d_%H%M%S'))
        with sqlite3.connect(REGISTRY) as src, sqlite3.connect(sao_luu) as dst:
            src.backup(dst)
        with sqlite3.connect(REGISTRY) as db:
            q = ','.join('?' * len(ids_so))
            n = db.execute(f'DELETE FROM formulas WHERE document_id IN ({q})', sorted(ids_so)).rowcount
        print(f'  đã xoá {n} dòng công thức trong sổ (sao lưu: {sao_luu.name})')

    con = [d['id'] for d in _api(base + '/api/documents', token=token)['documents']
           if la_tai_lieu_test(d['id'], d.get('name', ''), danh_sach)]
    print('Xong.' if not con and not loi else f'Còn sót: {con}, lỗi: {loi}')
    return 1 if con or loi else 0


if __name__ == '__main__':
    sys.exit(main())
