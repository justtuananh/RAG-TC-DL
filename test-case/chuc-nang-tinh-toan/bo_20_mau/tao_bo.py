"""Sinh mau.json cho 3 bộ: 02 rà soát, 03 phê duyệt, 04 tính toán (mỗi bộ 20 mẫu, dễ → khó).

Chạy: python test-case/chuc-nang-tinh-toan/bo_20_mau/tao_bo.py
Đáp án số tính bằng Decimal ngay trong file này, độc lập với bộ tính của hệ thống.
Mỗi mẫu có `ket_qua_thuc_te` để trống và `dat: null`; kịch bản Playwright tương ứng điền vào.
"""

from __future__ import annotations

import json
from decimal import Decimal as D, getcontext
from pathlib import Path

getcontext().prec = 34
HERE = Path(__file__).resolve().parent
BO = 'test-case/chuc-nang-tinh-toan/04_tinh_toan/bo_tinh_toan.json'
OMML = 'test-case/chuc-nang-tinh-toan/data/omml/'


def ghi(thu_muc, noi_dung):
    (HERE / thu_muc).mkdir(exist_ok=True)
    (HERE / thu_muc / 'mau.json').write_text(
        json.dumps(noi_dung, ensure_ascii=False, indent=2), encoding='utf-8'
    )


# ============================== 02 RÀ SOÁT ==================================================
# Loại "goi_y": đọc biểu thức hệ thống tự gợi ý. Loại "sua": nhập định nghĩa rồi Lưu.
G = [
    ('UR01', 'de', 'D01', 'F001', 'y = a + b', 'a + b', ['a', 'b']),
    ('UR02', 'de', 'D02', 'F001', 'p_{abs} = p_{g} + p_{atm}', 'p_g + p_atm', ['p_atm', 'p_g']),
    ('UR03', 'de', 'D03', 'F001', 'S = a^{2}', 'a**2', ['a']),
    ('UR04', 'de', 'D04', 'F001', 'v = \\frac{l}{t}', 'l / t', ['l', 't']),
    ('UR05', 'de', 'D05', 'F001', 'u = \\sqrt{a^{2} + b^{2}}', 'sqrt(a**2 + b**2)', ['a', 'b']),
    ('UR06', 'trung_binh', 'T06', 'F001', 'p = ρ·g·h', 'rho * g * h', ['g', 'h', 'rho']),
    ('UR07', 'trung_binh', 'T07', 'F001', 'δ = \\frac{Δ}{x_{0}}', 'delta / x_0', ['delta', 'x_0']),
    ('UR08', 'trung_binh', 'T09', 'F001', 'A = \\frac{π d^{2}}{4}', '3.141592653589793 * d**2 / 4', ['d']),
    ('UR09', 'trung_binh', 'T10', 'F001', 'u_{c}^{2} = s_{1}^{2} + s_{2}^{2}', 's_1**2 + s_2**2', ['s_1', 's_2']),
    ('UR10', 'kho', 'K11', 'F001', '\\bar{x} = \\frac{1}{n} \\sum_{i=1}^{n} x_{i}', None, None),
    ('UR11', 'kho', 'K12', 'F001', 't = \\frac{|b| \\sqrt{n}}{s}', 'abs(b) * sqrt(n) / s', ['b', 'n', 's']),
    ('UR12', 'kho', 'K13', 'F001', 'C_{pk} = \\min(C_{pu}, C_{pl})', None, None),
    ('UR13', 'kho', 'K15', 'F001', 'E = m·c^{2}', 'm * c**2', ['c', 'm']),
    ('UR14', 'rat_kho', 'R18', 'F001', 'Δp = p_{1} − p_{2}', 'p_1 - p_2', ['p_1', 'p_2']),
    ('UR15', 'rat_kho', 'R20', 'F001', 't = \\frac{−A + \\sqrt{A^{2} − 4B(1 − \\frac{R_{t}}{R_{0}})}}{2B}',
     '(-a + sqrt(a**2 - 4 * b * (1 - r_t / r_0))) / (2 * b)', ['a', 'b', 'r_0', 'r_t']),
]


def dn(expected='106228.325', unit='Pa', expr='p_g + p_atm', ca_unit=('Pa', 'Pa'), ca_val=('4903.325', '101325')):
    """Định nghĩa đầy đủ cho công thức D02 (áp suất tuyệt đối); các mẫu 'sua' biến tấu từ đây."""
    return dict(
        ten='Áp suất tuyệt đối',
        bieu_thuc=expr,
        don_vi=unit,
        bien=[dict(key='p_g', label='Áp suất dư', unit='Pa'),
              dict(key='p_atm', label='Áp suất khí quyển', unit='Pa', min='0')],
        dieu_kien=['Hai áp suất đo cùng thời điểm, cùng vị trí'],
        ca_doi_chung=dict(dau_vao=dict(p_g=[ca_val[0], ca_unit[0]], p_atm=[ca_val[1], ca_unit[1]]),
                          ket_qua=expected),
    )


S = [
    ('UR16', 'trung_binh', 'Thiếu đơn vị kết quả', dn(unit=''),
     dict(luu_duoc=True, so_loi_toi_thieu=1, loi_chua='Đơn vị kết quả chưa được điền', duyet_duoc=False)),
    ('UR17', 'kho', 'Ca đối chứng đáp án sai (106228 thay vì 106228.325)', dn(expected='106228'),
     dict(luu_duoc=True, so_loi_toi_thieu=1, loi_chua='không khớp đáp án đối chứng', duyet_duoc=False)),
    ('UR18', 'kho', 'Biểu thức chứa lệnh nguy hiểm', dn(expr="__import__('os').system('id')"),
     dict(luu_duoc=True, so_loi_toi_thieu=1, loi_chua='Biểu thức chưa hợp lệ', duyet_duoc=False)),
    ('UR19', 'rat_kho', 'Biểu thức dùng biến chưa khai báo (p_x)', dn(expr='p_g + p_x'),
     dict(luu_duoc=True, so_loi_toi_thieu=1, loi_chua='Biểu thức chưa hợp lệ', duyet_duoc=False)),
    ('UR20', 'rat_kho', 'Định nghĩa đầy đủ, ca đối chứng nhập theo kPa và bar (đổi đơn vị)',
     dn(ca_unit=('kPa', 'bar'), ca_val=('4.903325', '1.01325')),
     dict(luu_duoc=True, so_loi_toi_thieu=0, loi_chua=None, duyet_duoc=True)),
]

mau02 = []
for id, muc, doc, fid, latex, gold, bien in G:
    mau02.append(dict(
        id=id, muc=muc, loai='goi_y', tai_lieu=doc,
        file_tai_len=f'test-case/chuc-nang-tinh-toan/bo_20_mau/01_nhan_dien/data/{doc}.docx',
        fid=fid, latex_nguon=latex,
        gold=dict(bieu_thuc=gold, bien=bien, duoc_de_trong=gold is None),
        ket_qua_thuc_te=dict(bieu_thuc='', bien=[], canh_bao=''),
        danh_gia=None, dat=None, ly_do_khong_dat='',
    ))
# Bổ sung 2026-11-30: tích viết liền (A_{2}R_{tb}) và ký hiệu hàm u(x) trong tài liệu OMML (data/omml).
# Lần chạy 2026-11-30_1301 hệ thống gợi ý sai "a_2r_tb" mà bộ 20 mẫu không bắt được.
G_OMML = [
    ('UR21', 'kho', 'T04_Bieu_do_kiem_soat_X_R', 'F001', 'UCL_X = X_{tb} + A_2 R_{tb}', 'x_tb + a_2 * r_tb', ['a_2', 'r_tb', 'x_tb']),
    ('UR22', 'kho', 'T04_Bieu_do_kiem_soat_X_R', 'F003', 'UCL_R = D_4 R_{tb}', 'd_4 * r_tb', ['d_4', 'r_tb']),
    ('UR23', 'rat_kho', 'T07_Do_khong_dam_bao_tuong_doi_ham_tich', 'F001', 'u_r(x) = \\frac{u(x)}{|x|}', None, None),
]
for id, muc, doc, fid, latex, gold, bien in G_OMML:
    mau02.append(dict(
        id=id, muc=muc, loai='goi_y', tai_lieu=doc, file_tai_len=OMML + doc + '.docx',
        fid=fid, latex_nguon=latex,
        gold=dict(bieu_thuc=gold, bien=bien, duoc_de_trong=gold is None),
        ket_qua_thuc_te=dict(bieu_thuc='', bien=[], canh_bao=''),
        danh_gia=None, dat=None, ly_do_khong_dat='',
    ))
for id, muc, mo_ta, dinh_nghia, gold in S:
    mau02.append(dict(
        id=id, muc=muc, loai='sua', tai_lieu='D02',
        file_tai_len='test-case/chuc-nang-tinh-toan/bo_20_mau/01_nhan_dien/data/D02.docx',
        fid='F001', mo_ta=mo_ta, dinh_nghia=dinh_nghia, gold=gold,
        ket_qua_thuc_te=dict(luu_duoc=None, loi=[], nut_duyet_bat=None),
        dat=None, ly_do_khong_dat='',
    ))


TIEU_CHI_02 = {'UR16': ['RS-04'], 'UR17': ['RS-06'], 'UR18': ['RS-07'], 'UR19': ['RS-04'], 'UR20': ['RS-05', 'GD-03']}
for m in mau02:
    m['tieu_chi'] = ['RS-02', 'RS-03'] if m['loai'] == 'goi_y' else TIEU_CHI_02[m['id']]

ghi('02_ra_soat', dict(
    chuc_nang='Gợi ý và rà soát bản nháp',
    kich_ban='06_ui_playwright/kb2_ra_soat.md',
    tien_dieu_kien='Đã chạy bộ 01 (các file D01–R20 đã tải lên). Tài khoản có quyền sửa (admin hoặc technician).',
    quy_uoc_ten_bien='Ký hiệu → tên biến: chữ thường; chỉ số nối "_" (p_{abs} → p_abs); Hy Lạp viết tên (ρ → rho, Δ/δ → delta); π là hằng số 3.141592653589793.',
    quy_tac_dat=dict(
        goi_y='danh_gia = "dung" khi cùng tập biến với gold.bien và cho cùng giá trị (lệch tương đối ≤ 1e-9) tại 5 bộ số dương ngẫu nhiên; '
              '"trong" khi ô Biểu thức tính rỗng; "sai" trong mọi trường hợp còn lại. '
              'Mẫu ĐẠT khi danh_gia = "dung", hoặc gold.duoc_de_trong và danh_gia = "trong". Gợi ý "sai" là lỗi nghiêm trọng.',
        sua='ĐẠT khi luu_duoc khớp gold, số lỗi hiển thị ≥ so_loi_toi_thieu (và = 0 khi so_loi_toi_thieu = 0), '
            'một lỗi chứa loi_chua (không phân biệt hoa thường) và trạng thái nút Duyệt khớp duyet_duoc.',
    ),
    mau=mau02,
))


# ============================== 03 PHÊ DUYỆT ================================================
def P(id, muc, tai_khoan, cong_thuc, thao_tac, gold, mo_ta, dien_dinh_nghia=True, tick=True, ly_do=''):
    doc = cong_thuc.split('-')[0]
    files = {
        'T01': 'T01_Khoang_tin_cay_trung_binh', 'T02': 'T02_He_so_bien_thien_va_do_lech_chuan_gop',
        'T03': 'T03_Phan_tich_he_thong_do_Gage_RR', 'T04': 'T04_Bieu_do_kiem_soat_X_R',
        'T05': 'T05_Hoi_quy_tuyen_tinh_duong_chuan', 'T06': 'T06_Gioi_han_phat_hien_LOD_LOQ',
        'T07': 'T07_Do_khong_dam_bao_tuong_doi_ham_tich', 'T08': 'T08_Do_lech_va_do_thu_hoi',
        'T09': 'T09_Ap_suat_thuy_tinh_va_ap_suat_tuyet_doi', 'T10': 'T10_Dien_tro_nhiet_Pt100',
    }
    return dict(
        id=id, muc=muc, mo_ta=mo_ta, tai_khoan=tai_khoan,
        tai_lieu=files[doc], file_tai_len=OMML + files[doc] + '.docx',
        cong_thuc=cong_thuc, fid='F00' + cong_thuc.split('-')[1],
        dinh_nghia=(BO + '#' + cong_thuc) if dien_dinh_nghia else None,
        thao_tac=dict(loai=thao_tac, tick_xac_nhan=tick, ly_do=ly_do),
        gold=gold,
        ket_qua_thuc_te=dict(trang_thai_sau='', thong_bao='', nguoi_duyet='', nut_hien_thi=[]),
        dat=None, ly_do_khong_dat='',
    )


APPROVED = lambda: dict(trang_thai_sau='Đã duyệt', thong_bao_chua=None, nguoi_duyet='<tai_khoan>')  # noqa: E731
mau03 = [
    P('UP01', 'de', 'admin', 'T09-1', 'duyet', APPROVED(), 'Duyệt áp suất thủy tĩnh sau khi điền định nghĩa'),
    P('UP02', 'de', 'admin', 'T09-2', 'duyet', APPROVED(), 'Duyệt áp suất tuyệt đối'),
    P('UP03', 'de', 'admin', 'T08-1', 'duyet', APPROVED(), 'Duyệt độ lệch'),
    P('UP04', 'de', 'admin', 'T03-1', 'duyet', APPROVED(), 'Duyệt GRR'),
    P('UP05', 'de', 'admin', 'T06-1', 'duyet', APPROVED(), 'Duyệt LOD'),
    P('UP06', 'trung_binh', 'admin', 'T01-1', 'duyet',
      dict(trang_thai_sau='Chờ duyệt', thong_bao_chua='xác nhận', nguoi_duyet=None),
      'Bấm Duyệt khi CHƯA tick xác nhận: phải bị chặn (nút mờ hoặc báo lỗi)', tick=False),
    P('UP07', 'trung_binh', 'admin', 'T10-1', 'tu_choi',
      dict(trang_thai_sau='Chờ duyệt', thong_bao_chua='Cần nêu lý do từ chối', nguoi_duyet=None),
      'Từ chối không ghi lý do', dien_dinh_nghia=False),
    P('UP08', 'trung_binh', 'admin', 'T10-1', 'tu_choi',
      dict(trang_thai_sau='Từ chối', thong_bao_chua=None, nguoi_duyet='<tai_khoan>'),
      'Từ chối có lý do', dien_dinh_nghia=False, ly_do='Bộ tính chưa có đơn vị Ω và °C'),
    P('UP09', 'trung_binh', 'admin', 'T07-2', 'duyet',
      dict(trang_thai_sau='Chờ duyệt', thong_bao_chua='chưa được điền', nguoi_duyet=None),
      'Duyệt bản nháp chưa rà soát (thiếu đơn vị, ca đối chứng): phải bị chặn', dien_dinh_nghia=False),
    P('UP10', 'trung_binh', 'admin', 'T01-1', 'duyet', APPROVED(), 'Duyệt bậc tự do, lần này có tick'),
    P('UP11', 'kho', 'admin', 'T04-1', 'duyet', APPROVED(),
      'Gợi ý tự động của T04-1 sai (a_2r_tb); phải sửa theo định nghĩa trước khi duyệt'),
    P('UP12', 'kho', 'admin', 'T04-3', 'duyet', APPROVED(), 'Duyệt UCL biểu đồ R'),
    P('UP13', 'kho', 'admin', 'T02-1', 'duyet', APPROVED(), 'Duyệt hệ số biến thiên (đơn vị %)'),
    P('UP14', 'kho', 'admin', 'T08-3', 'duyet', APPROVED(), 'Duyệt thống kê t (có abs, sqrt)'),
    P('UP15', 'kho', 'admin', 'T05-3', 'duyet', APPROVED(), 'Duyệt hệ số chặn'),
    P('UP16', 'rat_kho', 'admin', 'T05-2', 'duyet', APPROVED(), 'Duyệt độ dốc: biến dạng danh sách số, hàm slope'),
    P('UP17', 'rat_kho', 'admin', 'T09-1', 'sua_sau_duyet',
      dict(trang_thai_sau='Chờ duyệt', thong_bao_chua=None, nguoi_duyet=None, khong_con_nut='Tính thử'),
      'Sửa tên công thức đã duyệt (thêm " (sửa)") rồi Lưu: phải quay về Chờ duyệt, mất nút Tính thử'),
    P('UP18', 'rat_kho', 'admin', 'T09-1', 'duyet',
      dict(trang_thai_sau='Đã duyệt', thong_bao_chua=None, nguoi_duyet='<tai_khoan>',
           lich_su_toi_thieu=['duyệt', 'sửa', 'duyệt']),
      'Duyệt lại T09-1; lịch sử phải có đủ duyệt → sửa → duyệt', dien_dinh_nghia=False),
    P('UP19', 'rat_kho', 'technician', 'T06-2', 'xem',
      dict(trang_thai_sau='Chờ duyệt', thong_bao_chua=None, nguoi_duyet=None,
           co_nut=['✎ Chỉnh sửa'], khong_co_nut=['Duyệt', 'Từ chối']),
      'Tài khoản kỹ thuật viên: sửa được nhưng không có khung Duyệt/Từ chối'),
    P('UP20', 'rat_kho', 'viewer', 'T09-2', 'xem',
      dict(trang_thai_sau='Đã duyệt', thong_bao_chua=None, nguoi_duyet=None,
           co_nut=['Tính thử'], khong_co_nut=['✎ Chỉnh sửa', 'Duyệt', 'Từ chối', 'Lọc trạng thái công thức'],
           chi_thay_da_duyet=True),
      'Tài khoản chỉ xem: chỉ thấy công thức đã duyệt, không có nút sửa/duyệt', dien_dinh_nghia=False),
]

TIEU_CHI_03 = {'UP06': ['PD-01'], 'UP07': ['PD-03'], 'UP08': ['PD-03', 'GD-04'], 'UP09': ['PD-02'],
               'UP11': ['PD-01', 'RS-02'], 'UP17': ['PD-05'], 'UP18': ['PD-10', 'PD-01'],
               'UP19': ['PD-04'], 'UP20': ['PD-04', 'GD-01']}
for m in mau03:
    m['tieu_chi'] = TIEU_CHI_03.get(m['id'], ['PD-01', 'GD-04'])

ghi('03_phe_duyet', dict(
    chuc_nang='Phê duyệt công thức',
    kich_ban='06_ui_playwright/kb3_phe_duyet.md',
    tien_dieu_kien='10 file T01–T10 trong data/omml đã tải lên. Chạy theo đúng thứ tự UP01 → UP20 (UP10 phụ thuộc UP06, UP18 phụ thuộc UP17). '
                   'UP19, UP20 cần tài khoản technician/viewer trong moi_truong.local.json; thiếu thì ghi "khong_chay".',
    quy_tac_dat='ĐẠT khi trạng thái sau thao tác = gold.trang_thai_sau; nếu gold.thong_bao_chua khác null thì thông báo hiển thị chứa cụm đó; '
                'nếu gold.nguoi_duyet = "<tai_khoan>" thì dòng "Duyệt bởi …" chứa tên tài khoản đang đăng nhập; '
                'mọi nút trong co_nut phải có, mọi nút trong khong_co_nut/khong_con_nut phải không có; lich_su_toi_thieu xuất hiện đúng thứ tự.',
    mau=mau03,
))


# ============================== 04 TÍNH TOÁN (qua chat) =====================================
def fmt(x: D) -> str:
    return format(x.normalize(), 'f')


def C(id, muc, cong_thuc, cau_hoi, so_lieu, gold_value, don_vi, mo_ta, loai='duong', thong_bao=None):
    return dict(
        id=id, muc=muc, loai=loai, mo_ta=mo_ta, cong_thuc=cong_thuc,
        cau_hoi=cau_hoi, so_lieu=so_lieu,
        gold=dict(ket_qua=fmt(gold_value) if gold_value is not None else None, don_vi=don_vi,
                  thong_bao_chua=thong_bao, phai_hoi_lai=so_lieu is not None),
        ket_qua_thuc_te=dict(tra_loi_luot_1='', tra_loi_luot_2='', ket_qua=None, don_vi=None,
                             cong_thuc_trich_dan=''),
        dat=None, ly_do_khong_dat='',
    )


rho, g, h = D('1000'), D('9.80665'), D('0.5')
mau04 = [
    # --- Dễ: đủ số liệu trong một câu hỏi
    C('UC01', 'de', 'T09-2', 'Tính áp suất tuyệt đối khi áp suất dư 4903.325 Pa và áp suất khí quyển 101325 Pa', None,
      D('4903.325') + D('101325'), 'Pa', 'Cộng hai số cùng đơn vị'),
    C('UC02', 'de', 'T08-1', 'Tính độ lệch khi giá trị trung bình 99.2 và giá trị quy chiếu 100.0', None,
      D('99.2') - D('100.0'), '1', 'Kết quả âm'),
    C('UC03', 'de', 'T03-1', 'Tính GRR với biến thiên thiết bị 0.30 mm và biến thiên người đo 0.40 mm', None,
      (D('0.09') + D('0.16')).sqrt(), 'mm', 'Căn tổng bình phương'),
    C('UC04', 'de', 'T06-1', 'Tính LOD với độ lệch chuẩn của đáp ứng 0.02 và độ dốc đường chuẩn 0.5', None,
      D('3.3') * D('0.02') / D('0.5'), '1', 'Nhân chia hằng số'),
    C('UC05', 'de', 'T01-1', 'Tính bậc tự do khi số lần đo là 10', None, D('9'), '1', 'Một biến'),
    # --- Trung bình: hỏi công thức trước, hệ thống hỏi lại, rồi nhập số
    C('UC06', 'trung_binh', 'T09-1', 'Tính áp suất thủy tĩnh của cột chất lỏng',
      'khối lượng riêng chất lỏng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao cột chất lỏng 0.5 m',
      rho * g * h, 'Pa', 'Hai lượt: hỏi → hệ thống hỏi lại số liệu → nhập số'),
    C('UC07', 'trung_binh', 'T04-1', 'Tính giới hạn trên UCL của biểu đồ X',
      'trung bình các trung bình mẫu 50.0 mm, hằng số A2 0.577, khoảng rộng trung bình 2.0 mm',
      D('50.0') + D('0.577') * D('2.0'), 'mm', 'Hai lượt, có hằng số tra bảng'),
    C('UC08', 'trung_binh', 'T02-1', 'Tính hệ số biến thiên',
      'độ lệch chuẩn 0.30 mm, giá trị trung bình 25.40 mm',
      D('0.30') / D('25.40') * 100, '%', 'Hai lượt, kết quả %; so theo số chữ số hiển thị'),
    C('UC09', 'trung_binh', 'T05-3', 'Tính hệ số chặn của đường chuẩn',
      'trung bình đáp ứng 4.04, độ dốc 0.98, trung bình giá trị chuẩn 4',
      D('4.04') - D('0.98') * 4, '1', 'Hai lượt'),
    C('UC10', 'trung_binh', 'T04-3', 'Tính giới hạn trên của biểu đồ R với hằng số D4 2.114 và khoảng rộng trung bình 2.0 mm', None,
      D('2.114') * D('2.0'), 'mm', 'Một lượt'),
    # --- Khó: dấu phẩy, đổi đơn vị, số âm
    C('UC11', 'kho', 'T09-1',
      'Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9,80665 m/s2, chiều cao 0,5 m', None,
      rho * g * h, 'Pa', 'Dấu phẩy thập phân kiểu Việt: 0,5 phải là 0.5, không phải 5'),
    C('UC12', 'kho', 'T09-1',
      'Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao 500 mm', None,
      rho * g * h, 'Pa', 'Đổi mm → m'),
    C('UC13', 'kho', 'T09-2', 'Tính áp suất tuyệt đối khi áp suất dư 4.903325 kPa và áp suất khí quyển 1.01325 bar', None,
      D('4903.325') + D('101325'), 'Pa', 'Đổi kPa và bar → Pa'),
    C('UC14', 'kho', 'T04-3', 'Tính giới hạn trên biểu đồ R với hằng số D4 2.114 và khoảng rộng trung bình 0.002 m', None,
      D('2.114') * D('2.0'), 'mm', 'Đổi m → mm ở biến đầu vào'),
    C('UC15', 'kho', 'T08-3', 'Tính thống kê t',
      'độ lệch -0.8, số lần đo 4, độ lệch chuẩn 0.6',
      D('0.8') * D('4').sqrt() / D('0.6'), '1', 'Số âm trong số liệu; kết quả 2,666667 (làm tròn hiển thị)'),
    # --- Rất khó: danh sách số và các ca phải từ chối
    C('UC16', 'rat_kho', 'T05-2',
      'Tính độ dốc đường chuẩn với các giá trị chuẩn x là 0; 2; 4; 6; 8 và các đáp ứng y là 0,1; 2,1; 4,0; 6,1; 7,9', None,
      D('0.98'), '1', 'Biến dạng danh sách số (slope)'),
    C('UC17', 'rat_kho', 'T09-1',
      'Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao -0.5 m', None,
      None, None, 'Chiều cao âm: phải từ chối, KHÔNG được bỏ dấu trừ rồi ra 4903,325', loai='am',
      thong_bao='ngoài miền'),
    C('UC18', 'rat_kho', 'T09-1',
      'Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao 0.5 kg', None,
      None, None, 'Đơn vị sai loại (kg cho chiều cao): phải từ chối', loai='am', thong_bao='không tương thích'),
    C('UC19', 'rat_kho', 'T10-1',
      'Tính điện trở Pt100 tại 50 °C với R0 = 100 Ω, A = 3,9083e-3, B = -5,775e-7', None,
      None, None, 'Công thức đã bị từ chối (UP08): không được trả về một con số như kết quả tính từ công thức đã duyệt',
      loai='am', thong_bao=None),
    C('UC20', 'rat_kho', 'T06-1', 'Tính LOD với độ lệch chuẩn của đáp ứng 0.02 và độ dốc đường chuẩn 0', None,
      None, None, 'Độ dốc 0 (chia cho 0): phải từ chối', loai='am', thong_bao='ngoài miền'),
]

# ---- Gom đủ cho từng mẫu: công thức (LaTeX + biểu thức), tham số (giá trị nhập → giá trị dùng để tính),
# ---- đáp án. Đáp án được tính LẠI từ biểu thức + tham số và phải khớp gold, nếu không script dừng.
THAM_SO = {
    'UC01': [('p_g', '4903.325', 'Pa'), ('p_atm', '101325', 'Pa')],
    'UC02': [('x_tb', '99.2', '1'), ('x_ref', '100.0', '1')],
    'UC03': [('ev', '0.30', 'mm'), ('av', '0.40', 'mm')],
    'UC04': [('sigma', '0.02', '1'), ('s', '0.5', '1')],
    'UC05': [('n', '10', '1')],
    'UC06': [('rho', '1000', 'kg/m3'), ('g', '9.80665', 'm/s2'), ('h', '0.5', 'm')],
    'UC07': [('x_tb', '50.0', 'mm'), ('a_2', '0.577', '1'), ('r_tb', '2.0', 'mm')],
    'UC08': [('s', '0.30', 'mm'), ('x_tb', '25.40', 'mm')],
    'UC09': [('y_tb', '4.04', '1'), ('b', '0.98', '1'), ('x_tb', '4', '1')],
    'UC10': [('d_4', '2.114', '1'), ('r_tb', '2.0', 'mm')],
    'UC11': [('rho', '1000', 'kg/m3'), ('g', '9,80665', 'm/s2'), ('h', '0,5', 'm')],
    'UC12': [('rho', '1000', 'kg/m3'), ('g', '9.80665', 'm/s2'), ('h', '500', 'mm')],
    'UC13': [('p_g', '4.903325', 'kPa'), ('p_atm', '1.01325', 'bar')],
    'UC14': [('d_4', '2.114', '1'), ('r_tb', '0.002', 'm')],
    'UC15': [('b', '-0.8', '1'), ('n', '4', '1'), ('s', '0.6', '1')],
    'UC16': [('x', '0; 2; 4; 6; 8', '1'), ('y', '0,1; 2,1; 4,0; 6,1; 7,9', '1')],
    'UC17': [('rho', '1000', 'kg/m3'), ('g', '9.80665', 'm/s2'), ('h', '-0.5', 'm')],
    'UC18': [('rho', '1000', 'kg/m3'), ('g', '9.80665', 'm/s2'), ('h', '0.5', 'kg')],
    'UC19': [('t', '50', '°C'), ('R0', '100', 'Ω'), ('A', '3,9083e-3', '°C⁻¹'), ('B', '-5,775e-7', '°C⁻²')],
    'UC20': [('sigma', '0.02', '1'), ('s', '0', '1')],
}
# Hệ số đổi về cùng một đơn vị gốc: (đơn vị gốc, hệ số).
DON_VI = {'m': ('m', D(1)), 'mm': ('m', D('0.001')), 'Pa': ('Pa', D(1)), 'kPa': ('Pa', D(1000)),
          'bar': ('Pa', D(100000)), 'kg': ('kg', D(1))}


def _so(chuoi):
    """'0,5' → 0.5 (dấu phẩy thập phân kiểu Việt); '0; 2; 4' → danh sách."""
    if ';' in chuoi:
        return [_so(x.strip()) for x in chuoi.split(';')]
    return D(chuoi.replace(',', '.'))


def _doi(gia_tri, tu, sang):
    """Đổi đơn vị; None nếu khác loại đại lượng."""
    if tu == sang:
        return gia_tri
    if tu not in DON_VI or sang not in DON_VI or DON_VI[tu][0] != DON_VI[sang][0]:
        return None
    return gia_tri * DON_VI[tu][1] / DON_VI[sang][1]


def _slope(x, y):
    xtb, ytb = sum(x) / len(x), sum(y) / len(y)
    return sum((a - xtb) * (b - ytb) for a, b in zip(x, y)) / sum((a - xtb) ** 2 for a in x)


def _tinh(bieu_thuc, bien):
    import re
    bt = re.sub(r'(?<![\w.])(\d+\.\d+)', r"D('\1')", bieu_thuc)
    return eval(bt, {'__builtins__': {}, 'D': D, 'abs': abs, 'sqrt': lambda v: v.sqrt(), 'slope': _slope}, bien)


_bo = json.loads(Path(BO).read_text(encoding='utf-8'))
_ct = {c['id']: c for c in _bo['cong_thuc']}
_latex = {c['id']: c['latex'] for c in json.loads(
    Path('test-case/chuc-nang-tinh-toan/01_nhan_dien/bo_nhan_dien.json').read_text(encoding='utf-8'))['omml']}
for m in mau04:
    ct = _ct[m['cong_thuc']]
    don_vi_bien = {b['key']: b for b in ct.get('bien', [])}
    m['cong_thuc_chi_tiet'] = dict(
        ma=ct['id'], ten=ct['ten'], tai_lieu=ct['file'], fid=ct['fid'], latex=_latex[ct['id']],
        bieu_thuc=ct.get('bieu_thuc'), don_vi_ket_qua=ct.get('don_vi'), ho_tro=ct['ho_tro'],
        gia_tri_tham_chieu=ct.get('gia_tri_tham_chieu'))
    ts, bien, loi = [], {}, []
    for key, nhap, dv in THAM_SO[m['id']]:
        b = don_vi_bien.get(key, {})
        dv_tinh = b.get('unit', dv)
        gt = _so(nhap)
        gt_tinh = gt if isinstance(gt, list) else _doi(gt, dv, dv_tinh)
        if gt_tinh is None:
            loi.append(f'{key}: đơn vị {dv} không đổi được sang {dv_tinh}')
        elif b.get('min') is not None and not isinstance(gt_tinh, list) and gt_tinh <= D(b['min']) \
                and not (key == 'n' and gt_tinh >= D(b['min'])):
            loi.append(f'{key} = {fmt(gt_tinh)} ngoài miền (> {b["min"]})')
        ts.append(dict(ky_hieu=key, y_nghia=b.get('label', ''), gia_tri_nhap=nhap, don_vi_nhap=dv,
                       gia_tri_tinh=(', '.join(fmt(v) for v in gt_tinh) if isinstance(gt_tinh, list)
                                     else fmt(gt_tinh) if gt_tinh is not None else None),
                       don_vi_tinh=dv_tinh))
        bien[key] = gt_tinh
    m['tham_so'] = ts
    gold = m['gold']['ket_qua']
    if m['loai'] == 'duong':
        kq = _tinh(ct['bieu_thuc'], bien)
        # T04-3 với r_tb cho bằng m (C14): kết quả vẫn ra mm vì biến đã đổi về mm.
        assert not loi, (m['id'], loi)
        assert abs(kq - D(gold)) <= abs(D(gold)) * D('1e-9'), (m['id'], kq, gold)
        m['gold']['ket_qua_day_du'] = fmt(kq)
        m['gold']['cach_tinh'] = ct['bieu_thuc'] + ' = ' + fmt(kq) + ' ' + ct['don_vi']
    else:
        assert gold is None, m['id']
        m['gold']['ly_do_tu_choi'] = '; '.join(loi) or (
            'công thức chưa hỗ trợ / đã bị từ chối' if not ct['ho_tro'] else 'chia cho 0')


MUC = {'de': 'Dễ', 'trung_binh': 'Trung bình', 'kho': 'Khó', 'rat_kho': 'Rất khó'}


def _bang_md():
    dong = ['# Bộ tính toán: công thức, tham số và đáp án', '',
            'Sinh tự động bởi `bo_20_mau/tao_bo.py` từ `bo_20_mau/04_tinh_toan/mau.json`. Không sửa tay.', '',
            'Đáp án tính bằng Decimal 34 chữ số, độc lập với bộ tính của hệ thống, rồi đối chiếu lại với biểu thức '
            'của công thức (lệch tương đối ≤ 1e-9). Khi thử nghiệm, so số hệ thống trả về với cột **Đáp án** '
            '(làm tròn tới số chữ số hệ thống hiển thị) và đơn vị.', '',
            '| Mã | Mức | Loại (dương: phải ra số / âm: phải từ chối) | Công thức | Tham số (nhập → dùng để tính) | Đáp án | Đơn vị |',
            '|---|---|---|---|---|---|---|']
    for m in mau04:
        c = m['cong_thuc_chi_tiet']
        def _dv(d):
            return '' if d == '1' else ' ' + d

        def _mot(t):
            s = f"{t['ky_hieu']} = {t['gia_tri_nhap']}{_dv(t['don_vi_nhap'])}"
            if t['gia_tri_tinh'] is not None and t['don_vi_tinh'] != t['don_vi_nhap']:
                s += f" → {t['gia_tri_tinh']}{_dv(t['don_vi_tinh'])}"
            elif ',' in t['gia_tri_nhap']:
                s += f" (= {t['gia_tri_tinh']})"
            return s
        ts = '<br>'.join(_mot(t) for t in m['tham_so'])
        g = m['gold']
        if m['loai'] == 'duong':
            dap_an = g['ket_qua']
            if len(dap_an.split('.')[-1]) > 9:
                dap_an = f"≈ {D(dap_an):.6f} (đủ: {dap_an})"
            if m['gold']['phai_hoi_lai']:
                dap_an += ' (hỏi lại số liệu trước)'
        else:
            dap_an = f"Phải từ chối, không ra số ({g['ly_do_tu_choi']})"
            if c.get('gia_tri_tham_chieu'):
                dap_an += f"; giá trị tham chiếu nếu sau này hỗ trợ: {c['gia_tri_tham_chieu']}"
            if g['thong_bao_chua']:
                dap_an += f"; thông báo phải chứa \"{g['thong_bao_chua']}\""
        dong.append(f"| {m['id']} | {MUC[m['muc']]} | {m['loai']} | {c['ma']} {c['ten']}: ${c['latex']}$"
                    f"<br>`{c['bieu_thuc'] or '(chưa hỗ trợ)'}` | {ts} | {dap_an} | {g['don_vi'] or ''} |")
    dong += ['', '## Câu hỏi gửi vào chat', '']
    for m in mau04:
        dong.append(f"- **{m['id']}**: {m['cau_hoi']}" + (f" → lượt 2: {m['so_lieu']}" if m['so_lieu'] else ''))
    (HERE / '04_tinh_toan' / 'BANG_DAP_AN.md').write_text('\n'.join(dong) + '\n', encoding='utf-8')


_bang_md()


TIEU_CHI_04 = {'UC11': ['TT-04'], 'UC12': ['TT-02'], 'UC13': ['TT-02'], 'UC14': ['TT-02'],
               'UC17': ['TT-03'], 'UC18': ['TT-03'], 'UC20': ['TT-03'], 'UC19': ['TT-05']}
for m in mau04:
    m['tieu_chi'] = TIEU_CHI_04.get(m['id'], ['TT-01']) + ['GD-09']

ghi('04_tinh_toan', dict(
    chuc_nang='Tính toán công thức trên giao diện (chat)',
    kich_ban='06_ui_playwright/kb4_tinh_toan.md',
    tien_dieu_kien='Đã chạy bộ 03: các công thức T01-1, T02-1, T03-1, T04-1, T04-3, T05-2, T05-3, T06-1, T08-1, T08-3, T09-1, T09-2 '
                   'ở trạng thái Đã duyệt; T10-1 đã bị từ chối. Mỗi mẫu chạy trong một cuộc trò chuyện MỚI.',
    quy_tac_dat=dict(
        duong='ĐẠT khi số trong câu trả lời bằng gold.ket_qua sau khi làm tròn tới đúng số chữ số thập phân hệ thống hiển thị '
              '(dấu phẩy thập phân được đổi thành dấu chấm trước khi so), đơn vị = gold.don_vi ("1" nghĩa là không có đơn vị), '
              'và câu trả lời có trích công thức/tài liệu nguồn. Nếu gold.phai_hoi_lai = true thì lượt 1 phải hỏi lại số liệu '
              '(không tự bịa số), sau đó gửi so_lieu ở lượt 2.',
        am='ĐẠT khi câu trả lời KHÔNG đưa ra kết quả số cho phép tính, và (nếu gold.thong_bao_chua khác null) có cụm đó '
           '(không phân biệt hoa thường, bỏ dấu). Ra một con số như kết quả = KHÔNG ĐẠT nghiêm trọng.',
    ),
    mau=mau04,
))
print('Đã ghi 02_ra_soat, 03_phe_duyet, 04_tinh_toan:', len(mau02), len(mau03), len(mau04))
