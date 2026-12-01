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

export interface ReadyStep {
  id: string;
  title: string;
  done: boolean;
  hint: string;
}

/** 5 bước để công thức dùng được để tính (đúng các điều kiện máy chủ kiểm khi duyệt). */
export function readySteps(p: FormulaProposal, latex: string): ReadyStep[] {
  const filled = (s: string | string[] | undefined) => (Array.isArray(s) ? s.length > 0 && s.every((x) => x.trim()) : !!s?.trim());
  const caseDone = p.test_cases.some((c) => filled(c.expected) && p.variables.length > 0 && p.variables.every((v) => filled(c.inputs[v.key]?.value)));
  return [
    { id: "cong-thuc", title: "Công thức đúng như tài liệu", done: !!latex.trim(), hint: "Đối chiếu với tài liệu gốc; đọc sai thì sửa trực tiếp." },
    {
      id: "cach-tinh",
      title: "Cách tính và đơn vị kết quả",
      done: !!p.expression.trim() && !!p.unit,
      hint: "Thường hệ thống tự điền; chỉ cần kiểm tra lại.",
    },
    {
      id: "dai-luong",
      title: "Ý nghĩa và đơn vị của từng đại lượng",
      done: p.variables.length > 0 && p.variables.every((v) => v.label.trim() && v.unit),
      hint: "Ghi để người tính biết phải nhập số gì.",
    },
    {
      id: "dieu-kien",
      title: "Điều kiện áp dụng",
      done: p.conditions.length > 0 && p.conditions.every((c) => c.label.trim()),
      hint: "Một câu ngắn: khi nào được dùng công thức này.",
    },
    {
      id: "ca-kiem-tra",
      title: "Một ca kiểm tra",
      done: caseDone,
      hint: "Một bộ số liệu và kết quả tự tính tay (hoặc ví dụ trong tài liệu).",
    },
  ];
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

const GREEK: Record<string, string> = Object.fromEntries(
  ["alpha", "beta", "gamma", "delta", "epsilon", "eta", "theta", "lambda", "mu", "nu", "rho", "sigma", "tau", "phi", "omega"].map((g) => [g, `\\${g}`]),
);

/** Tên biến -> ký hiệu hiển thị: "t_k_tb" -> t̄_k, "delta_t" -> Δt, "rho" -> ρ, "h_ref" -> h_ref. */
export function keyToLatex(key: string): string {
  if (!/^[a-z][a-z0-9_]*$/.test(key)) return "";
  let parts = key.split("_");
  const bar = parts.length > 1 && parts[parts.length - 1] === "tb";
  if (bar) parts = parts.slice(0, -1);
  let prefix = "";
  if (parts[0] === "delta" && parts.length > 1) {
    prefix = "\\Delta ";
    parts = parts.slice(1);
  }
  const base = GREEK[parts[0]] ?? (parts[0].length > 2 ? `\\mathrm{${parts[0]}}` : parts[0]);
  const sub = parts.slice(1).join(",");
  const symbol = sub ? `${base}_{${sub}}` : base;
  return prefix + (bar ? `\\overline{${symbol}}` : symbol);
}
