import { keyToLatex } from "./suggest";

/**
 * Biểu thức của bộ tính ("mean(t)", "rho*g*h", "abs(a-b)/sqrt(3)") -> LaTeX dễ đọc để hiển thị.
 * Chỉ để xem: không đổi biểu thức. Biểu thức không đọc được thì trả "" (giao diện hiện nguyên văn).
 */
const FUNCS: Record<string, (args: string[]) => string> = {
  mean: (a) => `\\operatorname{trung\\ bình}\\left(${a[0]}\\right)`,
  sqrt: (a) => `\\sqrt{${a[0]}}`,
  abs: (a) => `\\left|${a[0]}\\right|`,
  rss: (a) => `\\sqrt{\\textstyle\\sum ${a[0]}^{2}}`,
  slope: (a) => `\\operatorname{độ\\ dốc}\\left(${a.join(",\\ ")}\\right)`,
  max: (a) => `\\max\\left(${a.join(",\\ ")}\\right)`,
};

type Tok = { t: "num" | "name" | "op"; v: string };

function tokenize(src: string): Tok[] | null {
  const out: Tok[] = [];
  const re = /\s*(?:(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|([a-z][a-z0-9_]*)|(\*\*|[-+*/(),]))/y;
  let i = 0;
  while (i < src.length) {
    if (/^\s*$/.test(src.slice(i))) break;
    re.lastIndex = i;
    const m = re.exec(src);
    if (!m) return null;
    out.push(m[1] ? { t: "num", v: m[1] } : m[2] ? { t: "name", v: m[2] } : { t: "op", v: m[3] });
    i = re.lastIndex;
  }
  return out;
}

export function exprToLatex(expression: string): string {
  const toks = tokenize(expression.trim());
  if (!toks || !toks.length) return "";
  let i = 0;
  const peek = () => toks[i];
  const take = (v?: string) => {
    const tok = toks[i];
    if (!tok || (v !== undefined && tok.v !== v)) throw new Error("cú pháp");
    i += 1;
    return tok;
  };
  // Mỗi hàm trả [latex, mức ưu tiên]: 3 = nguyên tử, 2 = luỹ thừa, 1 = tích/thương, 0 = tổng.
  type Part = [string, number, string?]; // [latex, ưu tiên, phần trong ngoặc nếu là (…)]
  const paren = (x: Part, need: number) => (x[1] < need ? `\\left(${x[0]}\\right)` : x[0]);

  function sum(): Part {
    let left = product();
    while (peek()?.v === "+" || peek()?.v === "-") {
      const op = take().v;
      const right = product();
      left = [`${left[0]} ${op === "-" ? "-" : "+"} ${right[1] === 0 && op === "-" ? `\\left(${right[0]}\\right)` : right[0]}`, 0];
    }
    return left;
  }
  function product(): Part {
    let left = unary();
    while (peek()?.v === "*" || peek()?.v === "/") {
      const op = take().v;
      const right = unary();
      left = op === "/" ? [`\\frac{${left[2] ?? left[0]}}{${right[2] ?? right[0]}}`, 3] : [`${paren(left, 1)} \\cdot ${paren(right, 1)}`, 1];
    }
    return left;
  }
  function unary(): Part {
    if (peek()?.v === "-") {
      take();
      return [`-${paren(unary(), 1)}`, 1];
    }
    if (peek()?.v === "+") take();
    return power();
  }
  function power(): Part {
    const base = atom();
    if (peek()?.v === "**") {
      take();
      const exp = unary();
      return [`${paren(base, 3)}^{${exp[2] ?? exp[0]}}`, 2];
    }
    return base;
  }
  function atom(): Part {
    const tok = take();
    if (tok.t === "num") return [tok.v.replace(".", "{,}"), 3];
    if (tok.v === "(") {
      const inner = sum();
      take(")");
      return [`\\left(${inner[0]}\\right)`, 3, inner[0]];
    }
    if (tok.t === "name") {
      if (peek()?.v === "(") {
        const fn = FUNCS[tok.v];
        if (!fn) throw new Error("hàm");
        take("(");
        const args = [sum()[0]];
        while (peek()?.v === ",") {
          take();
          args.push(sum()[0]);
        }
        take(")");
        return [fn(args), 3];
      }
      const sym = keyToLatex(tok.v);
      if (!sym) throw new Error("tên");
      return [sym, 3];
    }
    throw new Error("cú pháp");
  }

  try {
    const out = sum();
    return i === toks.length ? out[0] : "";
  } catch {
    return "";
  }
}

/** Vế trái của công thức LaTeX khi có đúng một "=" ngoài ngoặc nhọn ("\\sum_{i=1}" không tính), hoặc "". */
export function leftSide(latex: string): string {
  let depth = 0;
  const at: number[] = [];
  for (let i = 0; i < latex.length; i += 1) {
    const ch = latex[i];
    if (ch === "{") depth += 1;
    else if (ch === "}") depth -= 1;
    else if (ch === "=" && depth === 0) at.push(i);
  }
  return at.length === 1 ? latex.slice(0, at[0]).trim() : "";
}
