"""Gõ từng câu trong cases.jsonl vào giao diện chat thật, mỗi câu một hội thoại mới.

Ghi câu trả lời (gói SSE `done` mà giao diện nhận), nguồn, nhánh, thời gian và ảnh chụp.
Chạy lại sẽ bỏ qua câu đã có trong --out.

    python run_ui.py --user <viewer> --out results.jsonl --shots <thư mục> < mat_khau.txt
"""

import argparse
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
TIMEOUT_MS = 300_000


def events(body):
    return [json.loads(x[6:]) for x in body.splitlines() if x.startswith('data: ')]


def login(page, base, user, password):
    page.goto(base)
    page.fill('#login-username', user)
    page.fill('#login-password', password)
    page.get_by_role('button', name='Đăng nhập').click()
    page.get_by_title('Bắt đầu hội thoại mới').wait_for()


def ask(page, question):
    page.get_by_title('Bắt đầu hội thoại mới').click()
    box = page.get_by_placeholder('Nhập câu hỏi của bạn…')
    box.fill(question)
    start = time.monotonic()
    with page.expect_response(lambda r: '/api/chat/stream' in r.url, timeout=TIMEOUT_MS) as info:
        box.press('Enter')
    response = info.value
    response.finished()
    seconds = round(time.monotonic() - start, 2)
    received = events(response.text())
    done = next((e for e in received if e['type'] == 'done'), None)
    if not done:
        error = next((e.get('text') for e in received if e['type'] == 'error'), 'không có done')
        return {'error': error, 'seconds': seconds}
    return {
        'seconds': seconds,
        'answer': done.get('answer', ''),
        'route': done.get('route', ''),
        'family': done.get('family', ''),
        'sources': [
            {k: s.get(k) for k in ('n', 'file_stem', 'section_path')}
            for s in done.get('sources') or []
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://localhost:3000')
    parser.add_argument('--user', required=True)
    parser.add_argument('--cases', default=str(HERE / 'cases.jsonl'))
    parser.add_argument('--out', required=True)
    parser.add_argument('--shots', required=True)
    parser.add_argument('--ids', help='chỉ chạy các id này, ngăn bằng dấu phẩy')
    parser.add_argument('--chromium', help='đường dẫn Chromium có sẵn')
    args = parser.parse_args()

    out, shots = Path(args.out), Path(args.shots)
    shots.mkdir(parents=True, exist_ok=True)
    seen = set()
    if out.exists():
        seen = {json.loads(x)['id'] for x in out.read_text(encoding='utf-8').splitlines()}
    cases = [json.loads(x) for x in Path(args.cases).read_text(encoding='utf-8').splitlines()]
    wanted = set(args.ids.split(',')) if args.ids else None
    todo = [c for c in cases if c['id'] not in seen and (not wanted or c['id'] in wanted)]

    password = sys.stdin.readline().rstrip('\n')  # không để mật khẩu trên dòng lệnh
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000}, locale='vi-VN')
        login(page, args.base, args.user, password)
        for case in todo:
            try:
                row = ask(page, case['q'])
                page.wait_for_timeout(800)  # chờ giao diện vẽ xong công thức
                page.screenshot(path=str(shots / f"{case['id']}.png"))
            except Exception as e:  # một câu hỏng không được làm mất cả lượt đo
                row = {'error': f'{type(e).__name__}: {e}'[:300]}
                page.goto(args.base)
            with out.open('a', encoding='utf-8') as f:
                f.write(json.dumps({'id': case['id'], **row}, ensure_ascii=False) + '\n')
            print(
                case['id'], row.get('seconds'), row.get('route'), row.get('error', ''), flush=True
            )
        browser.close()


if __name__ == '__main__':
    main()
