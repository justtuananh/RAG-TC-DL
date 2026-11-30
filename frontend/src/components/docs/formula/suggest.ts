import type { FormulaProposal, FormulaSuggestion } from "../../../services/formulaApi";

/**
 * Áp gợi ý nhận diện vào bản nháp. Biểu thức và danh sách biến theo công thức (trừ khi người dùng đã tự sửa
 * biểu thức); ý nghĩa/đơn vị người dùng đã nhập luôn được giữ, chỉ điền chỗ còn trống.
 */
export function applySuggestion(
  old: FormulaProposal,
  s: FormulaSuggestion,
  opts: { keepExpression: boolean; autoTitle: boolean; fid: string },
): FormulaProposal {
  const next = { ...old };
  if (s.expression && !opts.keepExpression) {
    next.expression = s.expression;
    const previous = new Map(old.variables.map((v) => [v.key, v]));
    next.variables = s.variables.map((v) => {
      const p = previous.get(v.key);
      return p ? { ...v, ...p, label: p.label || v.label, unit: p.unit || v.unit } : v;
    });
    const keys = new Set(next.variables.map((v) => v.key));
    next.test_cases = old.test_cases.map((c) => ({ ...c, inputs: Object.fromEntries(Object.entries(c.inputs).filter(([k]) => keys.has(k))) }));
  }
  if (s.unit && !old.unit) next.unit = s.unit;
  if (s.title && opts.autoTitle) next.title = `${opts.fid} — ${s.title}`;
  return next;
}

/** Những gì còn thiếu để duyệt được (tính ở trình duyệt theo bản nháp đang sửa). */
export function missingFields(p: FormulaProposal): string[] {
  const out: string[] = [];
  if (!p.expression.trim()) out.push("Biểu thức tính");
  if (!p.unit) out.push("Đơn vị kết quả");
  if (p.variables.length === 0) out.push("Biến đầu vào");
  for (const v of p.variables) {
    if (!v.label.trim()) out.push(`Ý nghĩa của ${v.key || "biến"}`);
    if (!v.unit) out.push(`Đơn vị của ${v.key || "biến"}`);
  }
  return out;
}
