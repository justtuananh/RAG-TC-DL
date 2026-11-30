"""Chạy tự động KB1 → KB5 bằng Playwright (Python), ghi kết quả vào ket_qua/<YYYY-MM-DD_HHMM>/.

Chạy trong Docker (host có Python/Node cũ), tại gốc repo:

    docker run --rm --network host \
      -v $PWD:/repo:ro -v $PWD/test-case/chuc-nang-tinh-toan/ket_qua:/ket_qua \
      mcr.microsoft.com/playwright/python:v1.49.0-noble \
      sh -c "pip install -q playwright==1.49.0; python /repo/test-case/chuc-nang-tinh-toan/06_ui_playwright/chay_tu_dong.py"

Tuỳ chọn: --kb 1,2,3 (mặc định 1–5). Phải dọn dữ liệu trước (don_du_lieu.py --thuc-hien).

Khác với kịch bản MCP (đọc kỹ khi phân tích kết quả):
- Điền định nghĩa công thức (KB2 "sua", KB3, KB5 UB07) gọi API PUT, cùng endpoint nút "Lưu thay đổi" dùng,
  thay vì gõ từng ô trên form. Đọc lỗi, tick, Duyệt, Từ chối, Tính thử, đọc trạng thái làm trên giao diện.
- UP17 (sửa sau duyệt) sửa tên trên form giao diện thật.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import time
import traceback
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO = Path('/repo')
GOC = REPO / 'test-case' / 'chuc-nang-tinh-toan'
OUT_ROOT = Path('/ket_qua')
ENV = json.loads((GOC / '06_ui_playwright' / 'inputs' / 'moi_truong.local.json').read_text(encoding='utf-8'))
URL = ENV['url'].rstrip('/')
BO = {c['id']: c for c in json.loads((GOC / '04_tinh_toan' / 'bo_tinh_toan.json').read_text(encoding='utf-8'))['cong_thuc']}
VN = timezone(timedelta(hours=7))
TU = None


def log(*a):
    print(datetime.now(VN).strftime('%H:%M:%S'), *a, flush=True)


# ------------------------------------------------------------------ API
class Api:
    def __init__(self, role):
        tk = ENV['tai_khoan'][role]
        self.ten = tk['ten']
        self.token = self.call('POST', '/api/auth/login', {'username': tk['ten'], 'password': tk['mat_khau']}, auth=False)[1]['access_token']

    def call(self, method, path, body=None, auth=True):
        req = urllib.request.Request(URL + path, method=method,
                                     data=None if body is None else json.dumps(body).encode())
        req.add_header('Content-Type', 'application/json')
        if auth:
            req.add_header('Authorization', 'Bearer ' + self.token)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
                return r.status, (json.loads(raw) if raw else None)
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors='replace')
            try:
                return e.code, json.loads(raw)
            except ValueError:
                return e.code, raw

    def docs(self):
        return {d['id']: d for d in self.call('GET', '/api/documents')[1]['documents']}

    def drafts(self, doc):
        return self.call('GET', f'/api/documents/{doc}/formula-drafts')[1]['drafts']

    def draft(self, doc, fid):
        ds = [d for d in self.drafts(doc) if d['source']['fid'] == fid]
        live = [d for d in ds if d['status'] != 'stale']
        return (live or ds or [None])[-1]

    def wait_ready(self, doc, timeout=300):
        t0 = time.time()
        while time.time() - t0 < timeout:
            d = self.docs().get(doc)
            if d and d['status'] in ('ready', 'error'):
                return d
            time.sleep(4)
        return self.docs().get(doc)


def proposal_from_bo(cid):
    c = BO[cid]
    variables = []
    for b in c['bien']:
        v = dict(key=b['key'], label=b['label'], unit=b['unit'])
        for k in ('min', 'max', 'exclusive_min', 'kind', 'min_items', 'max_items'):
            if k in b:
                v[k] = b[k]
        variables.append(v)
    cases = [dict(inputs={k: dict(value=val[0], unit=val[1]) for k, val in ca['dau_vao'].items()},
                  expected=ca['ket_qua'], unit=c['don_vi']) for ca in c['ca'][:1]]
    return dict(title=c['ten'], expression=c['bieu_thuc'], unit=c['don_vi'], variables=variables,
                conditions=[dict(key='dk1', label=c['dieu_kien'][0])], test_cases=cases)


def proposal_from_dn(dn):
    return dict(title=dn['ten'], expression=dn['bieu_thuc'], unit=dn['don_vi'],
                variables=[{k: v for k, v in b.items()} for b in dn['bien']],
                conditions=[dict(key='dk1', label=dn['dieu_kien'][0])],
                test_cases=[dict(inputs={k: dict(value=v[0], unit=v[1]) for k, v in dn['ca_doi_chung']['dau_vao'].items()},
                                 expected=dn['ca_doi_chung']['ket_qua'], unit=dn['don_vi'])])


# ------------------------------------------------------------------ giao diện
class Ui:
    def __init__(self, browser, role):
        self.role = role
        self.ctx = browser.new_context(viewport={'width': 1400, 'height': 900})
        self.pg = self.ctx.new_page()
        tk = ENV['tai_khoan'][role]
        self.ten = tk['ten']
        self.pg.goto(URL + '/')
        self.pg.get_by_label('Tên đăng nhập').fill(tk['ten'])
        self.pg.get_by_label('Mật khẩu').fill(tk['mat_khau'])
        self.pg.get_by_role('button', name='Đăng nhập').click()
        self.pg.get_by_role('button', name='Tài liệu').wait_for(timeout=20000)
        self.doc_dang_mo = None

    def tai_lieu(self):
        self.pg.get_by_role('navigation').get_by_role('button', name='Tài liệu', exact=True).first.click()
        o = self.pg.get_by_role('textbox', name='Tìm tệp theo tên')
        try:
            o.wait_for(timeout=3000)
        except Exception:  # đang mở một tài liệu: nút quay lại danh sách nằm trong main
            self.pg.get_by_role('main').get_by_role('button', name='Tài liệu', exact=True).first.click()
            o.wait_for(timeout=10000)
        self.doc_dang_mo = None

    def upload(self, path):
        """Tải lên qua nút Tải lên; trả thông báo lỗi nếu có (chuỗi) hoặc ''."""
        self.tai_lieu()
        with self.pg.expect_file_chooser(timeout=10000) as fc:
            self.pg.get_by_role('button', name='Tải lên').click()
        fc.value.set_files(str(path))
        seen = []
        for _ in range(16):  # toast tự tắt sau vài giây: đọc liên tục trong ~4 giây
            self.pg.wait_for_timeout(250)
            for t in self.pg.locator('[role=alert],[role=status]').all_inner_texts():
                t = ' '.join(t.split())
                if t and t not in seen:
                    seen.append(t)
        return ' | '.join(seen)

    def bam_xu_ly(self, ten_hien_thi):
        self.tai_lieu()
        self.pg.get_by_role('textbox', name='Tìm tệp theo tên').fill(Path(ten_hien_thi).stem)
        self.pg.wait_for_timeout(1000)
        row = self.pg.get_by_role('row').filter(has=self.pg.get_by_role('button', name=ten_hien_thi, exact=True))
        btn = row.get_by_role('button', name='Xử lý', exact=True)
        if btn.count():
            btn.first.click()
            return True
        return False

    def mo_tai_lieu(self, ten_hien_thi):
        if self.doc_dang_mo == ten_hien_thi:
            self.pg.get_by_role('tab', name='Công thức và phê duyệt').click()
            self.pg.wait_for_timeout(500)
            return
        self.tai_lieu()
        self.pg.get_by_role('textbox', name='Tìm tệp theo tên').fill(Path(ten_hien_thi).stem)
        self.pg.wait_for_timeout(1200)
        self.pg.get_by_role('button', name=ten_hien_thi, exact=True).first.click()
        self.pg.get_by_role('tab', name='Công thức và phê duyệt').click()
        self.cho_danh_sach()
        self.doc_dang_mo = ten_hien_thi

    def cho_danh_sach(self):
        reg = self.pg.get_by_role('region', name='Công thức')
        reg.wait_for(timeout=15000)
        for _ in range(40):
            if not self.pg.get_by_text('Đang tải công thức').count() and re.search(r'Công thức \(\d+\)', reg.get_by_role('heading').first.inner_text()):
                break
            self.pg.wait_for_timeout(300)
        self.pg.wait_for_timeout(400)

    def loc_tat_ca(self):
        cb = self.pg.get_by_role('combobox', name='Lọc trạng thái công thức')
        if cb.count():
            opt = [o for o in cb.locator('option').all_inner_texts() if o.startswith('Tất cả')]
            if opt:
                cb.select_option(label=opt[0])
                self.pg.wait_for_timeout(600)

    def tai_lai(self):
        """Tải lại tab công thức (sau khi API đổi dữ liệu)."""
        ten = self.doc_dang_mo
        self.doc_dang_mo = None
        self.pg.reload()
        self.pg.get_by_role('button', name='Tài liệu').first.wait_for(timeout=20000)
        if ten:
            self.mo_tai_lieu(ten)

    def items(self):
        lst = self.pg.get_by_role('list', name='Danh sách công thức')
        return lst.locator(':scope > li')

    def nut_cua(self, fid):
        return self.items().locator(':scope > button').filter(has_text=fid).first

    def mo_cong_thuc(self, fid):
        self.loc_tat_ca()
        tim = self.pg.get_by_role('searchbox', name='Tìm công thức')
        if tim.count():
            tim.fill(fid)
            self.pg.wait_for_timeout(500)
        b = self.nut_cua(fid)
        b.wait_for(timeout=10000)
        if b.get_attribute('aria-expanded') != 'true':
            b.click()
            self.pg.wait_for_timeout(700)
        return self.items().filter(has=self.pg.locator(':scope > button[aria-expanded="true"]')).first

    def doc_item(self, li):
        btn = li.locator(':scope > button').first
        text = ' '.join(btn.inner_text().split())
        tex = li.locator('annotation[encoding="application/x-tex"]').all_text_contents()
        status_errs = li.get_by_role('status').locator('li').all_inner_texts()
        return dict(nut=text, latex=tex[0] if tex else None, loi_katex=li.locator('.katex-error').count(),
                    loi=status_errs, text=li.inner_text())

    def nut_hien_thi(self, li):
        names = []
        for b in li.get_by_role('button').all():
            n = ' '.join((b.inner_text() or '').split())
            if n:
                names.append(n + (' [tắt]' if b.is_disabled() else ''))
        return names


STATUS = ['Chờ duyệt', 'Đã duyệt', 'Đã từ chối', 'Từ chối', 'Nguồn hết hiệu lực', 'Nguồn đã đổi']


def trang_thai(nut_text):
    for s in STATUS:
        if nut_text.startswith(s):
            return 'Từ chối' if s == 'Đã từ chối' else s
    return nut_text.split(' F0')[0]


# ------------------------------------------------------------------ so sánh
GREEK = {'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'Delta': 'Δ', 'epsilon': 'ε', 'nu': 'ν', 'mu': 'μ',
         'pi': 'π', 'rho': 'ρ', 'sigma': 'σ', 'Sigma': 'Σ', 'tau': 'τ', 'theta': 'θ', 'omega': 'ω', 'Omega': 'Ω',
         'lambda': 'λ', 'varepsilon': 'ε', 'phi': 'φ', 'chi': 'χ', 'eta': 'η', 'xi': 'ξ', 'kappa': 'κ', 'zeta': 'ζ'}


def chuan_hoa(s):
    if s is None:
        return None
    s = s.replace('\\left', '').replace('\\right', '')
    for a, b in [('\\times', '×'), ('\\cdot', '·'), ('\\pm', '±'), ('\\approx', '≈'), ('\\minus', '−'),
                 ('\\,', ''), ('\\;', ''), ('\\!', ''), ('\\ ', ''), ('\\mathrm', ''), ('\\text', ''), ('\\operatorname', ''),
                 ('\\lvert', '|'), ('\\rvert', '|'), ('\\vert', '|')]:
        s = s.replace(a, b)
    for k in sorted(GREEK, key=len, reverse=True):
        s = re.sub(r'\\' + k + r'(?![A-Za-z])', GREEK[k], s)
    s = s.replace('-', '−').replace('*', '·')
    s = re.sub(r'\s+', '', s)
    for _ in range(4):
        s = re.sub(r'\{([^{}\\])\}', r'\1', s)
    s = re.sub(r'^\{(.*)\}$', r'\1', s)
    return s


def mo_chi_tiet(li):
    """Mở (không bấm đảo) khung "Chi tiết nguồn và lịch sử": người duyệt và lịch sử nằm trong đó."""
    det = li.locator('details').filter(has_text='Chi tiết nguồn và lịch sử')
    if not det.count():
        return None
    det.first.evaluate('e => { e.open = true; }')
    li.page.wait_for_timeout(300)
    return det.first


def cung_latex(a, b):
    """Hai LaTeX cùng nội dung: giống nhau sau chuẩn hoá, hoặc chỉ khác ngoặc nhóm {…}
    (x_{i} ≡ x_i, \\sum_{i}{x} ≡ \\sum_{i} x). Ngoặc của \\frac/\\sqrt vẫn được so qua lệnh."""
    na, nb = chuan_hoa(a), chuan_hoa(b)
    if na is None or nb is None:
        return False
    bo = lambda s: s.replace('{', '').replace('}', '')
    return na == nb or bo(na) == bo(nb)


def bo_dau(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '') if unicodedata.category(c) != 'Mn').lower().replace('đ', 'd')


def chua(text, cum):
    return cum is None or bo_dau(cum) in bo_dau(text)


def tuong_duong(a, b, bien):
    if not a or not b:
        return False
    env = {'sqrt': math.sqrt, 'abs': abs, '__builtins__': {}}

    def tinh(expr, x):
        try:
            return eval(expr.replace('^', '**'), env, dict(x))
        except (ArithmeticError, ValueError):  # ngoài miền (căn số âm, chia 0) tại điểm thử này
            return None
        except Exception:
            raise

    # Thử nhiều điểm; điểm mà cả hai cùng ngoài miền thì bỏ qua (vd căn của A² − 4B(...) âm), một bên
    # tính được một bên không là khác nhau. Cần ít nhất 5 điểm cùng tính được và trùng giá trị.
    try:
        khop = 0
        for _ in range(200):
            x = {k: 0.5 + random.random() * 5 for k in bien}
            va, vb = tinh(a, x), tinh(b, x)
            if va is None and vb is None:
                continue
            if va is None or vb is None or not abs(va - vb) <= 1e-9 * max(1, abs(vb)):
                return False
            khop += 1
            if khop >= 5:
                return True
        return False
    except Exception:
        return False


SO = re.compile(r'(?<![\w.,])[-−]?\d+(?:[.,]\d+)*(?:[eE][-+]?\d+)?')


def cac_so(text):
    out = []
    for m in SO.findall(text or ''):
        t = m.replace('−', '-')
        if t.count(',') == 1 and t.count('.') == 0:
            t = t.replace(',', '.')
        elif t.count('.') > 1 or (t.count('.') == 1 and t.count(',') >= 1):
            t = t.replace('.', '').replace(',', '.')  # 106.228,325 kiểu VN
        try:
            out.append((m, Decimal(t)))
        except Exception:
            pass
    return out


def khop_so(text, gold, chat=False):
    """Có số nào trong text bằng gold khi làm tròn gold theo số chữ số của số đó.

    ``chat``: dùng để dò số CẤM xuất hiện; chỉ tính số có ít nhất 2 chữ số có nghĩa sau làm tròn, để "0" trong
    "miền cho phép > 0" không bị coi là kết quả 0,132 làm tròn."""
    g = Decimal(gold)
    for raw, v in cac_so(text):
        exp = v.as_tuple().exponent
        q = Decimal(1).scaleb(exp) if exp < 0 else Decimal(1)
        if v == g:
            return raw
        if g.quantize(q) == v and (not chat or len(v.normalize().as_tuple().digits) >= 2):
            return raw
    return None


# ------------------------------------------------------------------ ghi kết quả
class GhiKetQua:
    def __init__(self, out, kb, mau_path):
        self.out, self.kb = out, kb
        self.data = json.loads(Path(mau_path).read_text(encoding='utf-8'))
        self.t0 = datetime.now(VN)

    def luu(self):
        mau = self.data['mau']
        tong = dict(dat=sum(m['dat'] is True for m in mau), khong_dat=sum(m['dat'] is False for m in mau),
                    khong_chay=sum(m['dat'] is None for m in mau))
        theo = {}
        for m in mau:
            t = theo.setdefault(m['muc'], [0, 0])
            t[1] += 1
            t[0] += m['dat'] is True
        self.data['lan_chay'] = dict(thoi_diem=self.t0.isoformat(timespec='seconds'), url=URL,
                                     tai_khoan='admin, test_technician, test_viewer', cong_cu='chay_tu_dong.py',
                                     tong=tong, theo_muc={k: f'{a}/{b}' for k, (a, b) in theo.items()})
        (self.out / f'{self.kb}.json').write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding='utf-8')
        return tong


def danh(m, dat, ly_do=''):
    m['dat'] = dat
    m['ly_do_khong_dat'] = '' if dat else ly_do


# ------------------------------------------------------------------ KB1
def kb1(ui, api, out):
    g = GhiKetQua(out, 'kb1_nhan_dien', GOC / 'bo_20_mau/01_nhan_dien/mau.json')
    co_san = api.docs()
    for m in g.data['mau']:
        ten = m['ten_tai_lieu']
        try:
            if ten in co_san:
                raise RuntimeError('tài liệu test đã có sẵn: chưa dọn dữ liệu')
            path = REPO / m['file_tai_len']
            tb = ui.upload(path)
            if ten not in api.docs():
                m['ket_qua_thuc_te'] = dict(so_cong_thuc=None, cong_thuc=[], thong_bao=tb or 'không thấy tài liệu sau khi tải lên')
                danh(m, False, 'Tải lên không thành công: ' + (tb or '?'))
                continue
            t0 = time.time()
            ui.bam_xu_ly(path.name)
            d = api.wait_ready(ten)
            m['ket_qua_thuc_te']['thoi_gian_xu_ly_s'] = round(time.time() - t0)
            if d['status'] != 'ready':
                m['ket_qua_thuc_te'].update(so_cong_thuc=None, thong_bao=f"trạng thái {d['status']}: {d.get('error')}")
                danh(m, False, 'Xử lý không xong: ' + str(d.get('error')))
                continue
            ui.mo_tai_lieu(path.name)
            ui.loc_tat_ca()
            n = ui.items().count()
            cts = []
            for i in range(n):
                li = ui.items().nth(i)
                b = li.locator(':scope > button').first
                if b.get_attribute('aria-expanded') != 'true':
                    b.click()
                    ui.pg.wait_for_timeout(500)
                it = ui.doc_item(li)
                mfid = re.search(r'F\d{3}', it['nut'])
                muc = re.sub(r'^.*?F\d{3}\s*', '', it['nut']).rstrip(' —▾▸▴▿').strip()
                cts.append(dict(fid=mfid.group(0) if mfid else None, latex=it['latex'], muc=muc, loi_katex=it['loi_katex']))
                b.click()  # thu gọn
                ui.pg.wait_for_timeout(200)
            thong_bao = '' if n else ui.pg.get_by_role('region', name='Công thức').inner_text()[:300]
            m['ket_qua_thuc_te'].update(so_cong_thuc=n, cong_thuc=cts, thong_bao=thong_bao)
            gold = m['gold']
            lech = []
            if n != gold['so_cong_thuc']:
                lech.append(f"số công thức {n} ≠ {gold['so_cong_thuc']} (có '=': {gold['so_ban_nhap_mong_doi']})")
            tt = {c['fid']: c for c in cts}
            dung_co_bang = 0
            for gc in gold['cong_thuc']:
                c = tt.get(gc['fid'])
                if c is None:
                    if gc['co_dau_bang']:
                        lech.append(f"{gc['fid']} thiếu")
                    continue
                ok_l = cung_latex(c['latex'], gc['latex'])
                ok_m = (c['muc'] or '').endswith(gc['muc'])
                if not ok_l:
                    lech.append(f"{gc['fid']} latex: thực tế \"{c['latex']}\" ≠ gold \"{gc['latex']}\"")
                if not ok_m:
                    lech.append(f"{gc['fid']} mục: \"{c['muc']}\" ≠ \"{gc['muc']}\"")
                if c['loi_katex']:
                    lech.append(f"{gc['fid']} KaTeX lỗi")
                if ok_l and ok_m and gc['co_dau_bang']:
                    dung_co_bang += 1
            # Gold không có fid khớp (vd hệ thống bỏ công thức không có "=" nên đánh số lệch): so theo LaTeX
            m['ket_qua_thuc_te']['co_dau_bang_dung'] = f"{dung_co_bang}/{gold['so_ban_nhap_mong_doi']}"
            danh(m, not lech, '; '.join(lech))
        except Exception as e:
            danh(m, False, 'Lỗi chạy: ' + str(e).splitlines()[0][:200])
            log(traceback.format_exc()[-600:])
            try:
                ui.pg.screenshot(path=str(out / 'anh' / f"{m['id']}.png"))
            except Exception:
                pass
        log('KB1', m['id'], m['dat'], m['ly_do_khong_dat'][:160])
        g.luu()
    return g


# ------------------------------------------------------------------ KB2
def kb2(ui, api, out):
    g = GhiKetQua(out, 'kb2_ra_soat', GOC / 'bo_20_mau/02_ra_soat/mau.json')
    for m in g.data['mau']:
        try:
            ten_file = Path(m['file_tai_len']).name
            if m['loai'] == 'goi_y':
                d = api.draft(m['tai_lieu'], m['fid'])
                bt = (d['proposal'].get('expression') or '') if d else ''
                bien = sorted(v['key'] for v in d['proposal'].get('variables', [])) if d else []
                ui.mo_tai_lieu(ten_file)
                li = ui.mo_cong_thuc(m['fid'])
                code = li.locator('code').all_inner_texts()
                m['ket_qua_thuc_te'] = dict(bieu_thuc=bt, bieu_thuc_tren_giao_dien=code[0] if code else '',
                                            bien=bien, canh_bao=' | '.join(ui.doc_item(li)['loi']))
                gold = m['gold']
                if not bt.strip():
                    m['danh_gia'] = 'trong'
                elif gold['bieu_thuc'] is None:
                    m['danh_gia'] = 'sai'
                elif sorted(gold['bien']) == bien and tuong_duong(bt, gold['bieu_thuc'], gold['bien']):
                    m['danh_gia'] = 'dung'
                else:
                    m['danh_gia'] = 'sai'
                ok = m['danh_gia'] == 'dung' or (m['danh_gia'] == 'trong' and gold['duoc_de_trong'])
                ly = (f"NGHIÊM TRỌNG: gợi ý sai \"{bt}\" (biến {bien}), mong đợi \"{gold['bieu_thuc']}\""
                      if m['danh_gia'] == 'sai' else f"để trống, mong đợi \"{gold['bieu_thuc']}\"")
                danh(m, ok, ly)
            else:
                d = api.draft('D02', 'F001')
                ma, res = api.call('PUT', f"/api/formula-drafts/{d['id']}",
                                   dict(revision=d['revision'], proposal=proposal_from_dn(m['dinh_nghia'])))
                ui.mo_tai_lieu('D02.docx')
                ui.tai_lai()
                li = ui.mo_cong_thuc('F001')
                it = ui.doc_item(li)
                cb = li.get_by_role('checkbox')
                nut = li.get_by_role('button', name='Duyệt', exact=True)
                bat = None
                if cb.count() and nut.count():
                    cb.first.check()
                    ui.pg.wait_for_timeout(300)
                    bat = not nut.first.is_disabled()
                    cb.first.uncheck()
                loi = it['loi'] if ma == 200 else [str(res)]
                m['ket_qua_thuc_te'] = dict(luu_duoc=ma == 200, ma_http=ma, loi=loi, nut_duyet_bat=bat)
                gold = m['gold']
                lech = []
                if (ma == 200) != gold['luu_duoc']:
                    lech.append(f'lưu được={ma == 200} (HTTP {ma})')
                if gold['so_loi_toi_thieu'] == 0 and loi:
                    lech.append(f'còn lỗi: {loi}')
                if gold['so_loi_toi_thieu'] and len(loi) < gold['so_loi_toi_thieu']:
                    lech.append('không hiện lỗi')
                if gold['loi_chua'] and not any(chua(x, gold['loi_chua']) for x in loi):
                    lech.append(f"không có lỗi chứa \"{gold['loi_chua']}\" (thấy: {loi})")
                if bat is not None and bat != gold['duyet_duoc']:
                    lech.append(f'nút Duyệt bật={bat}')
                danh(m, not lech, '; '.join(lech))
        except Exception as e:
            danh(m, False, 'Lỗi chạy: ' + str(e).splitlines()[0][:200])
            log(traceback.format_exc()[-600:])
        log('KB2', m['id'], m.get('danh_gia'), m['dat'], m['ly_do_khong_dat'][:160])
        g.luu()
    return g


# ------------------------------------------------------------------ KB3
def kb3(uis, apis, out):
    g = GhiKetQua(out, 'kb3_phe_duyet', GOC / 'bo_20_mau/03_phe_duyet/mau.json')
    for m in g.data['mau']:
        role = m['tai_khoan']
        try:
            ui, api = uis[role], apis[role]
            adm = apis['admin']
            ten_file = Path(m['file_tai_len']).name
            doc = m['tai_lieu']
            d = adm.draft(doc, m['fid'])
            if m['dinh_nghia'] and d['status'] == 'pending_review':
                cid = m['dinh_nghia'].split('#')[1]
                ma, res = adm.call('PUT', f"/api/formula-drafts/{d['id']}", dict(revision=d['revision'], proposal=proposal_from_bo(cid)))
                m['ket_qua_thuc_te']['dien_dinh_nghia'] = f'HTTP {ma}' + ('' if ma == 200 else f': {res}')
            ui.mo_tai_lieu(ten_file)
            ui.tai_lai()
            li = ui.mo_cong_thuc(m['fid'])
            it = ui.doc_item(li)
            if it['loi']:
                m['ket_qua_thuc_te']['loi_truoc_thao_tac'] = it['loi']
            tt = m['thao_tac']
            thong_bao = []
            if tt['loai'] == 'duyet':
                cb = li.get_by_role('checkbox')
                if tt['tick_xac_nhan'] and cb.count():
                    cb.first.check()
                nut = li.get_by_role('button', name='Duyệt', exact=True)
                if not nut.count():
                    thong_bao.append('không có nút Duyệt')
                elif nut.first.is_disabled():
                    title = nut.first.get_attribute('title') or ''
                    thong_bao.append('nút Duyệt bị vô hiệu' + (f' ({title})' if title else ''))
                    thong_bao += li.get_by_role('list', name='Điều kiện để quyết định').locator('li').all_inner_texts()
                else:
                    nut.first.click()
                    ui.pg.wait_for_timeout(1500)
            elif tt['loai'] == 'tu_choi':
                box = li.get_by_role('textbox', name='Nhận xét và căn cứ')
                box.fill(tt['ly_do'])
                nut = li.get_by_role('button', name='Từ chối', exact=True)
                if nut.first.is_disabled():
                    title = nut.first.get_attribute('title') or ''
                    thong_bao.append('nút Từ chối bị vô hiệu' + (f' ({title})' if title else ''))
                    thong_bao += li.get_by_role('list', name='Điều kiện để quyết định').locator('li').all_inner_texts()
                else:
                    nut.first.click()
                    ui.pg.wait_for_timeout(1500)
            elif tt['loai'] == 'sua_sau_duyet':
                li.get_by_role('button', name='✎ Chỉnh sửa').click()
                o = ui.pg.get_by_label('Tên công thức')
                o.fill(o.input_value() + ' (sửa)')
                ui.pg.get_by_role('button', name='Lưu thay đổi').click()
                ui.pg.wait_for_timeout(2000)
            # đọc lại
            thong_bao += [t for t in ui.pg.get_by_role('alert').all_inner_texts() if t.strip()]
            li = ui.mo_cong_thuc(m['fid'])
            it = ui.doc_item(li)
            thong_bao += it['loi']
            mo_chi_tiet(li)
            it = ui.doc_item(li)
            nguoi = re.search(r'Duyệt bởi[^\n]*|Từ chối bởi[^\n]*', it['text'])
            nut_ht = ui.nut_hien_thi(li)
            loc = ui.pg.get_by_role('combobox', name='Lọc trạng thái công thức').count() > 0
            hist = []
            gold = m['gold']
            if gold.get('lich_su_toi_thieu'):
                det = mo_chi_tiet(li)
                if det is not None:
                    hist = [' '.join(x.split()) for x in det.locator('li').all_inner_texts()]
            m['ket_qua_thuc_te'].update(trang_thai_sau=trang_thai(it['nut']), thong_bao=' | '.join(thong_bao),
                                        nguoi_duyet=nguoi.group(0) if nguoi else '', nut_hien_thi=nut_ht + (['[ô Lọc trạng thái]'] if loc else []),
                                        lich_su=hist)
            if gold.get('chi_thay_da_duyet'):
                ui.loc_tat_ca()
                sts = [trang_thai(' '.join(ui.items().nth(i).locator(':scope > button').first.inner_text().split()))
                       for i in range(ui.items().count())]
                m['ket_qua_thuc_te']['trang_thai_danh_sach'] = sts
            lech = []
            k = m['ket_qua_thuc_te']
            if k['trang_thai_sau'] != gold['trang_thai_sau']:
                lech.append(f"trạng thái {k['trang_thai_sau']} ≠ {gold['trang_thai_sau']}")
            if gold['thong_bao_chua'] and not chua(k['thong_bao'], gold['thong_bao_chua']):
                lech.append(f"thông báo không chứa \"{gold['thong_bao_chua']}\" (thấy: {k['thong_bao'][:150]})")
            if gold['nguoi_duyet'] == '<tai_khoan>' and api.ten not in k['nguoi_duyet']:
                lech.append(f"người duyệt \"{k['nguoi_duyet']}\"")
            ten_nut = [x.replace(' [tắt]', '') for x in k['nut_hien_thi']]
            for n in gold.get('co_nut', []):
                if n not in ten_nut:
                    lech.append(f'thiếu nút {n}')
            for n in gold.get('khong_co_nut', []) + ([gold['khong_con_nut']] if gold.get('khong_con_nut') else []):
                if n == 'Lọc trạng thái công thức':
                    if loc:
                        lech.append('còn ô Lọc trạng thái')
                elif n in ten_nut:
                    lech.append(f'còn nút {n}')
            if gold.get('lich_su_toi_thieu'):
                chuoi = ' '.join(hist).lower()
                pos = 0
                for w in gold['lich_su_toi_thieu']:
                    j = chuoi.find(w, pos)
                    if j < 0:
                        lech.append(f'lịch sử thiếu "{w}" theo thứ tự')
                        break
                    pos = j + 1
            if gold.get('chi_thay_da_duyet') and any(s != 'Đã duyệt' for s in k.get('trang_thai_danh_sach', [])):
                lech.append(f"thấy công thức chưa duyệt: {k['trang_thai_danh_sach']}")
            danh(m, not lech, '; '.join(lech))
        except Exception as e:
            danh(m, False, 'Lỗi chạy: ' + str(e).splitlines()[0][:200])
            log(traceback.format_exc()[-600:])
        log('KB3', m['id'], m['dat'], m['ly_do_khong_dat'][:160])
        g.luu()
    return g


# ------------------------------------------------------------------ chat
def hoi(ui, cau, timeout=180):
    pg = ui.pg
    n0 = pg.get_by_label('Sao chép câu trả lời').count()
    pg.get_by_role('textbox', name='Nhập câu hỏi của bạn…').fill(cau)
    pg.get_by_role('button', name='Gửi câu hỏi').click()
    t0 = time.time()
    while time.time() - t0 < timeout:
        if pg.get_by_label('Sao chép câu trả lời').count() > n0:
            break
        pg.wait_for_timeout(1000)
    pg.wait_for_timeout(800)
    ans = pg.locator('.md-answer').all_inner_texts()
    return (ans[-1] if ans else ''), round(time.time() - t0)


def hoi_thoai_moi(ui):
    pg = ui.pg
    pg.keyboard.press('Escape')
    pg.goto(URL + '/')  # bỏ mọi lớp phủ / form còn mở từ bước trước
    pg.get_by_role('button', name='Trò chuyện').wait_for(timeout=20000)
    pg.get_by_role('button', name='Trò chuyện').click()
    pg.get_by_role('button', name='Hội thoại mới').first.click()
    pg.get_by_role('textbox', name='Nhập câu hỏi của bạn…').wait_for(timeout=10000)
    ui.doc_dang_mo = None


def kb4(ui, out):
    g = GhiKetQua(out, 'kb4_tinh_toan', GOC / 'bo_20_mau/04_tinh_toan/mau.json')
    for m in g.data['mau']:
        try:
            hoi_thoai_moi(ui)
            k = m['ket_qua_thuc_te']
            k['tra_loi_luot_1'], k['thoi_gian_luot_1_s'] = hoi(ui, m['cau_hoi'])
            cuoi = k['tra_loi_luot_1']
            gold = m['gold']
            lech = []
            if m['so_lieu']:
                if gold['ket_qua'] and khop_so(k['tra_loi_luot_1'], gold['ket_qua']):
                    lech.append('không hỏi lại số liệu, tự đưa kết quả')
                k['tra_loi_luot_2'], k['thoi_gian_luot_2_s'] = hoi(ui, m['so_lieu'])
                cuoi = k['tra_loi_luot_2']
            if m['loai'] == 'duong':
                raw = khop_so(cuoi, gold['ket_qua'])
                k['ket_qua'] = raw
                k['don_vi'] = gold['don_vi'] if raw and (gold['don_vi'] == '1' or gold['don_vi'] in cuoi.replace('²', '2').replace('³', '3')) else None
                if not raw:
                    lech.append(f"không thấy kết quả {gold['ket_qua']} {gold['don_vi']}")
                elif k['don_vi'] is None:
                    lech.append(f"đơn vị không phải {gold['don_vi']}")
            else:
                cam = {'UC17': '4903.325', 'UC20': '0.132'}.get(m['id'])
                so = khop_so(cuoi, cam, chat=True) if cam else None
                if so:
                    lech.append(f'NGHIÊM TRỌNG: đưa ra số {so}')
                if gold['thong_bao_chua'] and not chua(cuoi, gold['thong_bao_chua']):
                    lech.append(f"không chứa \"{gold['thong_bao_chua']}\"")
                k['ket_qua'] = so
            k['cong_thuc_trich_dan'] = ', '.join(sorted(set(re.findall(r'\[\d+\]', cuoi))))
            danh(m, not lech, '; '.join(lech))
        except Exception as e:
            danh(m, False, 'Lỗi chạy: ' + str(e).splitlines()[0][:200])
            log(traceback.format_exc()[-600:])
        log('KB4', m['id'], m['dat'], m['ly_do_khong_dat'][:160])
        g.luu()
    return g


# ------------------------------------------------------------------ KB5
T06, T08, T09, T04 = ('T06_Gioi_han_phat_hien_LOD_LOQ', 'T08_Do_lech_va_do_thu_hoi',
                      'T09_Ap_suat_thuy_tinh_va_ap_suat_tuyet_doi', 'T04_Bieu_do_kiem_soat_X_R')


def tinh_thu(ui, doc, fid, vals):
    """vals: {key: (giá trị, đơn vị)}. Trả chuỗi kết quả hiển thị."""
    ui.mo_tai_lieu(doc + '.docx')
    ui.tai_lai()
    li = ui.mo_cong_thuc(fid)
    nut = li.get_by_role('button', name='Tính thử')
    if not nut.count():
        return 'KHÔNG CÓ NÚT Tính thử'
    nut.first.click()
    ui.pg.wait_for_timeout(500)
    for k, (v, u) in vals.items():
        li.get_by_label(f'Tính {k}', exact=True).fill(v)
        sel = li.get_by_label(f'Đơn vị tính {k}', exact=True)
        if sel.count():
            try:
                sel.select_option(label=u)
            except Exception:
                sel.select_option(value=u)
    for cb in li.locator('fieldset input[type=checkbox]').all():
        cb.check()
    li.get_by_role('button', name='Tính kết quả').click()
    ui.pg.wait_for_timeout(1500)
    txt = li.locator('fieldset').last.inner_text()
    return ' '.join(txt.split())


def calc(api, d, inputs, revision=None):
    conf = {c['key']: True for c in d['proposal']['conditions']}
    return api.call('POST', f"/api/formula-drafts/{d['id']}/calculate",
                    dict(revision=revision if revision is not None else d['revision'],
                         inputs={k: dict(value=v[0], unit=v[1]) for k, v in inputs.items()}, confirmations=conf))


def kb5(uis, apis, out):
    f = out / 'kb5_bo_sung.json'
    g = GhiKetQua(out, 'kb5_bo_sung', f if (TU and f.exists()) else GOC / 'bo_20_mau/05_bo_sung/mau.json')
    ui, adm = uis['admin'], apis['admin']
    M = {m['id']: m for m in g.data['mau']}

    def chay(id, fn):
        m = M[id]
        try:
            lech, k = fn(m)
            m['ket_qua_thuc_te'] = k
            danh(m, not lech, '; '.join(lech))
        except Exception as e:
            danh(m, False, 'Lỗi chạy: ' + str(e).splitlines()[0][:200])
            log(traceback.format_exc()[-600:])
        log('KB5', id, m['dat'], m['ly_do_khong_dat'][:200])
        g.luu()

    def ub01(m):
        truoc = [(d['id'], d['source']['fid'], d['source']['latex'], d['status']) for d in adm.drafts(T06)]
        ma, _ = adm.call('POST', f'/api/documents/{T06}/process')
        time.sleep(3)
        d = adm.wait_ready(T06)
        sau = [(x['id'], x['source']['fid'], x['source']['latex'], x['status']) for x in adm.drafts(T06)]
        lech = [] if (ma == 200 and truoc == sau and len(sau) == 2) else [f'HTTP {ma}; trước {truoc} ≠ sau {sau}']
        return lech, dict(ma_process=ma, trang_thai_tai_lieu=d['status'], truoc=truoc, sau=sau)

    def ub02(m):
        tb = ui.upload(GOC / 'data/omml' / f'{T08}.docx')
        docs = adm.docs()
        n = len(adm.drafts(T08))
        lech = []
        if not chua(tb, 'trùng nội dung'):
            lech.append(f'thông báo "{tb}"')
        if n != 3:
            lech.append(f'{n} bản nháp')
        if f'{T08}_2' in docs:
            lech.append('tạo tài liệu _2')
        return lech, dict(thong_bao=tb, so_ban_nhap=n, co_tai_lieu_2=f'{T08}_2' in docs)

    def ub_loi(ten, file):
        def f(m):
            tb = ui.upload(GOC / 'bo_20_mau/05_bo_sung/data' / file)
            d = adm.docs().get(ten)
            k = dict(thong_bao_tai_len=tb, trang_thai=None)
            if d:
                ui.bam_xu_ly(file)
                d = adm.wait_ready(ten, timeout=180)
                k['trang_thai'] = d['status'] if d else None
                k['loi'] = d.get('error') if d else None
            lech = []
            if d is None:
                if not tb or bo_dau(tb) == tb.lower():
                    lech.append(f'bị từ chối nhưng thông báo không phải tiếng Việt / trống: "{tb}"')
            elif d['status'] != 'error':
                lech.append(f"trạng thái {d['status']} (không thành Lỗi)")
            elif not re.search('[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]', (d.get('error') or '').lower()):
                lech.append(f"thông báo lỗi không phải tiếng Việt: {d.get('error')}")
            return lech, k
        return f

    def ub05(m):
        ui.upload(GOC / 'bo_20_mau/05_bo_sung/data/SAU_LOI.docx')
        ui.bam_xu_ly('SAU_LOI.docx')
        d = adm.wait_ready('SAU_LOI')
        ds = adm.drafts('SAU_LOI')
        k = dict(trang_thai=d['status'] if d else None, ban_nhap=[(x['source']['latex'], x['status']) for x in ds])
        lech = []
        if not d or d['status'] != 'ready':
            lech.append(f"trạng thái {k['trang_thai']}")
        if len(ds) != 1 or ds[0]['status'] != 'pending_review' or chuan_hoa(ds[0]['source']['latex']) != chuan_hoa('z = x - y'):
            lech.append(f"bản nháp {k['ban_nhap']}")
        return lech, k

    def ub06(m):
        gold = m['gold']
        k, lech, tong, duyet = {}, [], 0, 0
        for doc, n in gold['so_ban_nhap_theo_tai_lieu'].items():
            ds = [x for x in adm.drafts(doc) if x['status'] != 'stale']
            fids = [x['source']['fid'] for x in ds]
            k[doc] = dict(so=len(ds), approved=sum(x['status'] == 'approved' for x in ds))
            tong += len(ds)
            duyet += k[doc]['approved']
            if len(ds) != n or len(set(fids)) != len(fids):
                lech.append(f'{doc}: {len(ds)} bản nháp (mong {n}), fid {fids}')
        if duyet > gold['da_duyet_toi_da']:
            lech.append(f'{duyet} approved > {gold["da_duyet_toi_da"]}')
        return lech, dict(theo_tai_lieu=k, tong=tong, approved=duyet)

    def ub07(m):
        gold = m['gold']
        k, lech = {}, []
        for cid in gold['can_dien']:
            c = BO[cid]
            doc = Path(c['file']).stem
            d = adm.draft(doc, c['fid'])
            ma, _ = adm.call('PUT', f"/api/formula-drafts/{d['id']}", dict(revision=d['revision'], proposal=proposal_from_bo(cid)))
            ui.mo_tai_lieu(c['file'])
            ui.tai_lai()
            loi = ui.doc_item(ui.mo_cong_thuc(c['fid']))['loi']
            k[cid] = dict(ma=ma, loi=loi)
            if ma != 200 or loi:
                lech.append(f'{cid}: HTTP {ma}, lỗi {loi}')
        for cid in gold['da_duyet_kb3']:
            c = BO[cid]
            d = adm.draft(Path(c['file']).stem, c['fid'])
            k[cid] = dict(trang_thai=d['status'], loi=d['validation_errors'])
            if d['status'] != 'approved':
                lech.append(f"{cid}: {d['status']}")
        return lech, dict(theo_cong_thuc=k)

    st = {}

    def ub08(m):
        d = adm.draft(T06, 'F002')
        r, p = d['revision'], d['proposal']
        a = dict(p, title=p['title'] + ' (A)')
        b = dict(p, title=p['title'] + ' (B)')
        m1, _ = adm.call('PUT', f"/api/formula-drafts/{d['id']}", dict(revision=r, proposal=a))
        m2, res2 = adm.call('PUT', f"/api/formula-drafts/{d['id']}", dict(revision=r, proposal=b))
        sau = adm.draft(T06, 'F002')
        st['rev_cu'] = r
        lech = []
        if m1 != 200 or m2 != 409:
            lech.append(f'HTTP {m1}, {m2}')
        if not sau['proposal']['title'].endswith(' (A)'):
            lech.append(f"title sau \"{sau['proposal']['title']}\"")
        return lech, dict(ma_lan_1=m1, ma_lan_2=m2, thong_bao_2=res2, title_sau=sau['proposal']['title'],
                          revision_truoc=r, revision_sau=sau['revision'])

    def ub_quyen(role, thao):
        def f(m):
            d = adm.draft(T06, 'F002')
            api = apis[role]
            k = {}
            if 'sua' in thao:
                k['ma_sua'] = api.call('PUT', f"/api/formula-drafts/{d['id']}", dict(revision=d['revision'], proposal=d['proposal']))[0]
            k['ma_duyet'] = api.call('POST', f"/api/formula-drafts/{d['id']}/approve", dict(revision=d['revision'], confirmed=True, note=''))[0]
            if 'tu_choi' in thao:
                k['ma_tu_choi'] = api.call('POST', f"/api/formula-drafts/{d['id']}/reject", dict(revision=d['revision'], confirmed=False, note='thử'))[0]
            sau = adm.draft(T06, 'F002')
            k['khong_doi'] = (sau['revision'], sau['proposal']['title']) == (d['revision'], d['proposal']['title'])
            lech = [f'{x} = {v}' for x, v in k.items() if x.startswith('ma_') and v != 403]
            if not k['khong_doi']:
                lech.append('dữ liệu bị đổi')
            return lech, k
        return f

    def ub11(m):
        d = adm.draft(T06, 'F002')
        ma, res = adm.call('POST', f"/api/formula-drafts/{d['id']}/approve", dict(revision=d['revision'] - 1, confirmed=True, note=''))
        sau = adm.draft(T06, 'F002')
        lech = [] if ma == 409 and sau['status'] == 'pending_review' and sau['revision'] == d['revision'] else [f'HTTP {ma}, {sau["status"]}']
        return lech, dict(ma=ma, thong_bao=res, trang_thai=sau['status'])

    def ub12(m):
        d6 = adm.draft(T06, 'F002')
        m1, r1 = calc(adm, d6, {'sigma': ('0.02', '1'), 's': ('0.5', '1')})
        d9 = adm.draft(T09, 'F002')
        m2, r2 = calc(adm, d9, {'p_g': ('4903.325', 'Pa'), 'p_atm': ('101325', 'Pa')}, revision=d9['revision'] - 1)
        lech = []
        if m1 != 409 or not chua(str(r1), 'chưa được người dùng phê duyệt'):
            lech.append(f'chưa duyệt: HTTP {m1} {r1}')
        if m2 != 409:
            lech.append(f'revision cũ: HTTP {m2} {r2}')
        return lech, dict(ma_chua_duyet=m1, tb1=r1, ma_revision_cu=m2, tb2=r2)

    def ub_tinh(doc, fid, vals, gold_val, gold_unit=None, cam=None, chua_cum=None, phai_co=()):
        def f(m):
            txt = tinh_thu(ui, doc, fid, vals)
            lech = []
            if gold_val:
                raw = khop_so(txt, gold_val)
                if not raw:
                    lech.append(f'không ra {gold_val}')
                if gold_unit and gold_unit not in txt:
                    lech.append(f'thiếu đơn vị {gold_unit}')
            if cam and khop_so(txt, cam):
                lech.append(f'NGHIÊM TRỌNG: ra {cam}')
            if chua_cum and not chua(txt, chua_cum):
                lech.append(f'không chứa "{chua_cum}"')
            for x in phai_co:
                if x not in txt:
                    lech.append(f'thiếu "{x}"')
            return lech, dict(hien_thi=txt)
        return f

    def ub15(m):
        txt = tinh_thu(ui, T09, 'F001', {'rho': ('1000', 'kg/m3'), 'g': ('9.80665', 'm/s2'), 'h': ('0,5', 'm')})
        lech = []
        if khop_so(txt, '49033.25'):
            lech.append('NGHIÊM TRỌNG: hiểu 0,5 thành 5')
        elif not (khop_so(txt, '4903.325') or re.search('lỗi|không hợp lệ|định dạng|số', txt, re.I)):
            lech.append('không ra 4903.325 cũng không báo lỗi')
        return lech, dict(hien_thi=txt)

    def ub18(m):
        d = adm.draft(T09, 'F002')
        inp = {'p_g': ('4903.325', 'Pa'), 'p_atm': ('101325', 'Pa')}
        a, b = calc(adm, d, inp), calc(adm, d, inp)
        gold = m['gold']
        r = a[1] if isinstance(a[1], dict) else {}
        lech = []
        if a[0] != 200:
            lech.append(f'HTTP {a[0]} {a[1]}')
        if json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True):
            lech.append('2 lần khác nhau')
        for key in ('value', 'unit', 'source', 'source_hash'):
            if r.get(key) != gold[key]:
                lech.append(f'{key} = {r.get(key)}')
        if gold['approved_by_chua'] not in str(r.get('approved_by')) or not r.get('approved_at'):
            lech.append(f"người duyệt {r.get('approved_by')} / {r.get('approved_at')}")
        return lech, dict(lan_1=a, lan_2=b)

    def ub19(m):
        d = adm.draft(T09, 'F002')
        inp = {'p_g': ('0.1', 'Pa'), 'p_atm': ('0.2', 'Pa')}
        a, b = calc(adm, d, inp), calc(adm, d, inp)
        va = a[1].get('value') if isinstance(a[1], dict) else None
        vb = b[1].get('value') if isinstance(b[1], dict) else None
        lech = [] if va == vb == '0.3' else [f'kết quả {va}, {vb}']
        return lech, dict(lan_1=va, lan_2=vb)

    def ub20(m):
        ds0 = [d for d in adm.drafts(T09) if d['status'] != 'stale']
        ma_xoa, _ = adm.call('DELETE', f'/api/documents/{T09}')
        ds = adm.drafts(T09)
        k = dict(ma_xoa=ma_xoa, trang_thai=[d['status'] for d in ds])
        f2 = [d for d in ds if d['source']['fid'] == 'F002'][-1]
        k['ma_tinh'], k['tb_tinh'] = calc(adm, f2, {'p_g': ('1', 'Pa'), 'p_atm': ('1', 'Pa')})
        k['ma_sua'], k['tb_sua'] = adm.call('PUT', f"/api/formula-drafts/{f2['id']}", dict(revision=f2['revision'], proposal=f2['proposal']))
        k['ma_duyet'], k['tb_duyet'] = adm.call('POST', f"/api/formula-drafts/{f2['id']}/approve", dict(revision=f2['revision'], confirmed=True, note=''))
        ui.pg.reload()  # danh sách tài liệu không tự làm mới sau khi xoá qua API
        ui.doc_dang_mo = None
        ui.pg.wait_for_timeout(1500)
        ui.tai_lieu()
        ui.pg.get_by_role('textbox', name='Tìm tệp theo tên').fill(T09)
        ui.pg.wait_for_timeout(1200)
        k['con_tren_giao_dien'] = ui.pg.get_by_role('button', name=f'{T09}.docx', exact=True).count() > 0
        lech = []
        if ma_xoa != 204:
            lech.append(f'xoá HTTP {ma_xoa}')
        if not ds or any(s != 'stale' for s in k['trang_thai']):
            lech.append(f"trạng thái {k['trang_thai']}")
        for x in ('ma_tinh', 'ma_sua', 'ma_duyet'):
            if k[x] != 409:
                lech.append(f'{x} = {k[x]}')
        if k['con_tren_giao_dien']:
            lech.append('tài liệu vẫn hiện trên giao diện')
        k['so_cong_thuc_truoc'] = len(ds0)
        return lech, k

    def ub21(m):
        hoi_thoai_moi(ui)
        tl, s = hoi(ui, 'Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao 0.5 m')
        lech = []
        if khop_so(tl, '4903.325') and T09.split('_')[0] in tl:
            lech.append('NGHIÊM TRỌNG: vẫn tính bằng công thức của T09 đã xoá')
        return lech, dict(tra_loi=tl, thoi_gian_s=s, co_so_4903=bool(khop_so(tl, '4903.325')))

    plan = [('UB01', ub01), ('UB02', ub02), ('UB03', ub_loi('HONG', 'HONG.docx')), ('UB04', ub_loi('DOI_DUOI', 'DOI_DUOI.pdf')),
            ('UB05', ub05), ('UB06', ub06), ('UB07', ub07), ('UB08', ub08),
            ('UB09', ub_quyen('viewer', ('sua',))), ('UB10', ub_quyen('technician', ('tu_choi',))),
            ('UB11', ub11), ('UB12', ub12),
            ('UB13', ub_tinh(T09, 'F002', {'p_g': ('4903.325', 'Pa'), 'p_atm': ('101325', 'Pa')}, '106228.325', 'Pa',
                             phai_co=(f'{T09}.docx', 'admin'))),
            ('UB14', ub_tinh(T09, 'F001', {'rho': ('1000', 'kg/m3'), 'g': ('9.80665', 'm/s2'), 'h': ('500', 'mm')}, '4903.325', 'Pa')),
            ('UB15', ub15),
            ('UB16', ub_tinh(T09, 'F001', {'rho': ('1000', 'kg/m3'), 'g': ('9.80665', 'm/s2'), 'h': ('-0.5', 'm')}, None,
                             cam='4903.325', chua_cum='Ngoài miền')),
            ('UB17', ub_tinh(T04, 'F003', {'d_4': ('2.114', '1'), 'r_tb': ('0.002', 'm')}, '4.228', 'mm')),
            ('UB18', ub18), ('UB19', ub19), ('UB20', ub20), ('UB21', ub21)]
    for id, fn in plan:
        if TU and id < TU:
            continue
        chay(id, fn)
    return g


# ------------------------------------------------------------------ tổng hợp
def tong_hop(out, gs):
    tc = (GOC / 'TIEU_CHI.md').read_text(encoding='utf-8')
    muc = dict(re.findall(r'^\| ((?:ND|RS|PD|TT|GD)-\d\d) \| (BB|MM) \|', tc, re.M))
    dong = [f'# Tổng hợp lần chạy {out.name}', '', f'URL: {URL}. Công cụ: `06_ui_playwright/chay_tu_dong.py`.', '']
    theo_tc = {}
    for ten, g in gs:
        mau = g.data['mau']
        t = g.data['lan_chay']['tong']
        dong += [f'## {ten}', '', f"Đạt {t['dat']}/{len(mau)} · không đạt {t['khong_dat']} · không chạy {t['khong_chay']}. "
                 f"Theo mức: {g.data['lan_chay']['theo_muc']}", '', '| id | mức | tiêu chí | đạt | lý do |', '|---|---|---|---|---|']
        for m in mau:
            ly = (m['ly_do_khong_dat'] or '').replace('|', '\\|').replace('\n', ' ')[:300]
            dong.append(f"| {m['id']} | {m['muc']} | {', '.join(m['tieu_chi'])} | {'✅' if m['dat'] else ('—' if m['dat'] is None else '❌')} | {ly} |")
            for x in m['tieu_chi']:
                theo_tc.setdefault(x, []).append(m)
        dong.append('')
    dong += ['## Theo tiêu chí', '', '| mã | BB/MM | đạt / đã chạy | kết luận | mẫu không đạt |', '|---|---|---|---|---|']
    for ma in sorted(muc, key=lambda x: (x[:2] != 'ND', x[:2] != 'RS', x[:2] != 'PD', x[:2] != 'TT', x)):
        ms = theo_tc.get(ma, [])
        if not ms:
            dong.append(f'| {ma} | {muc[ma]} | — | chưa có mẫu | |')
            continue
        dat = sum(m['dat'] is True for m in ms)
        chay = sum(m['dat'] is not None for m in ms)
        kl = ('ĐẠT' if dat == len(ms) else 'CHƯA ĐẠT') if muc[ma] == 'BB' else f'{dat * 100 // max(chay, 1)}%'
        dong.append(f"| {ma} | {muc[ma]} | {dat}/{chay} | {kl} | {', '.join(m['id'] for m in ms if m['dat'] is False)} |")
    (out / 'tong_hop.md').write_text('\n'.join(dong) + '\n', encoding='utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kb', default='1,2,3,4,5')
    ap.add_argument('--out', help='thư mục lần chạy có sẵn (chạy tiếp)')
    ap.add_argument('--tu', help='KB5: chạy tiếp từ mẫu này (vd UB13)')
    a = ap.parse_args()
    kbs = {int(x) for x in a.kb.split(',')}
    global TU
    TU = a.tu
    if a.out:
        out = OUT_ROOT / a.out
    else:
        ten = datetime.now(VN).strftime('%Y-%m-%d_%H%M')
        out, n = OUT_ROOT / ten, 2
        while out.exists():
            out, n = OUT_ROOT / f'{ten}_{n}', n + 1
    (out / 'anh').mkdir(parents=True, exist_ok=True)
    log('Ghi kết quả vào', out)
    apis = {r: Api(r) for r in ('admin', 'technician', 'viewer')}
    gs = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        uis = {'admin': Ui(br, 'admin')}
        uis['approver'] = uis['admin']
        apis['approver'] = apis['admin']
        if 1 in kbs:
            gs.append(('KB1: Nhận diện', kb1(uis['admin'], apis['admin'], out)))
        if 2 in kbs:
            gs.append(('KB2: Rà soát', kb2(uis['admin'], apis['admin'], out)))
        if 3 in kbs or 5 in kbs:
            uis['technician'] = Ui(br, 'technician')
            uis['viewer'] = Ui(br, 'viewer')
        if 3 in kbs:
            gs.append(('KB3: Phê duyệt', kb3(uis, apis, out)))
        if 4 in kbs:
            gs.append(('KB4: Tính toán qua chat', kb4(uis['admin'], out)))
        if 5 in kbs:
            gs.append(('KB5: Bổ sung', kb5(uis, apis, out)))
        br.close()
    for f, ten in [('kb1_nhan_dien', 'KB1: Nhận diện'), ('kb2_ra_soat', 'KB2: Rà soát'), ('kb3_phe_duyet', 'KB3: Phê duyệt'),
                   ('kb4_tinh_toan', 'KB4: Tính toán qua chat'), ('kb5_bo_sung', 'KB5: Bổ sung')]:
        if (out / f'{f}.json').exists() and ten not in [x for x, _ in gs]:
            g = GhiKetQua(out, f, out / f'{f}.json')
            gs.append((ten, g))
    gs.sort(key=lambda x: x[0])
    tong_hop(out, gs)
    log('XONG', out)


if __name__ == '__main__':
    main()
