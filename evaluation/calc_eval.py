"""Đo chức năng tính toán trong chat trên bộ ``evaluation/calc``.

    python -m evaluation.calc_eval extraction --docs build/spike_a
        # công thức tài liệu -> bản nháp của hệ (formula_registry): trích đúng LaTeX / biểu thức / đơn vị chưa
    OLLAMA_URL=http://.../api/chat python -m evaluation.calc_eval chat [--split dev|holdout] [--cache llm.json]
        # câu hỏi có số liệu -> ``chat_stream_events`` thật (bộ tính, trích số bằng LLM, kho công thức gồm các công
        # thức chuẩn của bộ); truy hồi và câu chữ của model viết câu trả lời được thay bằng đồ giả

Chấm chat theo từng mặt: chọn đúng công thức, gán đúng biến, số đúng, trình bày có công thức và nguồn. Kết quả
chung: ``dung``, ``hoi_lai`` (đủ số liệu mà lại hỏi), ``bo_sot`` (cần tính mà rơi về tài liệu/hướng dẫn),
``khop_nham`` (không cần công thức mà bộ tính công thức nhảy vào), ``sai``.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import itertools
import json
import re
from decimal import Decimal
from pathlib import Path

from formula_lab.engine import UNITS, Invalid, calculate, expression
from formula_registry.drafts import register_extraction
from formula_registry.validation import executable_spec

HERE = Path(__file__).parent / "calc"


def load_formulas() -> dict[str, dict]:
    items = json.loads((HERE / "formulas.json").read_text(encoding="utf-8"))
    return {f["key"]: f for f in items}


def load_cases(split: str | None = None) -> list[dict]:
    lines = (HERE / "cases.jsonl").read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip()]
    return [c for c in cases if split in (None, c["split"])]


def close(a: float, b: float) -> bool:
    return abs(a - b) <= max(abs(b) * 1e-4, 1e-9)


# ---------------------------------------------------------------- trích công thức


def _squash(latex: str) -> str:
    return re.sub(r"\s+|\(\d+\)$", "", latex.strip())


def _equivalent(draft_expr: str, draft_vars: list[dict], gold: dict) -> dict | None:
    """Phép đổi tên biến (nháp -> chuẩn) làm hai biểu thức cho cùng giá trị ở vài điểm, ưu tiên phép đổi khớp
    đơn vị (công thức giao hoán có nhiều phép đổi đúng); None nếu không có."""
    gold_vars = gold["variables"]
    if not draft_expr or len(draft_vars) != len(gold_vars) or len(gold_vars) > 7:
        return None
    points = [[Decimal(str(3 + 7 * i + 2 * k * k + k * i)) for i in range(8)] for k in range(3)]

    def value(var: dict, row: list, i: int):
        return [row[i], row[i] + 1, row[i] + 3] if var.get("kind") == "series" else row[i]

    orders = sorted(
        itertools.permutations(range(len(gold_vars))),
        key=lambda o: sum(
            d["unit"] != gold_vars[j]["unit"] for d, j in zip(draft_vars, o, strict=True)
        ),
    )
    for order in orders:
        same = True
        for row in points:
            gold_values = {v["key"]: value(v, row, i) for i, v in enumerate(gold_vars)}
            draft_values = {
                d["key"]: value(gold_vars[j], row, j)
                for d, j in zip(draft_vars, order, strict=True)
            }
            try:
                a = expression(gold["expression"], gold_values)
                b = expression(draft_expr, draft_values)
            except Invalid:
                same = False
                break
            if not close(float(a), float(b)):
                same = False
                break
        if same:
            return {d["key"]: gold_vars[j] for d, j in zip(draft_vars, order, strict=True)}
    return None


class _Capture:
    def add(self, source_path, document_id, source_hash, candidates):
        self.candidates = candidates
        return len(candidates)


def score_extraction(docs: Path) -> list[dict]:
    report = json.loads((docs / "extraction_report.json").read_text(encoding="utf-8"))
    entries = {Path(e["file"]).stem.replace(" ", "_"): e for e in report["files"]}
    drafts: dict[str, list] = {}
    rows = []
    for key, gold in load_formulas().items():
        doc = gold["doc"]
        if not gold["latex"]:  # quy định bằng lời văn: không có công thức để trích
            continue
        if doc not in drafts:
            capture = _Capture()
            markdown = (docs / f"{doc}.md").read_text(encoding="utf-8")
            register_extraction(f"{doc}.docx", doc, "", entries[doc], markdown, capture)
            drafts[doc] = capture.candidates
        want = _squash(gold["latex"])
        found = [d for d in drafts[doc] if want in _squash(d["source"]["latex"])]
        row = {"formula": key, "latex": bool(found), "expression": False, "units": False}
        for draft in found:
            p = draft["proposal"]
            mapping = _equivalent(p["expression"], p["variables"], gold)
            if mapping is None:
                continue
            row["expression"] = True
            row["units"] = p["unit"] == gold["unit"] and all(
                v["unit"] == mapping[v["key"]]["unit"] for v in p["variables"]
            )
            break
        if found and not row["expression"]:
            row["draft"] = found[0]["proposal"]["expression"]
        rows.append(row)
    return rows


# ---------------------------------------------------------------- chat


class Registry:
    """Kho công thức gồm đúng các công thức chuẩn của bộ, coi như đã duyệt; tính bằng bộ tính thật."""

    def __init__(self):
        self.formulas = [
            {
                "id": key,
                "revision": 1,
                "status": "approved",
                "source": {
                    "file": f["doc"] + ".docx",
                    "document_id": f["doc"],
                    "section": f["section"],
                    "latex": f["latex"],
                },
                "proposal": {
                    "title": f["title"],
                    "expression": f["expression"],
                    "unit": f["unit"],
                    "variables": f["variables"],
                    "conditions": [],
                },
            }
            for key, f in load_formulas().items()
        ]

    def approved(self):
        return self.formulas

    def pending(self):
        return []

    def compute(self, fid, revision, inputs, confirmations):
        formula = next(f for f in self.formulas if f["id"] == fid)
        return calculate(executable_spec(formula["proposal"], fid, revision), inputs, confirmations)


# Câu quy định trong tài liệu mà bộ tính cơ bản đọc giới hạn (QTKĐ 1.061 mục 6.3, 1.062 mục 6.2).
_SOURCES = [
    "Giá trị cho phép của sai số áp suất chỉnh đặt bằng ± 3% áp suất chỉnh đặt của van nhưng không nhỏ "
    "hơn ± 0,15 bar.",
    "Độ tụt áp sau 5 min không được vượt quá 5% giới hạn áp suất làm việc tối đa.",
]


def _hits(*_a, **_k):
    return [
        {"payload": {"text": t, "file_stem": "nguon", "section_path": "6"}, "score": 1.0}
        for t in _SOURCES
    ]


def patch_chat(cache_path: Path | None) -> list:
    """Thay truy hồi và model viết câu trả lời; trả danh sách nhận ``CalcOutcome`` của từng lượt."""
    from api.services import chat_stream
    from llm import generator
    from query import chat_calc

    registry = Registry()
    chat_calc.Registry = lambda: registry
    none = lambda *a, **k: None  # noqa: E731
    for module, names in (
        (chat_stream.faq, ["try_faq_answer"]),
        (chat_stream.doc_catalog, ["try_catalog_answer", "try_scope_listing"]),
        (chat_stream.doc_sections, ["try_section_answer", "comparison_facts"]),
        (chat_stream.doc_overview, ["try_document_answer"]),
        (chat_stream.extractive, ["reference_answer", "answer"]),
        (chat_stream.table_lookup, ["answer"]),
        (chat_stream, ["_registry_plan", "_detect_device_ambiguity", "_document_plan"]),
    ):
        for name in names:
            setattr(module, name, none)
    chat_stream.retriever.retrieve = _hits
    chat_stream.retriever.retrieve_pinned = _hits
    chat_stream._object_out_of_scope = lambda *a: False
    chat_stream._build_sources_payload = lambda results: []
    chat_stream.filter_by_confidence = lambda results: results
    chat_stream.build_context_and_citations = lambda *a, **k: ("", [])
    chat_stream._required_points = lambda *a: ""
    chat_stream.citations.add_citations = lambda body, *a: body
    chat_stream.generator.stream_ollama = lambda messages: iter(["__LLM__"])
    stems = {f["source"]["document_id"] for f in registry.formulas}
    chat_calc.router.route_files = lambda q: [
        s for s in stems if (m := re.search(r"\d\.\d{3}", s)) and m[0] in q
    ]
    outcomes: list = []
    try_calc = chat_calc.try_calc

    def recorded(*a, **k):
        outcome = try_calc(*a, **k)
        outcomes.append(outcome)
        return outcome

    chat_calc.try_calc = recorded
    if cache_path is not None:
        cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        real = generator.chat_once

        def cached(messages, **kwargs):
            key = hashlib.sha256(json.dumps(messages, ensure_ascii=False).encode()).hexdigest()
            if key not in cache:
                # máy đo có thể chạy model trên CPU: không để timeout của chat biến câu chậm thành câu sai
                cache[key] = real(messages, **kwargs | {"timeout_s": 900})
                cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
            return cache[key]

        generator.chat_once = cached
    return outcomes


def ask(case: dict) -> str:
    from api.schemas import ChatRequest
    from api.services import chat_stream

    history = [
        {"role": role, "content": text}
        for turn in case.get("history", [])
        for role, text in zip(("user", "assistant"), turn, strict=True)
    ]
    req = ChatRequest(message=case["q"], history=history, mode=case.get("mode", "auto"))
    answer = ""
    for event in chat_stream.chat_stream_events(req):
        data = json.loads(event.removeprefix("data: "))
        if data["type"] == "done":
            answer = data["answer"]
    return answer


def _base(value: str, unit: str) -> float:
    return float(Decimal(value) * Decimal(UNITS.get(unit, ("", "1"))[1]))


def _same_inputs(got: dict, gold: dict) -> bool:
    for key, (value, unit) in gold.items():
        if key not in got:
            return False
        value2, unit2 = got[key]
        a = value2 if isinstance(value2, list) else [value2]
        b = value if isinstance(value, list) else [value]
        if len(a) != len(b) or not all(
            close(_base(x, unit2), _base(y, unit)) for x, y in zip(a, b, strict=True)
        ):
            return False
    return True


def _bold_numbers(text: str) -> list[float]:
    out = []
    for bold in re.findall(r"\*\*(.+?)\*\*", text):
        out += [
            float(x.replace("−", "-").replace(",", "."))
            for x in re.findall(r"[-−]?\d+(?:,\d+)?", bold)
        ]
    if m := re.match(r"-?[\d ,]+ \S+ = (-?[\d,]+) \S+ \(hệ số", text):  # quy đổi đơn vị
        out.append(float(m[1].replace(",", ".")))
    return out


def judge(case: dict, outcome, answer: str, formulas: dict) -> dict:
    """``result`` cùng điểm từng mặt (chỉ cho câu cần công thức: select, assign, number, present)."""
    from llm.guards import CALC_MODE_NO_FORMULA, CALCULATION_GUIDE

    guided = answer.startswith((CALCULATION_GUIDE, CALC_MODE_NO_FORMULA))
    kind = outcome.kind if outcome is not None else None
    computed = kind == "answer" and (
        "__LLM__" in answer or "Bộ tính" in answer or "phê duyệt" in answer
    )
    asked = kind == "ask" and answer == outcome.text
    invalid = kind == "invalid" or answer.startswith(("Không tính được", "Không đổi được"))
    fell = guided or (answer == "__LLM__" and not computed)
    want, gold_key = case["type"], case.get("formula")
    if want == "none":
        return {"result": "dung" if fell and not guided else "khop_nham"}
    if want == "unsupported":
        return {"result": "dung" if fell else "khop_nham"}
    if want == "invalid":
        return {"result": "dung" if invalid else "bo_sot" if fell else "sai"}
    if want == "ask":
        title = formulas[gold_key]["title"]
        if asked:
            return {"result": "dung" if f"«{title}»" in answer else "sai"}
        return {"result": "bo_sot" if fell else "sai"}
    if gold_key is None:  # phép tính cơ bản / quy đổi đơn vị
        if computed or asked:
            return {"result": "khop_nham"}
        if any(close(n, case["expected"]) for n in _bold_numbers(answer)):
            return {"result": "dung"}
        return {"result": "bo_sot" if fell else "sai"}
    scores = {"select": False, "assign": False, "number": False, "present": False}
    if asked:
        scores["select"] = f"«{formulas[gold_key]['title']}»" in answer
        return {"result": "hoi_lai", **scores}
    if not computed:
        # Bộ tính cơ bản trả đúng số (hiệu, tỷ lệ) nhưng không có công thức và nguồn của tài liệu.
        number = any(
            close(n, case["expected"]) for n in _bold_numbers(answer)
        )  # theo đơn vị người dùng
        scores["number"] = number
        return {"result": "bo_sot" if fell else "khong_nguon" if number else "sai", **scores}
    gold = formulas[gold_key]
    mine = next((r for r in outcome.results if r["formula"]["id"] == gold_key), None)
    if mine is None:
        return {"result": "sai", **scores}
    scores["select"] = True
    scores["assign"] = _same_inputs(mine["inputs"], case["inputs"])
    scores["number"] = close(float(mine["result"]["value"]), case["expected"])
    latex = gold["latex"] or gold["expression"]
    scores["present"] = latex in answer and gold["doc"] in answer and gold["section"] in answer
    ok = scores["assign"] and scores["number"] and len(outcome.results) == 1
    result = "dung" if ok else "thua_cong_thuc" if scores["assign"] and scores["number"] else "sai"
    return {"result": result, **scores}


def score_chat(cases: list[dict], cache: Path | None) -> list[dict]:
    outcomes = patch_chat(cache)
    formulas = load_formulas()
    records = []
    for case in cases:
        outcomes.clear()
        answer = ask(case)
        outcome = outcomes[-1] if outcomes else None
        record = {**case, **judge(case, outcome, answer, formulas), "answer": answer}
        records.append(record)
        if record["result"] != "dung":
            print(
                f"{case['id']:4} {record['result']:14} {case['q']}\n     -> {answer[:150]!r}",
                flush=True,
            )
    return records


def report(records: list[dict]) -> None:
    for split in ("dev", "holdout"):
        rows = [r for r in records if r["split"] == split]
        if not rows:
            continue
        tally = collections.Counter(r["result"] for r in rows)
        print(f"\n[{split}] đúng {tally['dung']}/{len(rows)}  {dict(tally)}")
        scored = [r for r in rows if "select" in r]
        for name, label in (
            ("select", "chọn công thức"),
            ("assign", "gán biến"),
            ("number", "số đúng"),
            ("present", "trình bày có nguồn"),
        ):
            print(f"  {label:20} {sum(r[name] for r in scored)}/{len(scored)}")
        by_cat = collections.defaultdict(list)
        for r in rows:
            by_cat[r["cat"]].append(r["result"] == "dung")
        print("  " + "  ".join(f"{c} {sum(v)}/{len(v)}" for c, v in by_cat.items()))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("what", choices=["extraction", "chat"])
    ap.add_argument("--docs", type=Path, default=Path("build/spike_a"))
    ap.add_argument("--split", choices=["dev", "holdout"])
    ap.add_argument("--ids")
    ap.add_argument("--cache", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.what == "extraction":
        rows = score_extraction(args.docs)
        for row in rows:
            if not (row["expression"] and row["units"]):
                print(row)
        for name in ("latex", "expression", "units"):
            print(f"{name:11} {sum(r[name] for r in rows)}/{len(rows)}")
    else:
        cases = load_cases(args.split)
        if args.ids:
            cases = [c for c in cases if c["id"] in args.ids.split(",")]
        rows = score_chat(cases, args.cache)
        report(rows)
    if args.out:
        args.out.write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
