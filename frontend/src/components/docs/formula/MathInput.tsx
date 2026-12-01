import { useEffect, useRef, useState } from "react";
import type { MathfieldElement } from "mathlive";
import { button, field } from "./shared";

/** Mẫu chèn nhanh, như thanh công cụ của MathType. #@ = phần đang chọn, #? = ô trống. */
const TEMPLATES: { label: string; title: string; latex: string }[] = [
  { label: "a/b", title: "Phân số", latex: "\\frac{#@}{#?}" },
  { label: "√", title: "Căn bậc hai", latex: "\\sqrt{#@}" },
  { label: "xₐ", title: "Chỉ số dưới", latex: "#@_{#?}" },
  { label: "xᵃ", title: "Số mũ", latex: "#@^{#?}" },
  { label: "x̄", title: "Gạch trên (giá trị trung bình)", latex: "\\overline{#@}" },
  { label: "|x|", title: "Trị tuyệt đối", latex: "\\left|#@\\right|" },
  { label: "( )", title: "Ngoặc", latex: "\\left(#@\\right)" },
  { label: "Σ/n", title: "Trung bình của n lần đo", latex: "\\frac{\\sum_{i=1}^{n}#?_{i}}{n}" },
  { label: "×", title: "Nhân", latex: "\\times" },
  { label: "±", title: "Cộng trừ", latex: "\\pm" },
  { label: "Δ", title: "Delta", latex: "\\Delta " },
  { label: "ρ", title: "Rho", latex: "\\rho " },
  { label: "π", title: "Pi", latex: "\\pi " },
];

/**
 * Ô soạn công thức trực quan (MathLive): gõ như Word, chèn mẫu bằng thanh công cụ hoặc bàn phím ký hiệu ảo.
 * MathLive tải khi mở form sửa; nếu không tải được thì sửa dạng LaTeX trong ô chữ.
 */
export default function MathInput({ value, onChange, label }: { value: string; onChange: (latex: string) => void; label: string }) {
  const host = useRef<HTMLDivElement>(null);
  const mathfield = useRef<MathfieldElement | null>(null);
  const changeRef = useRef(onChange);
  changeRef.current = onChange;
  const [state, setState] = useState<"loading" | "ready" | "failed">("loading");
  const [showLatex, setShowLatex] = useState(false);

  useEffect(() => {
    let alive = true;
    import("mathlive")
      .then(({ MathfieldElement }) => {
        if (!alive || !host.current) return;
        // Phông KaTeX đã nạp sẵn cùng trang (index.css); không tải phông/âm thanh từ mạng.
        MathfieldElement.fontsDirectory = null;
        MathfieldElement.soundsDirectory = null;
        const el = new MathfieldElement();
        el.mathVirtualKeyboardPolicy = "manual";
        el.smartFence = true;
        el.setAttribute("aria-label", label);
        el.value = value;
        el.addEventListener("input", () => changeRef.current(el.value));
        host.current.appendChild(el);
        mathfield.current = el;
        setState("ready");
      })
      .catch(() => alive && setState("failed"));
    return () => {
      alive = false;
      mathfield.current?.remove();
      mathfield.current = null;
    };
    // Chỉ tạo một lần; giá trị ngoài đổi được đồng bộ ở effect dưới.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const el = mathfield.current;
    if (el && el.value !== value) el.value = value;
  }, [value]);

  function insert(latex: string) {
    const el = mathfield.current;
    if (!el) return;
    el.focus();
    el.insert(latex, { selectionMode: "placeholder", format: "latex" });
    changeRef.current(el.value);
  }
  function toggleKeyboard() {
    const el = mathfield.current;
    if (!el) return;
    el.focus();
    const keyboard = window.mathVirtualKeyboard;
    if (keyboard.visible) keyboard.hide();
    else keyboard.show();
  }

  return (
    <div className="space-y-2">
      {state === "ready" && (
        <div role="toolbar" aria-label="Chèn ký hiệu" className="flex flex-wrap gap-1">
          {TEMPLATES.map((t) => (
            <button key={t.title} type="button" title={t.title} aria-label={t.title} className={`${button} min-w-9 px-2 py-1`} onClick={() => insert(t.latex)}>
              {t.label}
            </button>
          ))}
          <button type="button" className={`${button} px-2 py-1 ml-auto`} onClick={toggleKeyboard} title="Bàn phím ký hiệu (chữ Hy Lạp, toán tử, ...)">
            ⌨ Bàn phím ký hiệu
          </button>
        </div>
      )}
      <div
        ref={host}
        className="formula-mathfield rounded-lg border border-line bg-surface px-3 py-2 focus-within:border-brand focus-within:ring-2 focus-within:ring-primary-container"
        hidden={state !== "ready"}
      />
      {state === "loading" && <p className="text-secondary">Đang mở trình soạn công thức…</p>}
      {state === "failed" && <p className="text-secondary">Không mở được trình soạn trực quan; sửa công thức dạng LaTeX bên dưới.</p>}
      {(showLatex || state === "failed") && (
        <textarea aria-label={`${label} (LaTeX)`} className={`${field} font-mono`} rows={2} value={value} onChange={(e) => onChange(e.target.value)} />
      )}
      {state === "ready" && (
        <button type="button" className="text-[14px] text-secondary underline" onClick={() => setShowLatex(!showLatex)}>
          {showLatex ? "Ẩn dạng LaTeX" : "Sửa dạng LaTeX"}
        </button>
      )}
    </div>
  );
}
