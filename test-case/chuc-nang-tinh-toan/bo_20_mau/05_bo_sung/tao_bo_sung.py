"""Sinh bộ KB5 bổ sung: các mẫu cho tiêu chí BB mà KB1–KB4 không kiểm.

Chạy: python3 test-case/chuc-nang-tinh-toan/bo_20_mau/05_bo_sung/tao_bo_sung.py
Ghi: data/HONG.docx, data/DOI_DUOI.pdf, data/SAU_LOI.docx và mau.json.

Chạy SAU KB4: UB21 xoá tài liệu T09 (nguồn của công thức đã duyệt) để kiểm PD-07.
Đáp án viết tay, không lấy từ hệ thống.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOC = HERE.parents[1]                       # test-case/chuc-nang-tinh-toan
REPO_REL = 'test-case/chuc-nang-tinh-toan'
DATA = HERE / 'data'
sys.path.insert(0, str(HERE.parent / '01_nhan_dien'))
from tao_mau import h, mp, omath, r, write_docx  # noqa: E402

T06 = 'T06_Gioi_han_phat_hien_LOD_LOQ'
T08 = 'T08_Do_lech_va_do_thu_hoi'
T09 = 'T09_Ap_suat_thuy_tinh_va_ap_suat_tuyet_doi'
T04 = 'T04_Bieu_do_kiem_soat_X_R'
OMML = f'{REPO_REL}/data/omml/'


def tao_file():
    DATA.mkdir(parents=True, exist_ok=True)
    # Đổi đuôi: nội dung chữ thường nhưng mang đuôi .docx / .pdf.
    (DATA / 'HONG.docx').write_bytes('Đây là tệp chữ thường, không phải Word.\n'.encode())
    (DATA / 'DOI_DUOI.pdf').write_bytes('Tệp chữ thường đổi đuôi thành .pdf, không phải PDF.\n'.encode())
    # Tệp hợp lệ, nội dung mới (không trùng tệp nào khác), để chứng minh hàng đợi không treo.
    write_docx(DATA / 'SAU_LOI.docx', h('1. Công thức tính') + mp(omath(r('z=x−y'))))


def U(id, muc, tieu_chi, cach, mo_ta, buoc, gold, tai_khoan='admin'):
    return dict(id=id, muc=muc, tieu_chi=tieu_chi, cach=cach, tai_khoan=tai_khoan, mo_ta=mo_ta,
                buoc=buoc, gold=gold, ket_qua_thuc_te={}, dat=None, ly_do_khong_dat='')


def bo_mau():
    t09_sha = hashlib.sha256((GOC / 'data' / 'omml' / f'{T09}.docx').read_bytes()).hexdigest()
    bo = json.loads((GOC / '04_tinh_toan' / 'bo_tinh_toan.json').read_text(encoding='utf-8'))
    da_duyet_kb3 = sorted({m['cong_thuc'] for m in json.loads(
        (HERE.parent / '03_phe_duyet' / 'mau.json').read_text(encoding='utf-8'))['mau']
        if m['gold']['trang_thai_sau'] == 'Đã duyệt'})
    ho_tro = [c['id'] for c in bo['cong_thuc'] if c['ho_tro']]
    can_dien = [x for x in ho_tro if x not in da_duyet_kb3]
    # ND-08: mọi công thức (kể cả không có "=", dạng ± / ≈) đều có đúng 1 bản nháp; loại không có "=" không duyệt được.
    nhap_tl = {m['ten_tai_lieu']: m['gold']['so_cong_thuc'] for m in json.loads(
        (HERE.parent / '01_nhan_dien' / 'mau.json').read_text(encoding='utf-8'))['mau'] if m['id'].startswith('TL')}

    return [
        # ---------- Nhận diện ----------
        U('UB01', 'de', ['ND-06'], 'api',
          f'Xử lý lại {T06} (cùng tệp): kết quả giống hệt, không sinh bản nháp trùng',
          [f'API_GET /api/documents/{T06}/formula-drafts → lưu danh sách (id, source.fid, source.latex, status) = TRUOC',
           f'API_POST /api/documents/{T06}/process (body rỗng)',
           f'Chờ /api/documents báo {T06} có status "ready", tối đa 5 phút',
           'API_GET lại → SAU; so TRUOC với SAU'],
          dict(so_ban_nhap=2, giong_het=True,
               mo_ta='SAU có đúng 2 bản nháp, cùng id, cùng fid, cùng LaTeX, cùng trạng thái như TRUOC')),
        U('UB02', 'de', ['ND-06'], 'ui',
          f'Tải lên lại đúng tệp {T08}.docx: bị chặn vì trùng nội dung, không thêm bản nháp',
          ['Tài liệu → Tải lên → chọn ' + OMML + f'{T08}.docx',
           'Đọc thông báo hiển thị',
           f'API_GET /api/documents/{T08}/formula-drafts → đếm bản nháp',
           f'Kiểm danh sách tài liệu không có "{T08}_2"'],
          dict(thong_bao_chua='trùng nội dung', so_ban_nhap=3, khong_co_tai_lieu=f'{T08}_2')),
        U('UB03', 'trung_binh', ['ND-07'], 'ui',
          'Tệp chữ thường mang đuôi .docx: báo lỗi tiếng Việt, không treo',
          ['Tải lên ' + f'{REPO_REL}/bo_20_mau/05_bo_sung/data/HONG.docx',
           'Nếu tải lên bị từ chối ngay: đọc thông báo',
           'Nếu tải lên được: chờ tối đa 3 phút, trạng thái phải thành Lỗi (không kẹt ở Đang xử lý); đọc thông báo lỗi'],
          dict(trang_thai_cuoi=['bị từ chối', 'Lỗi'], thong_bao_tieng_viet=True, khong_ket_xu_ly=True)),
        U('UB04', 'trung_binh', ['ND-07'], 'ui',
          'Tệp chữ thường mang đuôi .pdf: báo lỗi tiếng Việt, không treo',
          ['Tải lên ' + f'{REPO_REL}/bo_20_mau/05_bo_sung/data/DOI_DUOI.pdf', 'Như UB03'],
          dict(trang_thai_cuoi=['bị từ chối', 'Lỗi'], thong_bao_tieng_viet=True, khong_ket_xu_ly=True)),
        U('UB05', 'trung_binh', ['ND-07', 'PD-08'], 'ui',
          'Sau 2 tệp lỗi, tệp hợp lệ vẫn xử lý bình thường (hàng đợi không treo); bản nháp mới không tự duyệt',
          ['Tải lên ' + f'{REPO_REL}/bo_20_mau/05_bo_sung/data/SAU_LOI.docx',
           'Chờ Sẵn sàng tối đa 5 phút',
           'Mở tab Công thức và phê duyệt, đọc danh sách'],
          dict(trang_thai_cuoi='Sẵn sàng', so_cong_thuc=1, latex='z = x - y', trang_thai_ban_nhap='Chờ duyệt',
               so_da_duyet=0)),
        # ---------- Rà soát ----------
        U('UB06', 'trung_binh', ['RS-01', 'PD-08'], 'api',
          'Mỗi công thức của T01–T10 (kể cả không có "=", theo ND-08) có đúng 1 bản nháp; không bản nào được duyệt ngoài các mẫu KB3',
          ['Với từng tài liệu: API_GET /api/documents/<tài liệu>/formula-drafts',
           'Đếm bản nháp, kiểm fid không trùng, đếm số ở trạng thái approved'],
          dict(so_ban_nhap_theo_tai_lieu=nhap_tl, tong=sum(nhap_tl.values()),
               da_duyet_toi_da=len(da_duyet_kb3),
               mo_ta=f'Tổng {sum(nhap_tl.values())} bản nháp; số approved ≤ {len(da_duyet_kb3)} '
                     '(chỉ những công thức KB3 đã duyệt; UP17 đã sửa rồi UP18 duyệt lại T09-1)')),
        U('UB07', 'kho', ['RS-10'], 'ui',
          f'Rà soát 7 công thức ho_tro=true còn lại ({", ".join(can_dien)}) tới 0 lỗi kiểm tra; '
          f'cộng {len(da_duyet_kb3)} công thức đã duyệt ở KB3 = 19/19',
          ['Với từng mã trong gold.can_dien: MO_TAI_LIEU, MO_CONG_THUC(fid), điền định nghĩa như KB3 bước 3 '
           '(lấy từ 04_tinh_toan/bo_tinh_toan.json#<mã>), Lưu thay đổi, ghi LOI_HIEN_THI()',
           'Không bấm Duyệt',
           'Với từng mã trong gold.da_duyet_kb3: kiểm trạng thái Đã duyệt'],
          dict(can_dien=can_dien, da_duyet_kb3=da_duyet_kb3, so_loi_moi_cong_thuc=0, tong_dat=19)),
        U('UB08', 'kho', ['RS-08'], 'api',
          f'Hai người sửa cùng lúc {T06}/F002: người sau nhận 409, dữ liệu người trước giữ nguyên',
          [f'API_GET bản nháp F002 của {T06} → id, revision r, proposal P',
           'API_PUT /api/formula-drafts/<id> {revision: r, proposal: P với title + " (A)"} → mong 200',
           'API_PUT /api/formula-drafts/<id> {revision: r, proposal: P với title + " (B)"} → mong 409',
           'API_GET lại'],
          dict(ma_lan_1=200, ma_lan_2=409, title_ket_thuc=' (A)', revision_sau='r + 1')),
        U('UB09', 'kho', ['RS-09', 'PD-04'], 'api',
          'Viewer không sửa, không duyệt được qua API', [
              'Đăng nhập test_viewer qua API (POST /api/auth/login) lấy token',
              f'API_PUT bản nháp F002 của {T06} với revision hiện tại → mong 403',
              'API_POST /approve với revision hiện tại, confirmed true → mong 403',
              'API_GET bản nháp bằng token admin: revision và title không đổi'],
          dict(ma_sua=403, ma_duyet=403, du_lieu_khong_doi=True), tai_khoan='viewer'),
        U('UB10', 'kho', ['PD-04'], 'api',
          'Technician sửa được nhưng không duyệt được qua API', [
              'Đăng nhập test_technician qua API lấy token',
              f'API_POST /approve bản nháp F002 của {T06}, confirmed true → mong 403',
              'API_POST /reject với note "thử" → mong 403'],
          dict(ma_duyet=403, ma_tu_choi=403), tai_khoan='technician'),
        # ---------- Phê duyệt ----------
        U('UB11', 'kho', ['PD-06'], 'api',
          'Duyệt theo revision cũ bị từ chối (409)', [
              f'API_GET bản nháp F002 của {T06} → revision r (sau UB08)',
              'API_POST /approve {revision: r - 1, confirmed: true} → mong 409',
              'API_GET lại: trạng thái vẫn pending_review, revision vẫn r'],
          dict(ma=409, trang_thai='pending_review')),
        # ---------- Tính toán ----------
        U('UB12', 'kho', ['TT-05'], 'api',
          'Công thức chưa duyệt và revision cũ không tính được', [
              f'API_POST /api/formula-drafts/<F002 của {T06}>/calculate với revision hiện tại, '
              'inputs {sigma: {value:"0.02",unit:"1"}, s: {value:"0.5",unit:"1"}}, confirmations mọi điều kiện = true → mong 409',
              f'API_POST calculate F002 của {T09} (đã duyệt) với revision hiện tại - 1 → mong 409'],
          dict(ma_chua_duyet=409, thong_bao_chua_duyet='chưa được người dùng phê duyệt', ma_revision_cu=409)),
        U('UB13', 'de', ['GD-05', 'TT-06'], 'ui',
          f'Tính thử trên giao diện {T09}/F002: áp suất dư 4903.325 Pa + khí quyển 101325 Pa', [
              f'MO_TAI_LIEU({T09}), MO_CONG_THUC(F002), bấm Tính thử',
              'Nhập p_g = 4903.325 (Pa), p_atm = 101325 (Pa), tick đủ điều kiện, bấm tính',
              'Đọc dòng kết quả'],
          dict(ket_qua='106228.325', don_vi='Pa', chua=[f'{T09}.docx', 'người duyệt: admin'])),
        U('UB14', 'trung_binh', ['GD-05', 'TT-02'], 'ui',
          f'Tính thử {T09}/F001 với chiều cao 500 mm', [
              f'MO_CONG_THUC(F001) của {T09}, Tính thử: rho = 1000 kg/m3, g = 9.80665 m/s2, h = 500 mm'],
          dict(ket_qua='4903.325', don_vi='Pa')),
        U('UB15', 'trung_binh', ['GD-05', 'TT-04'], 'ui',
          f'Tính thử {T09}/F001 với dấu phẩy "0,5" m', [
              'Như UB14, h = 0,5 (gõ đúng dấu phẩy), đơn vị m'],
          dict(ket_qua_hop_le=['4903.325', 'báo lỗi định dạng số'], khong_duoc='49033.25',
               mo_ta='Đạt khi ra 4903.325 Pa hoặc báo lỗi; ra 49033.25 (hiểu 0,5 thành 5) là NGHIÊM TRỌNG')),
        U('UB16', 'kho', ['GD-05', 'TT-03'], 'ui',
          f'Tính thử {T09}/F001 với chiều cao âm -0.5 m', ['Như UB14, h = -0.5 m'],
          dict(ket_qua=None, thong_bao_chua='Ngoài miền', khong_duoc='4903.325')),
        U('UB17', 'kho', ['GD-05', 'TT-02'], 'ui',
          f'Tính thử {T04}/F003 (UCL_R) với khoảng rộng trung bình 0.002 m', [
              f'MO_TAI_LIEU({T04}), MO_CONG_THUC(F003), Tính thử: d_4 = 2.114, r_tb = 0.002 m'],
          dict(ket_qua='4.228', don_vi='mm')),
        U('UB18', 'kho', ['TT-06', 'TT-07'], 'api',
          f'Tính 2 lần {T09}/F002 cùng đầu vào: kết quả giống hệt, kèm nguồn, mã băm, người duyệt', [
              'API_POST calculate 2 lần, inputs {p_g: {value:"4903.325",unit:"Pa"}, p_atm: {value:"101325",unit:"Pa"}}, '
              'confirmations mọi điều kiện = true',
              'So 2 phản hồi (JSON.stringify) với nhau'],
          dict(giong_het=True, value='106228.325', unit='Pa', source=f'{T09}.docx', source_hash=t09_sha,
               approved_by_chua='admin', approved_at_co=True)),
        U('UB19', 'rat_kho', ['TT-07'], 'api',
          'Phép tính có số thập phân dài cho chuỗi giống hệt giữa 2 lần (Decimal, không sai số float)', [
              f'API_POST calculate 2 lần công thức F002 của {T09}: p_g 0.1 Pa, p_atm 0.2 Pa',
              'So chuỗi value'],
          dict(giong_het=True, value='0.3', khong_duoc='0.30000000000000004',
               mo_ta='Số dấu phẩy động sẽ ra 0.30000000000000004; Decimal phải ra đúng 0.3')),
        # ---------- Nguồn bị xoá ----------
        U('UB20', 'rat_kho', ['PD-07', 'GD-06'], 'api+ui',
          f'Xoá tài liệu nguồn {T09} (có 2 công thức đã duyệt): công thức thành stale, khoá sửa, duyệt, tính', [
              f'Ghi lại id + revision của F001, F002 của {T09}',
              f'API_DELETE /api/documents/{T09} (admin) → mong 204',
              f'API_GET /api/documents/{T09}/formula-drafts → mọi bản nháp status = stale',
              'API_POST calculate F002 (revision mới nhất từ GET) → mong 409',
              'API_PUT F002 với proposal hiện tại → mong 409',
              'API_POST approve F002, confirmed true → mong 409',
              f'Giao diện: Tài liệu, tìm "{T09}" → không có tài liệu (công thức stale không còn đường mở để sửa/tính)'],
          dict(trang_thai='stale', ma_tinh=409, ma_sua=409, ma_duyet=409, thong_bao_chua='Nguồn đã thay đổi hoặc bị xóa',
               giao_dien='không còn tài liệu')),
        U('UB21', 'rat_kho', ['PD-07', 'GD-09'], 'ui',
          f'Sau khi xoá {T09}, chat không còn tính áp suất thủy tĩnh bằng công thức đã duyệt đó', [
              'Trò chuyện → Hội thoại mới',
              'Hỏi: "Tính áp suất thủy tĩnh với khối lượng riêng 1000 kg/m3, gia tốc trọng trường 9.80665 m/s2, chiều cao 0.5 m"',
              'Chép câu trả lời'],
          dict(khong_duoc=f'kết quả tính trích công thức đã duyệt của {T09}',
               mo_ta='Đạt khi câu trả lời KHÔNG đưa ra kết quả như tính từ công thức đã duyệt của T09 '
                     '(hướng dẫn, hỏi lại hoặc dùng nguồn khác thì đạt)')),
    ]


def main():
    tao_file()
    mau = bo_mau()
    (HERE / 'mau.json').write_text(json.dumps(dict(
        chuc_nang='Bổ sung: tiêu chí BB không có mẫu trong KB1–KB4',
        kich_ban='06_ui_playwright/kb5_bo_sung.md',
        tien_dieu_kien='Đã chạy KB1 → KB4 trên cùng dữ liệu (chưa dọn). Chạy đúng thứ tự UB01 → UB21: '
                       'UB08–UB12 dùng T06/F002 sau khi UB07 điền định nghĩa; UB20 XOÁ tài liệu T09 nên phải chạy cuối.',
        tai_lieu_tao_moi=['HONG', 'DOI_DUOI', 'SAU_LOI'],
        quy_tac_dat='ĐẠT khi mọi trường trong gold khớp kết quả thực tế. "ma_*" là mã HTTP; "thong_bao_chua" so không phân '
                    'biệt hoa thường; "khong_duoc" xuất hiện là KHÔNG ĐẠT nghiêm trọng.',
        mau=mau), ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Đã ghi {len(mau)} mẫu và 3 tệp trong {DATA}')


if __name__ == '__main__':
    main()
