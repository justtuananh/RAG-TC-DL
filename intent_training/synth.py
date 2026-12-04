"""Sinh câu hỏi huấn luyện theo mẫu cho từng nhãn, từ thực thể thật (``entities.json``).

Câu hỏi thật trong repo gần như toàn là "nội dung văn bản"; các nhãn danh mục, tài liệu thiết bị, tính toán cần câu
sinh để mô hình thấy đủ cách hỏi. Mẫu câu viết riêng, KHÔNG chép từ ``data/test.jsonl`` (tập chấm giữ riêng).
Cùng ``seed`` thì cùng kết quả.
"""

from __future__ import annotations

import random
import unicodedata

from intent_training.data import Example

ASPECTS = (
    "điều kiện môi trường",
    "điều kiện kiểm định",
    "chu kỳ kiểm định",
    "các phép kiểm định",
    "phương tiện kiểm định",
    "các bước kiểm tra bên ngoài",
    "nội dung kiểm tra kỹ thuật",
    "cách kiểm tra đo lường",
    "cách xử lý kết quả",
    "cách dán tem",
    "nội dung giấy chứng nhận",
    "phạm vi áp dụng",
    "các thuật ngữ",
    "số điểm kiểm",
    "số lần đo",
    "yêu cầu chuẩn bị",
    "thời gian ổn định nhiệt",
    "cách đánh giá sai số",
    "yêu cầu về an toàn",
    "chế độ kiểm định sau sửa chữa",
    "bảng sai số cho phép",
    "trình tự tiến hành",
    "cách ghi biên bản",
)
TERMS = (
    "độ chênh áp",
    "áp suất chỉnh đặt",
    "độ không đảm bảo đo",
    "tính liên kết chuẩn",
    "hiệu chuẩn",
    "kiểm định ban đầu",
    "sai số cho phép",
    "cấp chính xác",
    "độ phân giải",
    "độ trễ",
    "độ lặp lại",
    "chuẩn chính",
    "chuẩn công tác",
    "độ tụt áp",
    "phạm vi đo",
    "giới hạn đo trên",
    "thời gian quay tự do",
    "điểm kiểm",
    "độ ổn định nhiệt độ",
    "độ đồng đều nhiệt độ",
    "sai số hệ thống",
    "chuẩn đo lường",
    "phương tiện đo nhóm 2",
)
DOC_KINDS = ("TCVN 6165", "ISO/IEC 17025", "TCVN ISO/IEC 17025:2017")
MANUAL_TOPICS_SPEC = (
    "phạm vi đo",
    "cấp chính xác",
    "độ không đảm bảo đo",
    "dải áp suất",
    "khối lượng quả cân",
    "diện tích hiệu dụng",
    "môi chất làm việc",
    "kích thước và khối lượng",
    "nguồn điện",
    "độ phân giải",
    "xuất xứ",
    "số hiệu",
    "chu kỳ hiệu chuẩn",
    "loại dầu dùng",
    "nhiệt độ làm việc",
)
MANUAL_TOPICS_USE = (
    "lắp đặt",
    "vận hành",
    "sử dụng",
    "cân bằng máy",
    "xả khí",
    "đặt quả cân",
    "quay pít tông",
    "bảo quản",
    "khởi động",
    "nối ống dẫn",
    "chọn cụm pít tông",
    "hút chân không",
    "đổi đơn vị hiển thị",
    "vệ sinh",
)
FAULTS = (
    "bị tụt áp",
    "rò dầu",
    "pít tông bị kẹt",
    "không lên nguồn",
    "báo lỗi",
    "hiển thị sai",
    "không giữ được áp",
    "quả cân không quay",
    "kim bị rung",
    "màn hình bị mờ",
    "bơm không tạo áp",
    "van bị rò",
    "số đọc không ổn định",
)
UNIT_PAIRS = (
    ("bar", "MPa"),
    ("MPa", "kPa"),
    ("kgf/cm²", "bar"),
    ("psi", "bar"),
    ("mmHg", "kPa"),
    ("°C", "K"),
    ("L", "mL"),
    ("vòng/phút", "vòng/giây"),
    ("atm", "kPa"),
    ("bar", "psi"),
)

TEMPLATES: dict[str, tuple[str, ...]] = {
    "van_ban/noi_dung": (
        "{aspect} của {device} theo {code} là gì?",
        "{code} quy định {aspect} như thế nào?",
        "Khi kiểm định {device} thì {aspect} ra sao?",
        "Cho tôi biết {aspect} khi kiểm định {device}.",
        "{device} kiểm định cần {aspect} thế nào",
        "Trong {code}, {aspect} được nêu ở mục nào?",
        "{term} là gì?",
        "Định nghĩa {term} theo {doc}?",
        "Theo {doc}, {term} được hiểu thế nào?",
        "Giải thích giúp khái niệm {term}.",
        "{code} áp dụng cho thiết bị gì?",
        "Quy trình {code} có những mục nào?",
        "Kiểm định {device} sau sửa chữa có phải làm {aspect} không?",
        "hiệu chuẩn {device} thì {aspect} quy định sao",
        "Nếu {device} không đạt thì xử lý thế nào theo quy trình?",
        "{doc} yêu cầu gì về {aspect}?",
        "Công thức tính {term} trong {code} là gì?",
        "Theo quy trình thì {device} phải kiểm ở bao nhiêu điểm?",
        "{device} có những chế độ kiểm định nào?",
        "Nội dung chính của {code} là gì?",
    ),
    "van_ban/yeu_cau_chuan": (
        "Kiểm định {device} {spec} thì chuẩn mẫu phải có thông số thế nào?",
        "{device} {spec} cần chuẩn có độ không đảm bảo đo bao nhiêu?",
        "Để hiệu chuẩn {device} {spec}, chuẩn phải có phạm vi đo và cấp chính xác ra sao?",
        "Muốn kiểm {device} {spec} thì chọn chuẩn nào trong kho cho đạt yêu cầu?",
        "Trong danh mục chuẩn mẫu có thiết bị nào đủ để kiểm định {device} {spec}?",
        "{device} {spec} thì dùng chuẩn gì của đơn vị cho thỏa mãn tỷ số 1/3?",
        "Yêu cầu đối với chuẩn khi kiểm định {device} theo {code}?",
        "Kiểm định {device} cần chuẩn loại nào, sai số bao nhiêu?",
        "Chuẩn dùng để kiểm định {device} {spec} phải có giới hạn đo trong khoảng nào?",
        "Thiết bị cần kiểm {spec}, chuẩn mẫu phải nhỏ hơn bao nhiêu lần sai số?",
        "Chọn giúp chuẩn mẫu phù hợp để kiểm định {device} {spec}",
        "{code} yêu cầu phương tiện chuẩn có độ chính xác thế nào?",
    ),
    "danh_muc/quy_trinh": (
        "{device} kiểm định theo quy trình nào?",
        "Hiệu chuẩn {device} dùng quy trình gì?",
        "Quy trình áp dụng cho {device} là quy trình nào?",
        "{device} thì theo QTKĐ hay ĐLVN nào?",
        "Mã quy trình kiểm định {device}?",
        "Kiểm định {device} căn cứ văn bản nào",
        "{device} có quy trình kiểm định chưa, kho đã có văn bản chưa?",
        "Muốn hiệu chuẩn {device} thì làm theo quy trình nào?",
        "Cho mình hỏi {device} áp dụng quy trình số mấy?",
        "{code} và {code2} khác nhau thế nào?",
        "{code} là quy trình của thiết bị nào?",
    ),
    "danh_muc/chuan_cho_thiet_bi": (
        "Kiểm định {device} thì dùng được chuẩn mẫu nào của đơn vị?",
        "Đơn vị có chuẩn nào để hiệu chuẩn {device}?",
        "{device} kiểm bằng thiết bị chuẩn nào?",
        "Chuẩn mẫu nào trong danh mục dùng cho {device}?",
        "Để kiểm định {device} có thể dùng những chuẩn nào?",
        "Có chuẩn gì kiểm được {device} không?",
        "Thiết bị chuẩn để kiểm {device} là gì?",
        "Liệt kê chuẩn mẫu có thể dùng kiểm định {device}.",
    ),
    "danh_muc/liet_ke_quy_trinh": (
        "Liệt kê các quy trình kiểm định lĩnh vực {field}.",
        "Các quy trình hiệu chuẩn {field} gồm những gì?",
        "Lĩnh vực {field} có bao nhiêu quy trình?",
        "Danh sách QTKĐ về {field}",
        "Đơn vị đang có những quy trình nào về {field}?",
        "Kể tên các ĐLVN lĩnh vực {field}.",
        "Có những quy trình hiệu chuẩn nào?",
        "Tất cả quy trình kiểm định của đơn vị là gì?",
        "Những quy trình nào ban hành năm {year}?",
    ),
    "danh_muc/liet_ke_chuan": (
        "Liệt kê các chuẩn mẫu lĩnh vực {field}.",
        "Đơn vị có những chuẩn mẫu {field} nào?",
        "Danh sách thiết bị chuẩn {field}",
        "Có bao nhiêu chuẩn mẫu {field}?",
        "Chuẩn mẫu nào đo được tới {value}?",
        "Kể các {standard_name} đang có.",
        "Chuẩn mẫu nào có chu kỳ hiệu chuẩn 12 tháng?",
        "Thiết bị chuẩn nào của đơn vị dùng môi chất khí?",
        "Danh mục chuẩn mẫu theo 877 gồm những gì?",
        "Những chuẩn {field} được công nhận có gì?",
    ),
    "danh_muc/nang_luc": (
        "Đơn vị có kiểm định được {device} không?",
        "Có hiệu chuẩn được {device} không?",
        "Năng lực kiểm định lĩnh vực {field} gồm những phương tiện nào?",
        "Năng lực hiệu chuẩn của đơn vị có những lĩnh vực nào?",
        "Bên mình kiểm định {device} được tới phạm vi nào?",
        "Đơn vị được công nhận kiểm định những gì về {field}?",
        "Liệt kê năng lực hiệu chuẩn {field}.",
        "Đơn vị có đủ năng lực kiểm định {device} cấp chính xác cao không?",
        "Phạm vi năng lực kiểm định {device} của đơn vị?",
    ),
    "thiet_bi/thong_so": (
        "{standard} có {topic} bao nhiêu?",
        "Thông số kỹ thuật của {standard}?",
        "{topic} của {standard} là gì?",
        "Cho biết đặc tính đo lường của {standard}.",
        "{standard} đo được trong dải nào, độ chính xác bao nhiêu?",
        "Theo tài liệu hướng dẫn, {standard} có {topic} thế nào?",
        "{standard} số hiệu bao nhiêu, xuất xứ ở đâu?",
    ),
    "thiet_bi/van_hanh": (
        "Cách {use} {standard}?",
        "Hướng dẫn {use} {standard} như thế nào?",
        "{use} {standard} theo trình tự nào?",
        "Trước khi đo trên {standard} phải {use} ra sao?",
        "Làm sao để {use} {standard} đúng cách?",
        "Hướng dẫn sử dụng nhanh {standard}",
        "Dùng {standard} đo áp suất tuyệt đối thì thao tác thế nào?",
    ),
    "thiet_bi/sua_chua": (
        "{standard} {fault} thì xử lý thế nào?",
        "{standard} {fault}, nguyên nhân do đâu?",
        "Khắc phục lỗi {standard} {fault}?",
        "Sửa {standard} khi {fault} ra sao?",
        "{standard} hay {fault} thì kiểm tra bộ phận nào?",
        "Các lỗi thường gặp của {standard} và cách khắc phục?",
        "Thay dầu cho {standard} khi dầu bẩn làm thế nào?",
    ),
    "tinh_toan": (
        "Đổi {value} sang {unit2}.",
        "{value} bằng bao nhiêu {unit2}?",
        "{device} chỉnh đặt {n1} {unit}, đo được {n2} {unit} có đạt không?",
        "{device} tại điểm {n1} {unit} chỉ {n2} {unit}, sai số cho phép ±{p} {unit}, kết luận?",
        "Tính sai số tương đối khi chuẩn {n1} {unit}, đọc {n2} {unit}.",
        "Tính trung bình các lần đo {n1}; {n2}; {n3} {unit}.",
        "Sau 5 phút {device} tụt {n3} {unit} thì đạt không?",
        "Đo {n2} {unit} so với chuẩn {n1} {unit}, độ lệch là bao nhiêu phần trăm?",
        "Sai số cho phép của {device} cấp {cls} thang {n1} {unit} là bao nhiêu {unit}?",
        "{device} đo ba lần {n1}, {n2}, {n3} {unit} có đạt yêu cầu không",
    ),
    "khac": (
        "Xin chào bạn",
        "Chào buổi sáng",
        "Bạn tên là gì?",
        "Bạn có thể làm gì?",
        "Cảm ơn bạn nhiều",
        "Tạm biệt",
        "Hôm nay là thứ mấy?",
        "Kể chuyện cười đi",
        "Thời tiết mai thế nào?",
        "Ai tạo ra bạn?",
        "Dịch câu này sang tiếng Anh giúp tôi",
        "Viết email xin nghỉ phép",
        "Tỷ giá đô la hôm nay?",
        "Bạn có biết nấu phở không?",
        "ok",
        "Tôi cần hỗ trợ",
        "Giải bài toán x + 2 = 5",
        "Kết quả bóng đá tối qua?",
        "Chatbot này dùng mô hình gì?",
        "Làm sao để đổi mật khẩu đăng nhập?",
    ),
}
FOLLOWUPS: dict[str, tuple[str, ...]] = {
    "van_ban/noi_dung": (
        "Còn chu kỳ thì sao?",
        "Thế điều kiện môi trường?",
        "Vậy cần kiểm những phép gì?",
        "Còn xử lý kết quả thế nào?",
    ),
    "danh_muc/quy_trinh": ("Còn hiệu chuẩn theo quy trình nào?", "Thế quy trình của nó là gì?"),
    "danh_muc/chuan_cho_thiet_bi": ("Dùng chuẩn nào để kiểm nó?", "Còn chuẩn mẫu thì sao?"),
    "danh_muc/liet_ke_chuan": ("Còn lĩnh vực {field}?", "Thế chuẩn {field} thì sao?"),
    "danh_muc/liet_ke_quy_trinh": ("Còn quy trình {field}?",),
    "danh_muc/nang_luc": ("Hiệu chuẩn được không?", "Còn kiểm định thì sao?"),
    "thiet_bi/van_hanh": ("Cách vận hành nó?", "Còn cách sử dụng?"),
    "thiet_bi/sua_chua": ("Nếu nó {fault} thì sao?",),
    "tinh_toan": ("Nếu đọc {n2} {unit} thì sao?", "Thế còn {n3} {unit}?"),
}
# Câu hỏi trước hợp ngữ cảnh cho câu hỏi tiếp của từng nhãn (mặc định: cùng nhãn).
FOLLOWUP_PREVIOUS: dict[str, tuple[str, ...]] = {
    "van_ban/noi_dung": ("danh_muc/quy_trinh", "van_ban/noi_dung"),
    "danh_muc/quy_trinh": ("danh_muc/quy_trinh", "van_ban/noi_dung"),
    "danh_muc/chuan_cho_thiet_bi": ("danh_muc/quy_trinh", "van_ban/noi_dung"),
    "danh_muc/nang_luc": ("danh_muc/nang_luc",),
    "thiet_bi/van_hanh": ("thiet_bi/thong_so",),
    "thiet_bi/sua_chua": ("thiet_bi/van_hanh", "thiet_bi/thong_so"),
}
_UNITS = {
    "áp": ("bar", "MPa", "kPa"),
    "nhiệt": ("°C",),
    "tốc độ": ("vòng/phút",),
    "takhô": ("vòng/phút",),
    "dung tích": ("L",),
    "đong": ("L",),
    "pH": ("pH",),
}


def _mid(name: str) -> str:
    """Tên đặt giữa câu: hạ chữ cái đầu trừ khi là mã (H3000, DPI 610)."""
    return name[0].lower() + name[1:] if len(name) > 1 and name[1].islower() else name


def _unit(device: str, rng: random.Random) -> str:
    low = device.lower()
    for key, units in _UNITS.items():
        if key.lower() in low:
            return rng.choice(units)
    return rng.choice(("bar", "MPa", "°C"))


def _num(rng: random.Random) -> str:
    return (
        rng.choice(("{:.1f}", "{:.2f}", "{:.0f}")).format(rng.uniform(0.5, 1400)).replace(".", ",")
    )


def _spec(device: str, rng: random.Random) -> str:
    unit = _unit(device, rng)
    top = rng.choice(("10", "60", "100", "250", "600", "700", "1000", "1400", "3000", "200"))
    parts = [
        rng.choice((f"phạm vi 0 đến {top} {unit}", f"dải đo đến {top} {unit}", f"{top} {unit}"))
    ]
    parts.append(
        rng.choice(
            (
                "cấp 0,05",
                "cấp chính xác 0,1",
                "cấp 1,6",
                "sai số ±0,1 %",
                "sai số ±0,5 %",
                "độ không đảm bảo đo 0,02 %",
                "cấp 0,01",
                "độ phân giải 0,1",
            )
        )
    )
    return ", ".join(parts) if rng.random() < 0.5 else " ".join(parts)


def _slots(ent: dict, rng: random.Random) -> dict[str, str]:
    device = rng.choice(ent["devices"])
    unit = _unit(device, rng)
    unit_from, unit_to = rng.choice(UNIT_PAIRS)
    return {
        "device": _mid(device),
        "spec": _spec(device, rng),
        "code": rng.choice(ent["procedures"]),
        "code2": rng.choice(ent["procedures"]),
        "field": rng.choice(ent["fields"]),
        "standard": rng.choice(ent["standards"]),
        "standard_name": _mid(rng.choice(ent["standard_names"])),
        "aspect": rng.choice(ASPECTS),
        "term": rng.choice(TERMS),
        "doc": rng.choice(DOC_KINDS),
        "topic": rng.choice(MANUAL_TOPICS_SPEC),
        "use": rng.choice(MANUAL_TOPICS_USE),
        "fault": rng.choice(FAULTS),
        "value": f"{_num(rng)} {unit_from}",
        "unit2": unit_to,
        "unit": unit,
        "n1": _num(rng),
        "n2": _num(rng),
        "n3": _num(rng),
        "p": rng.choice(("0,1", "0,5", "1", "2,5", "7,5")),
        "cls": rng.choice(("0,05", "0,1", "0,6", "1", "1,6", "2,5")),
        "year": str(rng.randint(2001, 2025)),
    }


def fold(text: str) -> str:
    """Bỏ dấu tiếng Việt (người dùng gõ không dấu)."""
    text = text.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def _noise(text: str, rng: random.Random) -> str:
    """Biến thể cách gõ: chữ đầu thường, bỏ dấu hỏi, đôi khi bỏ dấu tiếng Việt."""
    if rng.random() < 0.3:
        text = _mid(text)
    if rng.random() < 0.3:
        text = text.rstrip("?.")
    if rng.random() < 0.08:
        text = fold(text)
    return text


def _cap(text: str) -> str:
    return text[0].upper() + text[1:]


def generate(
    ent: dict, per_label: int, seed: int = 0, followup_share: float = 0.12
) -> list[Example]:
    """Tối đa ``per_label`` câu khác nhau cho mỗi nhãn, một phần là câu hỏi tiếp có câu hỏi trước."""
    rng = random.Random(seed)
    out: list[Example] = []
    for label, templates in TEMPLATES.items():
        seen: set[tuple[str, str]] = set()
        follow = FOLLOWUPS.get(label)
        for _ in range(per_label * 20):
            if len(seen) >= per_label:
                break
            slots = _slots(ent, rng)
            previous = ""
            if follow and rng.random() < followup_share:
                prev_label = rng.choice(FOLLOWUP_PREVIOUS.get(label, (label,)))
                previous = _cap(rng.choice(TEMPLATES[prev_label]).format(**slots))
                question = _noise(_cap(rng.choice(follow).format(**slots)), rng)
            else:
                question = _noise(_cap(rng.choice(templates).format(**slots)), rng)
            if (question, previous) in seen:
                continue
            seen.add((question, previous))
            out.append(Example(question=question, label=label, previous=previous, source="synth"))
    return out
