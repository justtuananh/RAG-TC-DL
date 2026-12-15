"""Danh mục phép tính đưa cho model. Bản này chỉ có phép cơ bản."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Var:
    key: str
    label: str
    unit: str | None = None  # "%": phải ghi %; None: đại lượng bất kỳ
    series: bool = False
    tolerance: bool = False  # được viết "±1,6 %"


@dataclass(frozen=True)
class Op:
    id: str
    title: str
    variables: tuple[Var, ...]
    kind: str  # basic | verdict | formula
    ignore: tuple[str, ...] = ()  # cụm số phép này đã cố định ("5 phút")


BASIC: tuple[Op, ...] = (
    Op(
        "sai_so",
        "sai số tuyệt đối và tương đối giữa số chỉ và giá trị chuẩn",
        (Var("so_chi", "số chỉ"), Var("chuan", "giá trị chuẩn")),
        "basic",
    ),
    Op(
        "chenh_lech",
        "chênh lệch giữa hai giá trị",
        (Var("a", "giá trị thứ nhất"), Var("b", "giá trị thứ hai")),
        "basic",
    ),
    Op(
        "trung_binh",
        "trung bình cộng của một dãy giá trị",
        (Var("x", "giá trị trong dãy", series=True),),
        "basic",
    ),
    Op(
        "phan_tram",
        "x % của một giá trị (kể cả sai số cho phép theo % thang đo)",
        (
            Var("ti_le", "tỉ lệ phần trăm", unit="%", tolerance=True),
            Var("gia_tri", "giá trị hoặc độ rộng thang đo"),
        ),
        "basic",
    ),
    Op(
        "ti_so",
        "tỉ số giữa hai giá trị cùng loại",
        (Var("tu", "tử số"), Var("mau", "mẫu số")),
        "basic",
    ),
    Op(
        "doi_don_vi",
        "đổi một đại lượng sang đơn vị khác",
        (Var("x", "đại lượng cần đổi"),),
        "basic",
    ),
)
