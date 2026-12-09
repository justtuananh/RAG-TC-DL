"""Tính trong chat bằng công thức ĐÃ DUYỆT (``formula_registry``).

Chat không tự tính: model 7B tính nhẩm sai và không kiểm đơn vị. Ở đây phép tính luôn do bộ tính
Decimal ``formula_lab.engine`` thực hiện trên công thức mà người duyệt đã phê duyệt đúng phiên bản
hiện tại; công thức nháp không bao giờ được dùng. Model chỉ làm một việc hẹp: đọc số liệu có sẵn
trong câu hỏi (JSON), và mỗi số trích ra phải xuất hiện NGUYÊN VĂN trong câu hỏi.

Kết quả của ``try_calc``:
- ``None``: không phải yêu cầu tính, hoặc chưa có công thức đã duyệt khớp -> luồng chat như cũ.
- ``ask``: khớp công thức nhưng thiếu số liệu -> hỏi lại đúng đại lượng còn thiếu.
- ``invalid``: bộ tính từ chối (đơn vị không tương thích, ngoài miền giá trị) -> nêu lý do.
- ``answer``: đã tính -> khối "KẾT QUẢ TÍNH" đưa vào ngữ cảnh để model diễn đạt và so với giới hạn.
Điều kiện áp dụng của công thức được nêu trong kết quả để người dùng tự đối chiếu.
"""

from __future__ import annotations

import json
import logging
import re
import unicodedata
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from core.settings_loader import get_settings
from formula_lab.engine import UNITS, Invalid
from formula_registry.analyze import GREEK_NAME, describe
from formula_registry.store import Registry
from llm import generator
from query.numbers import format_decimal
from retrieval import router

logger = logging.getLogger(__name__)

_UNIT_ALIASES = {"phút": "min", "giây": "s", "giờ": "h", "oc": "°C", "℃": "°C", "độ c": "°C"}
_UNITS_BY_LOWER = {k.lower(): k for k in UNITS} | {
    k: v for k, v in _UNIT_ALIASES.items() if v in UNITS
}
_UNIT_ALT = "|".join(re.escape(u) for u in sorted(_UNITS_BY_LOWER, key=len, reverse=True))
_QTY = re.compile(rf"(?<![\w.,])(-?\d+(?:[.,]\d+)?)\s*({_UNIT_ALT})(?![A-Za-zÀ-ỹ/])", re.IGNORECASE)
_NUMBER = re.compile(r"(?<![\w.,])-?\d+(?:[.,]\d+)?")
# Câu trả lời "hỏi lại số liệu" của chính module này: lượt sau chỉ gửi số liệu thì ghép với câu hỏi trước.
ASK_PREFIX = "Chưa đủ số liệu để tính theo công thức"
# Từ chức năng tiếng Việt: không dùng để khớp tên đại lượng.
_STOP = frozenset(
    "la cua va hay hoac co khong duoc bi bao nhieu gi nao the nhu sao nhung cac mot nay do khi thi "
    "ma de trong theo voi cho tu den ve can phai bang tai o neu rat hoi toi ban tinh cua".split()
)


@dataclass
class CalcOutcome:
    kind: str  # "answer" | "ask" | "invalid"
    text: str = ""  # trả lời tất định cho ask / invalid
    block: str = ""  # khối KẾT QUẢ TÍNH cho ngữ cảnh LLM (answer)
    summary: str = (
        ""  # cùng nội dung không kèm dòng hướng dẫn: câu trả lời tất định khi model diễn đạt sai số
    )
    results: list[dict] = field(default_factory=list)
    question: str = (
        ""  # câu hỏi đã ghép với lượt hỏi lại số liệu: dùng để tìm nguồn và hỏi LLM (answer)
    )
    recheck: bool = False  # lượt "tính sai / tính lại": trả lời tất định, không qua LLM


def _fold(text: str) -> str:
    """Bỏ dấu, chữ Hy Lạp thành tên ASCII như khóa biến của bộ tính ("δmax" -> "deltamax" khớp ``delta_max``)."""
    t = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(GREEK_NAME.get(c, c) for c in t if unicodedata.category(c) != "Mn")


def _key(name: str) -> str:
    """Khóa biến so được với ký hiệu: "delta_max", "δmax", "δ max" -> "deltamax"."""
    return re.sub(r"[^a-z0-9]", "", _fold(name))


def _tokens(text: str, min_len: int = 2) -> set[str]:
    """Từ đã bỏ dấu. Mã lẫn chữ và số ("PLT200") cho cả từ nguyên và từng phần ("plt", "200") để khớp
    cách viết có gạch nối ("PLT-200")."""
    words = set()
    for word in re.findall(r"[a-z0-9]+", _fold(text)):
        words.add(word)
        words.update(re.findall(r"[a-z]+|[0-9]+", word))
    return {t for t in words if len(t) >= min_len and t not in _STOP}


# Đuôi " - QTKĐ 1.159" / " — QTHC 1.025:2009 (…)" và số thứ tự "(1)", "(D.5)" trong tên công thức: không phải
# lời mô tả đại lượng, không tính vào tỷ lệ khớp tên.
_TITLE_SUFFIX = re.compile(r"\s+[-–—]\s+(?:QTK[ĐD]|QTHC|TCVN|ĐLVN|DLVN|A\d)\b.*$", re.IGNORECASE)
_TITLE_NUMBER = re.compile(r"\((?:[A-Z]\.)?\d+(?:\.\d+)*\)")


def _title_words(title: str) -> set[str]:
    return _tokens(_TITLE_NUMBER.sub(" ", _TITLE_SUFFIX.sub("", title)), min_len=1)


def _decimal(raw: object) -> Decimal | None:
    try:
        d = Decimal(str(raw).strip().replace(",", "."))
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


def _message_numbers(message: str) -> set[Decimal]:
    """Các số NGUYÊN VĂN trong câu hỏi, so theo giá trị ("0.3" khớp "0,30"), giữ dấu âm."""
    return {d for d in (_decimal(n) for n in _NUMBER.findall(message)) if d is not None}


def _same_quantity(value: Decimal, unit: str, message: str) -> tuple[str, str] | None:
    """Model đã tự đổi đơn vị ("4.903325 kPa" -> 4903.325 Pa): tìm lại đúng một đại lượng trong câu hỏi có cùng
    giá trị sau quy đổi và trả về số + đơn vị NGUYÊN VĂN của nó (bộ tính tự quy đổi)."""
    target = UNITS.get(unit)
    if target is None:
        return None
    found = []
    for raw, raw_unit in _QTY.findall(message):
        u = _norm_unit(raw_unit)
        d = _decimal(raw)
        if u is None or d is None or UNITS[u][0] != target[0]:
            continue
        if abs(d * Decimal(UNITS[u][1]) - value * Decimal(target[1])) <= abs(
            value * Decimal(target[1])
        ) * Decimal("1e-9"):
            found.append((format(d, "f"), u))
    return found[0] if len(set(found)) == 1 else None


def _verbatim(raw: object, numbers: set[Decimal]) -> str | None:
    """Số model trích ra nếu nó có trong câu hỏi. Model hay bỏ dấu âm ("chiều cao -0.5 m" -> 0.5): khi chỉ
    số âm có trong câu hỏi thì lấy số âm, để bộ tính báo ngoài miền thay vì tính trên số đã đổi dấu."""
    d = _decimal(raw)
    if d is None:
        return None
    if d in numbers:
        return format(d, "f")
    if -d in numbers:
        return format(-d, "f")
    return None


def _norm_unit(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    u = raw.strip()
    return _UNITS_BY_LOWER.get(u.lower()) if u else None


_fmt = format_decimal


# "Tính <đại lượng> của/với/khi/trên ...": đại lượng người dùng muốn tính (đã bỏ dấu).
_ASKED = re.compile(
    r"\btinh(?:\s+toan)?\s+(?:giup\s+|cho\s+(?:toi|em|minh)\s+)?(.+?)"
    r"(?=\s+(?:cua|voi|khi|tren|theo|tai|cho|biet|neu|la|bang|lan|o|duoc|va|hoac)\b|[,.:;?!(]|$)"
)


# Không phải tên đại lượng: lời nhờ, "kết luận", số đếm ("trung bình ba lần đo").
_ASK_FILLER = frozenset(
    "giup ho dum toi em minh ra lai nhe ket luan mot hai ba bon nam sau bay tam chin muoi cac nhung".split()
)
# "Tính giá trị γ" hỏi chính γ: bỏ cả cụm (chữ "gia" đứng riêng còn trong "gia tốc").
_VALUE_OF = re.compile(r"\bgia tri\b")


# Mã văn bản ("QTKĐ 1.021:2014", "TCVN 6165:2009", "ISO/IEC 17025:2017") không phải số liệu.
_DOC_CODE = re.compile(
    r"(?:\b(?:QTK[ĐD]|QTHC|ĐLVN|DLVN|TCVN)(?:\s+ISO/IEC)?|\bISO/IEC)[\s_]*\d+(?:[.:/_-]\d+)*",
    re.IGNORECASE,
)


def _given_values(message: str) -> int:
    """Số lượng số liệu trong câu hỏi, không kể mã văn bản."""
    return len(_NUMBER.findall(_DOC_CODE.sub(" ", message)))


def _wants_calc(message: str, cfg) -> bool:
    """Yêu cầu tính: có động từ tính, hoặc hỏi giá trị ("là bao nhiêu") kèm số liệu cho sẵn."""
    if re.search(cfg.intent_pattern, message, re.IGNORECASE):
        return True
    return bool(
        re.search(cfg.value_question_pattern, message, re.IGNORECASE)
        and _given_values(message) >= cfg.min_given_values
    )


def _of_named_documents(message: str, formulas: list[dict]) -> list[dict]:
    """Câu hỏi nêu mã văn bản (QTKĐ/QTHC 1.021) thì chỉ công thức của văn bản đó được dùng, kể cả khi văn bản đó
    chưa có công thức nào được duyệt: không mượn công thức cùng tên của văn bản khác (QTHC 1.021 cho QTKĐ 1.021).
    Chỉ tên thiết bị thì không giới hạn: tên chung ("áp kế píttông chuẩn", "AKKĐ") trỏ cả văn bản anh em
    (1.159 / 1.160), giới hạn theo tên làm mất công thức đúng (đo trên 241 công thức đã duyệt của chatbotaime)."""
    try:
        if not router.names_number(message):
            return formulas
        named = router.route_files(message)
    except Exception as exc:  # noqa: BLE001 - không xác định được tài liệu thì xét mọi công thức như cũ
        logger.warning("Không xác định được tài liệu câu hỏi nêu: %s", exc)
        return formulas
    if not named:
        return formulas
    return [f for f in formulas if f["source"].get("document_id") in named]


def _asked_quantity(message: str) -> set[str]:
    m = _ASKED.search(_fold(message))
    return _tokens(_VALUE_OF.sub(" ", m.group(1))) - _ASK_FILLER if m else set()


def _rank(message: str, formulas: list[dict], cfg) -> list[dict]:
    """Công thức đã duyệt mà câu hỏi nhắc tới các biến của nó (nhãn hoặc ký hiệu)."""
    msg = _tokens(message)
    msg_single = _tokens(message, min_len=1)
    asked = _asked_quantity(message)
    scored = []
    for f in formulas:
        p = f["proposal"]
        variables = p.get("variables") or []
        # Câu hỏi nêu đại lượng cần tính ("độ lệch chuẩn"): công thức phải nói tới đúng đại lượng đó trong tên
        # hoặc nhãn biến. Chỉ trùng nhãn biến ("số đọc") thì công thức tính đại lượng khác (trung bình).
        named = _tokens(p.get("title", "")) | {
            t for v in variables for t in _tokens(v.get("label", "") + " " + v.get("key", ""))
        }
        if asked - named:
            continue
        per_var = []
        for v in variables:
            label = _tokens(v.get("label", ""))
            hit = len(label & msg) / len(label) if label else 0.0
            key = _key(v.get("key", ""))
            if len(key) >= 2 and key in msg:
                hit = 1.0
            per_var.append(hit)
        # Bản nháp chưa có biến chỉ khớp được theo tên; công thức đã duyệt luôn có biến.
        coverage = sum(per_var) / len(per_var) if per_var else 0.0
        # tên công thức so cả chữ đơn ("UCL biểu đồ X" khác "UCL biểu đồ R")
        title = _title_words(p.get("title", ""))
        title_hit = len(title & msg_single) / len(title) if title else 0.0
        by_title = title_hit >= cfg.min_title_coverage
        if coverage >= cfg.min_variable_coverage or by_title:
            # Ngưỡng tên chỉ để được xét; thứ tự theo tổng mức khớp biến và tên (mã thiết bị như "PLT200" khớp
            # nhãn biến nên công thức đúng thiết bị đứng trước công thức chỉ trùng từ chung "giá trị trung bình").
            scored.append((coverage + title_hit, len(variables), f))
    scored.sort(key=lambda x: x[:2], reverse=True)
    return [f for *_, f in scored[: cfg.max_formulas]]


# "δmax=0,2", "Pm = 42 bar": ký hiệu gán số, đơn vị (nếu có) đứng ngay sau. Không đơn vị thì sau số phải là dấu câu
# hoặc hết câu; "x = 5 vòng/giây", "δ = 0,2 khi ..." để model đọc.
_ASSIGN = re.compile(
    rf"(?<!\w)([^\W\d_]\w{{0,11}})\s*=\s*(-?\d+(?:[.,]\d+)?)(?!\d)"
    rf"(?:\s*({_UNIT_ALT})(?![A-Za-zÀ-ỹ/])|(?!\s*[^\s.,;:!?)]))",
    re.IGNORECASE,
)


def _assigned(message: str, variables: list[dict]) -> dict[str, tuple[str, str]]:
    """Biến được gán số rõ ràng bằng khóa hoặc ký hiệu đầu nhãn ("δmax - sai số ..."). Không đơn vị thì dùng đơn
    vị của biến trong công thức đã duyệt (kết quả nêu lại số kèm đơn vị để người dùng đối chiếu)."""
    by_name: dict[str, dict] = {}
    for v in variables:
        if v.get("kind") == "series":
            continue
        symbol = (
            v.get("label", "").split(" - ", 1)[0].strip() if " - " in v.get("label", "") else ""
        )
        for name in (v["key"], symbol):
            if name and len(name) <= 12 and _key(name):
                by_name[_key(name)] = v
    out: dict[str, tuple[str, str]] = {}
    for symbol, number, unit in _ASSIGN.findall(message):
        v = by_name.get(_key(symbol))
        d = _decimal(number)
        if v is None or d is None:
            continue
        u = _norm_unit(unit) if unit else v["unit"]
        if u:
            out[v["key"]] = (format(d, "f"), u)
    return out


def _extract(message: str, cands: list[dict], cfg) -> dict[str, dict[str, tuple[str, str]]]:
    """{id công thức: {biến: (số, đơn vị chuẩn)}} từ số liệu NGUYÊN VĂN trong câu hỏi. Cặp "ký hiệu = số" đọc tất
    định và thắng số model trích; đủ mọi biến của một công thức thì không gọi model."""
    assigned = {f["id"]: _assigned(message, f["proposal"]["variables"]) for f in cands}
    if any(len(assigned[f["id"]]) == len(f["proposal"]["variables"]) for f in cands):
        return assigned
    by_model = _extract_by_model(message, cands, cfg)
    return {f["id"]: by_model.get(f["id"], {}) | assigned[f["id"]] for f in cands}


def _extract_by_model(
    message: str, cands: list[dict], cfg
) -> dict[str, dict[str, tuple[str, str]]]:
    """Model đọc số liệu (JSON); mỗi số phải có NGUYÊN VĂN trong câu hỏi."""
    lines = []
    for n, f in enumerate(cands, 1):
        p = f["proposal"]
        vs = "; ".join(
            f'{v["key"]} = "{v.get("label", "")}" (đơn vị {v["unit"]}'
            + (", danh sách số" if v.get("kind") == "series" else "")
            + ")"
            for v in p["variables"]
        )
        lines.append(f'F{n} — {p["title"]}: {vs}')
    prompt = (
        f"Câu hỏi: {message}\n\nCông thức:\n" + "\n".join(lines) + "\n\n"
        'Trả về JSON dạng {"F1": {"<biến>": {"value": "<số>", "unit": "<đơn vị>"}}}. Mỗi biến: lấy số và đơn vị '
        "NGUYÊN VĂN trong câu hỏi cho đúng đại lượng đó, giữ cả dấu âm; KHÔNG đổi đơn vị (500 mm thì ghi 500 và mm); "
        'biến danh sách số thì "value" là mảng các số; không suy đoán, không tính; không có thì null.'
    )
    raw = generator.chat_once(
        [
            {
                "role": "system",
                "content": "Bạn chỉ trích số liệu có sẵn trong câu hỏi và trả về JSON hợp lệ.",
            },
            {"role": "user", "content": prompt},
        ],
        num_predict=cfg.num_predict,
        timeout_s=cfg.timeout_s,
        json_mode=True,
    )
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    msg_numbers = _message_numbers(message)
    out: dict[str, dict[str, tuple[str, str]]] = {}
    for n, f in enumerate(cands, 1):
        got = data.get(f"F{n}") if isinstance(data, dict) else None
        if not isinstance(got, dict):
            continue
        variables = f["proposal"]["variables"]
        if (
            len(variables) == 1 and "value" in got
        ):  # model bỏ tầng tên biến khi công thức chỉ có một biến
            got = {variables[0]["key"]: got}
        # Model hay ghi ký hiệu thay cho khóa biến ("δmax" cho delta_max): so theo dạng đã bỏ dấu.
        got = {_key(k): e for k, e in got.items()}
        keep: dict[str, tuple[str, str]] = {}
        for v in f["proposal"]["variables"]:
            e = got.get(_key(v["key"]))
            if not isinstance(e, dict):
                continue
            # Đơn vị gõ tay của biến ("r/min") không có trong bảng UNITS: chỉ nhận khi đúng y hệt đơn vị đó.
            raw_unit = str(e.get("unit") or "").strip()
            unit = _norm_unit(raw_unit) or (
                v["unit"] if v["unit"] == "1" or raw_unit == v["unit"] else None
            )
            raw = e.get("value")
            if v.get("kind") != "series" and isinstance(raw, list) and len(raw) == 1:
                raw = raw[0]  # model đôi khi bọc một số trong mảng: "h": {"value": [0.5]}
            if v.get("kind") == "series":
                items = (
                    raw if isinstance(raw, list) else re.split(r"[;\s]+", str(raw or "").strip())
                )
                values = [_verbatim(x, msg_numbers) for x in items if str(x).strip()]
                value = values if values and None not in values else None
            else:
                value = _verbatim(raw, msg_numbers)
                d = _decimal(raw)
                if value is None and unit and d is not None:
                    value, unit = _same_quantity(d, unit, message) or (None, unit)
            if value is not None and unit:
                keep[v["key"]] = (value, unit)
        out[f["id"]] = keep
    return out


def _constraint(v: dict) -> str:
    lo, hi = v.get("min"), v.get("max")
    parts = []
    if lo is not None:
        parts.append(("> " if v.get("exclusive_min") else "≥ ") + str(lo))
    if hi is not None:
        parts.append(("< " if v.get("exclusive_max") else "≤ ") + str(hi))
    return f" (miền cho phép: {_with_unit(', '.join(parts), v['unit'])})" if parts else ""


def _explain(err: Invalid, f: dict, inputs: dict) -> str:
    msg = str(err)
    for v in f["proposal"]["variables"]:
        if msg.endswith(": " + v["key"]):
            return f"{msg.split(':')[0]} đối với «{v.get('label', v['key'])}»{_constraint(v)}"
    return msg


def _with_unit(text: str, unit: str) -> str:
    """Số kèm đơn vị; đại lượng không thứ nguyên (đơn vị "1") không ghi đơn vị: "−0,8 1" hiển thị thành
    "−0,81" khi công thức được render."""
    return text if unit in ("1", "") else f"{text} {unit}"


def _alt_units(value: Decimal, unit: str) -> str:
    cat = UNITS.get(unit, ("",))[0]
    if cat != "pressure":
        return ""
    base = value * Decimal(UNITS[unit][1])
    alts = [f"{_fmt(base / Decimal(UNITS[u][1]))} {u}" for u in ("bar", "MPa") if u != unit]
    return " (= " + " = ".join(alts) + ")"


def _ask(f: dict, missing: list[dict]) -> CalcOutcome:
    items = "\n".join(
        f"- {v.get('label', v['key'])} ({v['key']})"
        + ("" if v["unit"] in ("1", "") else f", đơn vị {v['unit']}")
        for v in missing
    )
    return CalcOutcome(
        "ask",
        text=(
            f"{ASK_PREFIX} «{f['proposal']['title']}» "
            f"({f['source']['file']}). Còn thiếu:\n\n{items}\n\n"
            "Vui lòng cho biết các giá trị này (kèm đơn vị) rồi hỏi lại."
        ),
    )


def _recheck_chain(message: str, turns: list[tuple[str, str]], cfg) -> list[str] | None:
    """Câu "sai rồi / nhầm, h = 0,5 m / tính lại với ...": các dòng [câu tính gốc, ..., câu này].

    Lùi qua lịch sử: lượt cũng là câu sửa, hoặc là số liệu trả lời câu hỏi lại, thì gom vào; gặp câu tính
    (có ý định tính, không phải hỏi cách tính) thì đó là câu gốc. Không có câu gốc thì không phải tính lại.
    """
    intent = lambda s: re.search(cfg.intent_pattern, s, re.IGNORECASE)  # noqa: E731
    fix = lambda s: re.search(cfg.recheck_pattern, s, re.IGNORECASE)  # noqa: E731
    if not turns or not fix(message):
        return None
    lines = [message]
    for i in range(len(turns) - 1, -1, -1):
        user = turns[i][0]
        after_ask = i > 0 and turns[i - 1][1].startswith(ASK_PREFIX)
        if fix(user) or (after_ask and not intent(user)):
            lines.insert(0, user)
            continue
        if intent(user) and not re.search(cfg.explain_pattern, user, re.IGNORECASE):
            lines.insert(0, user)
            return lines
        return None
    return None


def _same_kind(unit: str, var_unit: str) -> bool:
    return UNITS.get(unit, ("?",))[0] == UNITS.get(var_unit, ("!",))[0]


def _extract_lines(
    lines: list[str], cands: list[dict], cfg
) -> dict[str, dict[str, tuple[str, str]]]:
    """Trích từng dòng theo thứ tự; dòng sau ghi đè đại lượng dòng trước (câu sửa số liệu). Giá trị ở dòng
    sửa mà khác loại đơn vị với biến ("phải là 4903325 Pa" cho biến chiều cao) bị bỏ: đó là kết quả người dùng
    tự nêu, không phải số liệu đầu vào."""
    units = {f["id"]: {v["key"]: v["unit"] for v in f["proposal"]["variables"]} for f in cands}
    out: dict[str, dict[str, tuple[str, str]]] = {}
    for n, line in enumerate(lines):
        if not _NUMBER.search(line):
            continue
        for fid, vals in _extract(line, cands, cfg).items():
            for key, (value, unit) in vals.items():
                if n and not isinstance(value, list) and not _same_kind(unit, units[fid][key]):
                    continue
                out.setdefault(fid, {})[key] = (value, unit)
    return out


def try_calc(
    message: str,
    *,
    prior: tuple[str, str] | None = None,
    history: list[tuple[str, str]] | None = None,
    registry: Registry | None = None,
    forced: bool = False,
) -> CalcOutcome | None:
    """``history``: các lượt (câu hỏi, câu trả lời) trước, cũ trước mới sau (``prior``: chỉ lượt ngay trước).
    Lượt trước hỏi lại số liệu thì câu này là phần số liệu bổ sung: ghép với câu hỏi trước rồi tính.
    Câu báo tính sai / sửa số liệu thì tính lại theo câu tính gần nhất, số liệu mới ghi đè.
    ``forced``: người dùng đã bật chế độ Tính toán, không cần động từ "tính" và câu "thế nào" vẫn được tính."""
    cfg = get_settings().calc
    if not cfg.enabled:
        return None
    turns = (
        [tuple(t) for t in history] if history is not None else ([tuple(prior)] if prior else [])
    )
    chain = _recheck_chain(message, turns, cfg)
    if chain:
        message = "\n".join(chain)
    elif (
        turns
        and turns[-1][1].startswith(ASK_PREFIX)
        and not re.search(cfg.intent_pattern, message, re.IGNORECASE)
    ):
        message = f"{turns[-1][0]}\n{message}"
    if not forced and not _wants_calc(message, cfg):
        return None
    if not forced and re.search(cfg.explain_pattern, message, re.IGNORECASE):
        return None
    try:
        formulas = (registry or Registry()).approved()
    except Exception as exc:  # noqa: BLE001 - không đọc được kho công thức thì chat như cũ
        logger.warning("Không đọc được kho công thức: %s", exc)
        return None
    formulas = _of_named_documents(message, formulas) if formulas else []
    cands = _rank(message, formulas, cfg) if formulas else []
    if not cands:
        return None
    if not _NUMBER.search(message):  # chỉ nêu tên công thức: hỏi đủ số liệu của công thức khớp nhất
        return _ask(cands[0], cands[0]["proposal"]["variables"])
    try:
        extracted = _extract_lines(chain, cands, cfg) if chain else _extract(message, cands, cfg)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Không trích được số liệu để tính: %s", exc)
        return None

    reg = registry or Registry()
    done: list[dict] = []
    errors: list[str] = []
    partial: tuple[int, dict, list[dict]] | None = None
    for f in cands:
        p = f["proposal"]
        got = extracted.get(f["id"], {})
        missing = [v for v in p["variables"] if v["key"] not in got]
        if missing:
            if got and (partial is None or len(got) > partial[0]):
                partial = (len(got), f, missing)
            continue
        inputs = {k: {"value": val, "unit": unit} for k, (val, unit) in got.items()}
        try:
            res = reg.compute(
                f["id"], f["revision"], inputs, {c["key"]: True for c in p["conditions"]}
            )
        except Invalid as exc:
            errors.append(f"«{p['title']}»: {_explain(exc, f, inputs)}")
            continue
        except Exception as exc:  # noqa: BLE001 - công thức hết hiệu lực, v.v.
            logger.warning("Không tính được công thức %s: %s", f["id"], exc)
            continue
        done.append({"formula": f, "inputs": got, "result": res})

    if done:
        lines = [
            "KẾT QUẢ TÍNH (bộ tính Decimal, công thức đã được người duyệt phê duyệt; dùng đúng các số này, không tự tính lại):"
        ]
        for d in done:
            f, res = d["formula"], d["result"]
            val = Decimal(res["value"])
            ins = "; ".join(
                f"{k} = "
                + _with_unit(
                    "; ".join(_fmt(Decimal(x)) for x in v)
                    if isinstance(v, list)
                    else _fmt(Decimal(v)),
                    u,
                )
                for k, (v, u) in d["inputs"].items()
            )
            conds = "; ".join(c["label"] for c in f["proposal"]["conditions"] if c.get("label"))
            lines.append(
                f"• {f['proposal']['title']} — {f['source']['file']} ({f['source'].get('section', '')}): "
                f"{f['proposal']['expression']} với {ins} → kết quả = {_with_unit(_fmt(val), res['unit'])}"
                f"{_alt_units(val, res['unit'])}."
                + (f" Điều kiện áp dụng (người dùng tự đối chiếu): {conds}" if conds else "")
            )
        if errors:
            lines.append("Không tính được: " + " | ".join(errors))
        return CalcOutcome(
            "answer",
            block="\n".join(lines),
            summary="\n".join(lines[1:]),
            results=done,
            question=message,
            recheck=bool(chain),
        )
    if errors:
        return CalcOutcome(
            "invalid",
            text="Không tính được vì số liệu không hợp lệ: "
            + " | ".join(errors)
            + ". Vui lòng kiểm tra lại số liệu.",
        )
    if partial is not None:
        _, f, missing = partial
        return _ask(f, missing)
    return None


# Đuôi "được tính theo công thức (3)" của dòng dẫn: không phải tên đại lượng.
_LEAD_IN_TAIL = re.compile(
    r"\s*(?:(?:(?:được|đuợc)\s+)?(?:tính|xác định)\s+)?(?:theo|bằng)\s+(?:các\s+)?(?:công|biểu)\s+thức.*$",
    re.IGNORECASE,
)
# "Xác định giá trị trung bình ..." / "Tính độ lệch chuẩn ...": động từ dẫn, không phải tên đại lượng.
_LEAD_IN_VERB = re.compile(r"^(?:xác định|tính)\s+", re.IGNORECASE)
_LEAD_IN_SYMBOL = re.compile(r"^\S{1,8}\s+là\s+", re.IGNORECASE)
# Tên tự đặt lúc tạo nháp ("F012 — Đánh giá độ không đảm bảo đo"): chỉ là mã + tên mục.
_GENERIC_TITLE = re.compile(r"^F\d+\s*[—–-]")


def _named(draft: dict) -> dict:
    """Bản nháp tên chung được đặt tên theo tài liệu (dòng dẫn / định nghĩa vế trái) để khớp câu hỏi."""
    title = draft["proposal"].get("title", "")
    if title and not _GENERIC_TITLE.match(title):
        return draft
    src = draft.get("source", {})
    named = _lead_in_name(
        describe(src.get("latex") or "", src.get("context") or "", src.get("fid") or "")
    )
    if not named:
        return draft
    return {**draft, "proposal": {**draft["proposal"], "title": named}}


def _lead_in_name(text: str) -> str:
    """Tên đại lượng từ dòng dẫn của tài liệu: bỏ động từ dẫn, đuôi "theo công thức / biểu thức sau" và ký hiệu
    ("ρa là khối lượng riêng ..." mất ký hiệu công thức khi trích thành "a là ...")."""
    name = _LEAD_IN_VERB.sub("", _LEAD_IN_SYMBOL.sub("", _LEAD_IN_TAIL.sub("", text.strip())))
    return name[0].upper() + name[1:] if name else ""


def pending_matches(
    message: str, *, registry: Registry | None = None, forced: bool = False
) -> list[dict]:
    """Bản nháp CHƯA DUYỆT khớp một yêu cầu tính: chat chỉ cho quản trị mở để duyệt, không tính bằng chúng.
    ``forced``: chế độ Tính toán, như ``try_calc``."""
    cfg = get_settings().calc
    if not cfg.enabled or not (forced or _wants_calc(message, cfg)):
        return []
    if not forced and re.search(cfg.explain_pattern, message, re.IGNORECASE):
        return []
    try:
        drafts = (registry or Registry()).pending()
    except Exception as exc:  # noqa: BLE001 - không đọc được kho công thức thì trả lời như cũ
        logger.warning("Không đọc được kho công thức: %s", exc)
        return []
    # Trả bản đã đặt tên theo tài liệu: tên đó cũng là chữ hiển thị trên link cho quản trị.
    drafts = _of_named_documents(message, drafts) if drafts else []
    return _rank(message, [_named(d) for d in drafts], cfg) if drafts else []
