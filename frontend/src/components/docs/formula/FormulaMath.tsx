import katex from "katex";
import { useMemo } from "react";

/**
 * Công thức LaTeX dựng bằng KaTeX (không qua Markdown): nhẹ để hiện trên từng dòng danh sách.
 * KaTeX không chạy lệnh tuỳ ý (trust mặc định tắt), nên chèn HTML của nó là an toàn.
 */
export default function FormulaMath({ latex, display = false, className = "" }: { latex: string; display?: boolean; className?: string }) {
  const html = useMemo(() => {
    try {
      return katex.renderToString(latex, { displayMode: display, throwOnError: false, strict: "ignore" });
    } catch {
      return "";
    }
  }, [latex, display]);
  if (!html) return <code className={className}>{latex}</code>;
  return <span className={className} dangerouslySetInnerHTML={{ __html: html }} />;
}
