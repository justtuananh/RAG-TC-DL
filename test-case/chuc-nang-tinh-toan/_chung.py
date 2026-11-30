"""Tiện ích dùng chung cho bộ kiểm thử nghiệm thu chức năng công thức.

Mỗi script chạy trên một kho công thức SQLite TẠM và bản sao tạm của tài liệu, không đụng
dữ liệu thật. Kết quả: in bảng PASS/FAIL theo mã tiêu chí, ghi JSON nếu có --out,
mã thoát 0 khi mọi tiêu chí "bat_buoc" đạt.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'


@dataclass
class KetQua:
    ma: str
    mo_ta: str
    muc: str  # "bat_buoc" | "mong_muon"
    dat: bool
    chi_tiet: str = ''
    so_lieu: dict = field(default_factory=dict)


class BaoCao:
    def __init__(self, chuc_nang: str):
        self.chuc_nang = chuc_nang
        self.ket_qua: list[KetQua] = []

    def ghi(self, ma, mo_ta, dat, chi_tiet='', muc='bat_buoc', **so_lieu):
        self.ket_qua.append(KetQua(ma, mo_ta, muc, bool(dat), chi_tiet, so_lieu))

    def ket_thuc(self, out: str | None) -> int:
        print(f'\n=== {self.chuc_nang} ===')
        for k in self.ket_qua:
            nhan = 'ĐẠT ' if k.dat else 'KHÔNG ĐẠT'
            print(f'[{nhan:9}] {k.ma:5} ({k.muc}) {k.mo_ta}' + (f' — {k.chi_tiet}' if k.chi_tiet else ''))
        bb = [k for k in self.ket_qua if k.muc == 'bat_buoc']
        mm = [k for k in self.ket_qua if k.muc == 'mong_muon']
        dat_bb = all(k.dat for k in bb)
        ty_le_mm = (sum(k.dat for k in mm) / len(mm)) if mm else 1.0
        tong = dat_bb and ty_le_mm >= 0.8
        print(
            f'\nBắt buộc: {sum(k.dat for k in bb)}/{len(bb)} · Mong muốn: {sum(k.dat for k in mm)}/{len(mm)}'
            f' → {"ĐẠT" if tong else "CHƯA ĐẠT"}'
        )
        if out:
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            Path(out).write_text(
                json.dumps(
                    dict(chuc_nang=self.chuc_nang, dat=tong, ket_qua=[asdict(k) for k in self.ket_qua]),
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding='utf-8',
            )
        return 0 if tong else 1


def doi_so() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--out', help='Ghi kết quả JSON vào đường dẫn này')
    return p.parse_args()


def doc_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


class MoiTruong:
    """Kho công thức tạm + bản sao tài liệu tạm để có thể sửa/xoá nguồn khi kiểm thử."""

    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='nghiem-thu-cong-thuc-'))
        from formula_registry.store import Registry

        self.registry = Registry(self.tmp / 'registry.sqlite3')

    def sao_chep(self, nguon: Path) -> Path:
        dich = self.tmp / 'nguon' / nguon.name
        dich.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(nguon, dich)
        return dich

    def tao_nhap(self, docx: Path):
        """Chạy đúng luồng trích xuất + tạo bản nháp của hệ thống. Trả (entry, danh sách nháp)."""
        from formula_registry.drafts import register_extraction
        from ingestion.spike_a import _safe, process_one

        nguon = self.sao_chep(docx)
        sha = hashlib.sha256(nguon.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as t:
            entry = process_one(nguon, Path(t))
            md = (Path(t) / (_safe(nguon.stem) + '.md')).read_text(encoding='utf-8')
            register_extraction(nguon, nguon.stem, sha, entry, md, self.registry)
        return entry, nguon, self.registry.list(nguon.stem)

    def don_dep(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def bat_loi(fn, *args):
    """Gọi fn; trả (kết quả, None) hoặc (None, 'TênLỗi: thông điệp')."""
    try:
        return fn(*args), None
    except Exception as exc:  # noqa: BLE001 - kiểm thử muốn thấy mọi loại lỗi
        return None, f'{type(exc).__name__}: {exc}'


def thoat(code: int):
    sys.exit(code)
