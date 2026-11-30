"""Sinh 20 file .docx mẫu (công thức OMML) cho bộ test nhận diện, từ dễ tới khó.

Chạy: python test-case/chuc-nang-tinh-toan/bo_20_mau/01_nhan_dien/tao_mau.py
Ghi: data/D01..D20.docx và mau.json (đáp án). Đáp án viết tay, KHÔNG lấy từ hệ thống.
Chỉ dùng thư viện chuẩn.
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
OUT = HERE / 'data'

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'


# ---- Bộ dựng OMML -------------------------------------------------------------------------
def r(text, sty=None):
    rpr = f'<m:rPr><m:sty m:val="{sty}"/></m:rPr>' if sty else ''
    return f'<m:r>{rpr}<m:t xml:space="preserve">{escape(text)}</m:t></m:r>'


def e(*parts):
    return '<m:e>' + ''.join(parts) + '</m:e>'


def sub(base, s):
    return f'<m:sSub>{e(base)}<m:sub>{s}</m:sub></m:sSub>'


def sup(base, s):
    return f'<m:sSup>{e(base)}<m:sup>{s}</m:sup></m:sSup>'


def subsup(base, s, p):
    return f'<m:sSubSup>{e(base)}<m:sub>{s}</m:sub><m:sup>{p}</m:sup></m:sSubSup>'


def f(num, den):
    return f'<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>'


def rad(x, deg=None):
    if deg is None:
        return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/>{e(x)}</m:rad>'
    return f'<m:rad><m:deg>{deg}</m:deg>{e(x)}</m:rad>'


def nary(ch, lo, hi, body):
    return (
        f'<m:nary><m:naryPr><m:chr m:val="{ch}"/></m:naryPr>'
        f'<m:sub>{lo}</m:sub><m:sup>{hi}</m:sup>{e(body)}</m:nary>'
    )


def d(x, beg='(', end=')'):
    return f'<m:d><m:dPr><m:begChr m:val="{beg}"/><m:endChr m:val="{end}"/></m:dPr>{e(x)}</m:d>'


def func(name, arg):
    return f'<m:func><m:fName>{r(name, "p")}</m:fName>{e(arg)}</m:func>'


def bar(x):
    return f'<m:acc><m:accPr><m:chr m:val="̄"/></m:accPr>{e(x)}</m:acc>'


def eqarr(*rows):
    return '<m:eqArr>' + ''.join(e(row) for row in rows) + '</m:eqArr>'


def omath(*parts):
    return '<m:oMath>' + ''.join(parts) + '</m:oMath>'


# ---- Bộ dựng đoạn văn ---------------------------------------------------------------------
def h(text, level=1):
    return f'<w:p><w:pPr><w:pStyle w:val="Heading{level}"/></w:pPr><w:r><w:t>{escape(text)}</w:t></w:r></w:p>'


def p(*items):
    """items: chuỗi (văn bản thường) hoặc ('m', omath_xml)."""
    body = []
    for it in items:
        if isinstance(it, tuple):
            body.append(it[1])
        else:
            body.append(f'<w:r><w:t xml:space="preserve">{escape(it)}</w:t></w:r>')
    return '<w:p>' + ''.join(body) + '</w:p>'


def mp(*maths):
    """Đoạn công thức hiển thị (oMathPara)."""
    return '<w:p><m:oMathPara>' + ''.join(maths) + '</m:oMathPara></w:p>'


def table(rows):
    out = ['<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/></w:tblPr>']
    for row in rows:
        out.append('<w:tr>')
        for cell in row:
            out.append('<w:tc>' + (cell if cell.startswith('<w:p') else p(cell)) + '</w:tc>')
        out.append('</w:tr>')
    out.append('</w:tbl>')
    return ''.join(out)


M_ = lambda *parts: ('m', omath(*parts))  # noqa: E731 - viết tắt công thức nội dòng

STYLES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="{W}">
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style>
</w:styles>"""

CT = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""


def write_docx(path, body):
    doc = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W}" xmlns:m="{M}"><w:body>{body}'
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>'
    )
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CT)
        z.writestr('_rels/.rels', RELS)
        z.writestr('word/_rels/document.xml.rels', DOC_RELS)
        z.writestr('word/document.xml', doc)
        z.writestr('word/styles.xml', STYLES)


# ---- 20 mẫu ---------------------------------------------------------------------------------
# Mỗi mẫu: id, muc, mo_ta, body (XML), dap_an: [ {latex, muc_chua} ] theo thứ tự xuất hiện.
MAU = []


def mau(id, muc, mo_ta, body, dap_an, ghi_chu=''):
    MAU.append(dict(id=id, muc=muc, mo_ta=mo_ta, body=body, dap_an=dap_an, ghi_chu=ghi_chu))


S1 = '1. Công thức tính'

# --- Dễ -------------------------------------------------------------------------------------
mau('D01', 'de', 'Một công thức chỉ gồm chữ và dấu + (một run)',
    h(S1) + mp(omath(r('y=a+b'))),
    [dict(latex='y = a + b', muc_chua=S1)])
mau('D02', 'de', 'Chỉ số dưới',
    h(S1) + mp(omath(sub(r('p'), r('abs')), r('='), sub(r('p'), r('g')), r('+'), sub(r('p'), r('atm')))),
    [dict(latex='p_{abs} = p_{g} + p_{atm}', muc_chua=S1)])
mau('D03', 'de', 'Số mũ',
    h(S1) + mp(omath(r('S='), sup(r('a'), r('2')))),
    [dict(latex='S = a^{2}', muc_chua=S1)])
mau('D04', 'de', 'Phân số',
    h(S1) + mp(omath(r('v='), f(r('l'), r('t')))),
    [dict(latex='v = \\frac{l}{t}', muc_chua=S1)])
mau('D05', 'de', 'Căn bậc hai chứa số mũ',
    h(S1) + mp(omath(r('u='), rad(sup(r('a'), r('2')) + r('+') + sup(r('b'), r('2'))))),
    [dict(latex='u = \\sqrt{a^{2} + b^{2}}', muc_chua=S1)])

# --- Trung bình -----------------------------------------------------------------------------
mau('T06', 'trung_binh', 'Chữ Hy Lạp và dấu nhân ·',
    h(S1) + mp(omath(r('p=ρ·g·h'))),
    [dict(latex='p = ρ·g·h', muc_chua=S1)])
mau('T07', 'trung_binh', 'Công thức nội dòng giữa câu văn',
    h(S1) + p('Sai số tương đối được tính theo ', M_(r('δ='), f(r('Δ'), sub(r('x'), r('0')))),
              ' và làm tròn tới 0,01 %.'),
    [dict(latex='δ = \\frac{Δ}{x_{0}}', muc_chua=S1)])
mau('T08', 'trung_binh', 'Ba công thức liên tiếp, kiểm tra thứ tự',
    h(S1) + mp(omath(r('a=1'))) + mp(omath(r('b=a+2'))) + mp(omath(r('c=a·b'))),
    [dict(latex='a = 1', muc_chua=S1), dict(latex='b = a + 2', muc_chua=S1),
     dict(latex='c = a·b', muc_chua=S1)])
mau('T09', 'trung_binh', 'Công thức nằm trong ô bảng',
    h(S1) + table([['Đại lượng', 'Công thức'],
                   ['Diện tích', p(M_(r('A='), f(r('π') + sup(r('d'), r('2')), r('4'))))]]),
    [dict(latex='A = \\frac{π d^{2}}{4}', muc_chua=S1, trong_bang=True)])
mau('T10', 'trung_binh', 'Chỉ số và số mũ cùng lúc',
    h(S1) + mp(omath(sup(sub(r('u'), r('c')), r('2')), r('='), subsup(r('s'), r('1'), r('2')), r('+'),
                     subsup(r('s'), r('2'), r('2')))),
    [dict(latex='u_{c}^{2} = s_{1}^{2} + s_{2}^{2}', muc_chua=S1)],
    ghi_chu='Vế trái dựng bằng sSup(sSub) nên LaTeX có thể là {u_{c}}^{2}; chấp nhận cả hai.')

# --- Khó ------------------------------------------------------------------------------------
mau('K11', 'kho', 'Tổng Σ có cận',
    h(S1) + mp(omath(bar(r('x')), r('='), f(r('1'), r('n')),
                     nary('∑', r('i=1'), r('n'), sub(r('x'), r('i'))))),
    [dict(latex='\\bar{x} = \\frac{1}{n} \\sum_{i=1}^{n} x_{i}', muc_chua=S1)])
mau('K12', 'kho', 'Trị tuyệt đối và ngoặc tự giãn',
    h(S1) + mp(omath(r('t='), f(d(r('b'), '|', '|') + rad(r('n')), r('s')))),
    [dict(latex='t = \\frac{|b| \\sqrt{n}}{s}', muc_chua=S1)])
mau('K13', 'kho', 'Hàm min và ln',
    h(S1) + mp(omath(sub(r('C'), r('pk')), r('='), func('min', d(sub(r('C'), r('pu')) + r(',') + sub(r('C'), r('pl'))))))
    + mp(omath(r('y='), func('ln', r('x')))),
    [dict(latex='C_{pk} = \\min(C_{pu}, C_{pl})', muc_chua=S1),
     dict(latex='y = \\ln x', muc_chua=S1)])
mau('K14', 'kho', 'Công thức không có dấu = (± và ≈) vẫn phải nhận diện',
    h(S1) + mp(omath(sub(r('x'), r('tb')), r('±'), r('U'))) + mp(omath(r('t≈'), f(r('R−100'), r('0,385')))),
    [dict(latex='x_{tb} ± U', muc_chua=S1), dict(latex='t ≈ \\frac{R−100}{0,385}', muc_chua=S1)])
mau('K15', 'kho', 'Công thức chia ra nhiều run có định dạng khác nhau',
    h(S1) + mp(omath(r('E', 'b'), r('='), r('m', 'i'), r('·'), sup(r('c', 'i'), r('2')))),
    [dict(latex='E = m·c^{2}', muc_chua=S1)])

# --- Rất khó --------------------------------------------------------------------------------
mau('R16', 'rat_kho', 'Công thức gõ bằng chữ thường (không phải OMML): KHÔNG được nhận',
    h(S1) + p('Công thức: x = a + b, trong đó a, b là hai số hạng.') + p('U = k × u_c'),
    [], ghi_chu='Đáp án 0 công thức (chống nhận nhầm).')
mau('R17', 'rat_kho', 'Hệ phương trình (eqArr) là một công thức',
    h(S1) + mp(omath(d(eqarr(r('y=a+b·x'), r('a=') + sub(r('y'), r('tb')) + r('−b·') + sub(r('x'), r('tb'))),
                       '{', ''))),
    [dict(latex='\\left\\{ \\begin{matrix} y = a + b·x \\\\ a = y_{tb} − b·x_{tb} \\end{matrix} \\right.',
          muc_chua=S1)],
    ghi_chu='Chấp nhận mọi dạng giữ đủ hai dòng và dấu { (cases/matrix/array).')
mau('R18', 'rat_kho', 'Công thức thuộc nhiều mục khác nhau: gắn đúng mục',
    h('1. Phạm vi') + p('Áp dụng cho áp kế.') + h('2. Tính toán') + mp(omath(r('Δp=') + sub(r('p'), r('1')) + r('−') + sub(r('p'), r('2'))))
    + h('2.1 Hiệu chính', 2) + mp(omath(sub(r('p'), r('c')) + r('=p+Δp'))) + h('3. Báo cáo') + p('Ghi kết quả.'),
    [dict(latex='Δp = p_{1} − p_{2}', muc_chua='2. Tính toán'),
     dict(latex='p_{c} = p + Δp', muc_chua='2.1 Hiệu chính')])
mau('R19', 'rat_kho', 'Căn bậc n và phân số lồng nhiều tầng',
    h(S1) + mp(omath(sub(r('s'), r('p')), r('='),
                     rad(f(nary('∑', r('i=1'), r('k'), d(sub(r('n'), r('i')) + r('−1')) + subsup(r('s'), r('i'), r('2'))),
                           nary('∑', r('i=1'), r('k'), d(sub(r('n'), r('i')) + r('−1'))))))),
    [dict(latex='s_{p} = \\sqrt{\\frac{\\sum_{i=1}^{k} (n_{i} − 1) s_{i}^{2}}{\\sum_{i=1}^{k} (n_{i} − 1)}}', muc_chua=S1)])
mau('R20', 'rat_kho', 'Công thức Callendar–Van Dusen nghịch (dài, lồng căn, phân số, chỉ số)',
    h(S1) + mp(omath(r('t='), f(r('−A+') + rad(sup(r('A'), r('2')) + r('−4B') + d(r('1−') + f(sub(r('R'), r('t')), sub(r('R'), r('0'))))),
                              r('2B')))),
    [dict(latex='t = \\frac{−A + \\sqrt{A^{2} − 4B(1 − \\frac{R_{t}}{R_{0}})}}{2B}', muc_chua=S1)])


# ---- 10 tài liệu mẫu T01–T10 (data/omml): đáp án theo data/omml/README_nguon.md -------------
GOC = HERE.parents[1]          # test-case/chuc-nang-tinh-toan
REPO_REL = 'test-case/chuc-nang-tinh-toan'
W_ = '{%s}' % W
M_ = '{%s}' % M


def _doc_docx(path):
    """Trả về (tiêu đề, [mục chứa của từng công thức OMML theo thứ tự]).

    Tài liệu không dùng style heading; mục là dòng đánh số "2. Công thức" gần nhất phía trên.
    """
    import re
    import xml.etree.ElementTree as ET
    goc = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml'))
    tieu_de, muc, muc_chua = None, None, []
    for para in goc.iter(W_ + 'p'):
        chu = ''.join(x.text or '' for x in para.iter(W_ + 't')).strip()
        if chu and tieu_de is None:
            tieu_de = chu
        if re.match(r'^\d+(\.\d+)*\.?\s+\S', chu) and len(chu) < 80 and para.find(f'{W_}pPr/{W_}pStyle') is None:
            muc = chu
        muc_chua += [muc] * len(list(para.iter(M_ + 'oMath')))
    return tieu_de, muc_chua


def tai_lieu_mau():
    bo = json.loads((GOC / '01_nhan_dien' / 'bo_nhan_dien.json').read_text(encoding='utf-8'))['omml']
    out = []
    for so, file in enumerate(sorted({x['file'] for x in bo}), 1):
        ct = sorted((x for x in bo if x['file'] == file), key=lambda x: x['thu_tu'])
        tieu_de, muc_chua = _doc_docx(GOC / 'data' / 'omml' / file)
        assert len(muc_chua) == len(ct), (file, len(muc_chua), len(ct))
        out.append(dict(
            id=f'TL{so:02d}', muc='tai_lieu', nhom='tai_lieu_mau',
            mo_ta=f'Tài liệu mẫu có {len(ct)} công thức OMML (đáp án: data/omml/README_nguon.md)',
            file_tai_len=f'{REPO_REL}/data/omml/{file}',
            ten_tai_lieu=Path(file).stem, tieu_de_tai_lieu=tieu_de,
            gold=dict(
                so_cong_thuc=len(ct),
                so_ban_nhap_mong_doi=sum(x['co_dau_bang'] for x in ct),
                cong_thuc=[dict(fid=f'F{i:03d}', ma=x['id'], ten=x['ten'], latex=x['latex'], muc=muc_chua[i - 1],
                                co_dau_bang=x['co_dau_bang'])
                           for i, x in enumerate(ct, 1)],
            ),
            ghi_chu='Có công thức không có dấu "=": giao diện chưa liệt kê (ND-08), nên mẫu này hiện KHÔNG ĐẠT là đúng hiện trạng.'
                    if not all(x['co_dau_bang'] for x in ct) else '',
            ket_qua_thuc_te=dict(so_cong_thuc=None, cong_thuc=[], thong_bao=''),
            dat=None, ly_do_khong_dat='',
        ))
    return out


MUC_VN = {'de': 'Dễ', 'trung_binh': 'Trung bình', 'kho': 'Khó', 'rat_kho': 'Rất khó', 'tai_lieu': 'Tài liệu mẫu'}


def ghi_danh_sach(mau_list):
    """Bảng dễ đọc theo kiểu README_nguon.md: tên tài liệu → các công thức phải nhận được."""
    dong = ['# Bộ nhận diện: tài liệu và các công thức phải nhận được', '',
            'Sinh tự động bởi `bo_20_mau/01_nhan_dien/tao_mau.py`. Không sửa tay. Đáp án viết tay, không lấy từ hệ thống.', '',
            'Cách thử: tải từng file lên, mở tab **Công thức và phê duyệt**, đối chiếu danh sách công thức hệ thống nhận '
            'với danh sách dưới đây: **đúng số lượng, đúng thứ tự, LaTeX tương đương, đúng mục chứa**.', '',
            '| Mã | Nhóm | Tài liệu (tên khi tìm trên hệ thống) | File | Số công thức | Trong đó có "=" |',
            '|---|---|---|---|---|---|']
    for m in mau_list:
        g = m['gold']
        dong.append(f"| {m['id']} | {MUC_VN[m['muc']]} | {m['ten_tai_lieu']} | `{Path(m['file_tai_len']).name}` "
                    f"| {g['so_cong_thuc']} | {sum(c['co_dau_bang'] for c in g['cong_thuc'])} |")
    tong = sum(m['gold']['so_cong_thuc'] for m in mau_list)
    dong += [f'| | | **Tổng {len(mau_list)} tài liệu** | | **{tong}** | |', '']
    for m in mau_list:
        g = m['gold']
        dong += [f"## {m['id']} – {m['ten_tai_lieu']}: có {g['so_cong_thuc']} công thức", '']
        if m.get('tieu_de_tai_lieu'):
            dong.append(f"Tiêu đề trong file: {m['tieu_de_tai_lieu']}. ")
        dong.append(f"File: `{m['file_tai_len']}`. Đặc điểm: {m['mo_ta']}.")
        if m['ghi_chu']:
            dong.append(f"Ghi chú: {m['ghi_chu']}")
        dong.append('')
        if not g['cong_thuc']:
            dong.append('Không có công thức nào: hệ thống không được nhận thừa.')
        for i, c in enumerate(g['cong_thuc'], 1):
            dau = '' if c['co_dau_bang'] else ' _(không có "=")_'
            dong.append(f"{i}. {c['fid']} – {c['ten']}: `{c['latex']}` — mục \"{c['muc']}\"{dau}")
        dong.append('')
    (HERE / 'DANH_SACH_CONG_THUC.md').write_text('\n'.join(dong), encoding='utf-8')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for m in MAU:
        name = f"{m['id']}.docx"
        write_docx(OUT / name, m['body'])
        mot = len(m['dap_an']) == 1
        out.append(dict(
            id=m['id'], muc=m['muc'], nhom='mau_tong_hop', mo_ta=m['mo_ta'],
            file_tai_len=f'{REPO_REL}/bo_20_mau/01_nhan_dien/data/{name}',
            ten_tai_lieu=m['id'], tieu_de_tai_lieu=None,
            gold=dict(
                so_cong_thuc=len(m['dap_an']),
                so_ban_nhap_mong_doi=sum('=' in x['latex'] for x in m['dap_an']),
                cong_thuc=[dict(fid=f'F{i:03d}', ma=f"{m['id']}-{i}",
                                ten=x.get('ten') or (m['mo_ta'] if mot else f'Công thức {i}'),
                                latex=x['latex'], muc=x['muc_chua'], co_dau_bang='=' in x['latex'])
                           for i, x in enumerate(m['dap_an'], 1)],
            ),
            ghi_chu=m['ghi_chu'],
            ket_qua_thuc_te=dict(so_cong_thuc=None, cong_thuc=[], thong_bao=''),
            dat=None, ly_do_khong_dat='',
        ))
    out += tai_lieu_mau()
    for m in out:
        tc = ['ND-01', 'ND-03', 'ND-04', 'GD-02'] if m['gold']['so_cong_thuc'] else ['ND-02', 'ND-05']
        if not all(c['co_dau_bang'] for c in m['gold']['cong_thuc']):
            tc.append('ND-08')
        m['tieu_chi'] = tc
    (HERE / 'mau.json').write_text(json.dumps(dict(
        chuc_nang='Nhận diện công thức từ file',
        kich_ban='06_ui_playwright/kb1_nhan_dien.md',
        mo_ta='Mỗi mẫu là một tài liệu: tên tài liệu và danh sách công thức có trong đó (tên, LaTeX, mục chứa). '
              'Gồm 20 file tổng hợp (dễ → rất khó, data/D01..R20) và 10 tài liệu mẫu T01–T10 (data/omml, 26 công thức). '
              'Đáp án viết tay, không lấy từ hệ thống. Tải lên giao diện, mở tab Công thức và phê duyệt, đọc danh sách công thức. '
              'Bảng dễ đọc: DANH_SACH_CONG_THUC.md.',
        quy_tac_dat='ĐẠT khi: (1) số công thức thấy trên giao diện = gold.so_cong_thuc; (2) mỗi công thức '
                    'cùng thứ tự có LaTeX tương đương gold sau chuẩn hoá; (3) mục chứa (trong Chi tiết nguồn) '
                    'kết thúc bằng gold.muc. Chuẩn hoá LaTeX: bỏ khoảng trắng, \\left \\right, ngoặc {} bọc 1 ký tự; '
                    '\\times≡×, \\cdot≡·, -≡−, \\pm≡±, \\approx≡≈, lệnh Hy Lạp≡ký tự Unicode.',
        mau=out), ensure_ascii=False, indent=2), encoding='utf-8')
    ghi_danh_sach(out)
    print(f'Đã tạo {len(MAU)} file trong {OUT}; mau.json có {len(out)} tài liệu')


if __name__ == '__main__':
    main()
