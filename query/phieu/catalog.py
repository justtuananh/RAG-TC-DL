"""Danh mục phép tính đưa cho model. Bản này chỉ có phép cơ bản."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Var:
    key: str
    label: str
    unit: str | None = None  # "%": phải ghi %; None: đại lượng bất kỳ
    series: bool = False
    tolerance: bool = False  # được viết "±1,6 %"
    declared: str = (
        ""  # công thức tài liệu: đơn vị khai của biến (số người hỏi được quy đổi về đơn vị này)
    )


@dataclass(frozen=True)
class Op:
    id: str
    title: str
    variables: tuple[Var, ...]
    kind: str  # basic | verdict | formula
    ignore: tuple[str, ...] = ()  # cụm số phép này đã cố định ("5 phút")
    answers: tuple[
        str, ...
    ] = ()  # tên "độ ..." phép này tính ra (regex, chữ thường); "sai số", "trung bình" không cần khai
    # Công thức của tài liệu (kind == "formula"): bản ghi công thức dạng public, và có phải bản chưa duyệt không.
    formula: dict | None = field(default=None, compare=False, hash=False, repr=False)
    unreviewed: bool = False


BASIC: tuple[Op, ...] = (
    Op(
        "sai_so",
        "sai số tuyệt đối và tương đối giữa số chỉ và giá trị chuẩn",
        (Var("so_chi", "số chỉ"), Var("chuan", "giá trị chuẩn")),
        "basic",
        answers=(r"độ (?:sai )?lệch(?! chuẩn)",),
    ),
    Op(
        "chenh_lech",
        "chênh lệch giữa hai giá trị",
        (Var("a", "giá trị thứ nhất"), Var("b", "giá trị thứ hai")),
        "basic",
        answers=(r"độ chênh(?: lệch)?(?! áp)",),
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

# Phép có kết luận đạt/không đạt: giới hạn lấy từ nguồn truy hồi, không có nguồn thì không kết luận.
VERDICT: tuple[Op, ...] = (
    Op(
        "van_an_toan",
        "sai số áp suất chỉnh đặt của van an toàn và kết luận đạt/không đạt (QTKĐ 1.061)",
        (Var("pcd", "áp suất chỉnh đặt"), Var("pm", "áp suất mở van")),
        "verdict",
        answers=(r"độ chênh áp", r"độ lệch"),
    ),
    Op(
        "tut_ap_ban_tao_ap",
        "độ tụt áp sau 5 phút của bàn tạo áp so với giới hạn cho phép (QTKĐ 1.062)",
        (Var("pmax", "giới hạn áp suất làm việc tối đa"), Var("tut", "độ tụt áp đo được")),
        "verdict",
        ignore=("5 phút", "5 min"),
        answers=(r"độ (?:tụt|giảm|sụt) áp",),
    ),
)

OPS: tuple[Op, ...] = BASIC + VERDICT
