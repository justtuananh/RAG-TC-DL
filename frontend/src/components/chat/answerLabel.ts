import type { Message } from "../../types";
import { COLOR } from "../../theme";

type Tone = { color: string; background: string; borderColor: string };
const GREEN: Tone = { color: COLOR.success, background: COLOR.successBg, borderColor: COLOR.successBorder };
const AMBER: Tone = { color: COLOR.warning, background: COLOR.warningBg, borderColor: COLOR.warningBorder };

/** Nhãn cho biết câu trả lời đến từ đâu; câu từ chối, lỗi hay hội thoại cũ thì không có. */
export function answerLabel(message: Message): { text: string; tone: Tone } | null {
  const { route = "", family } = message;
  if (route === "kb") {
    return message.approved ? { text: "Tra bảng đã duyệt", tone: GREEN } : { text: "Tra bảng (bản nháp, chưa duyệt)", tone: AMBER };
  }
  if (route === "approved_formula") return { text: "Công thức đã duyệt", tone: GREEN };
  if (route === "rag.llm") return { text: "AI tổng hợp, cần đối chiếu", tone: AMBER };
  const verbatim =
    family === "trich_nguyen_van" || family === "danh_muc" || route === "rag.table_cell" || route === "rag.extractive" || route === "rag.reference";
  return verbatim ? { text: "Trích nguyên văn tài liệu", tone: GREEN } : null;
}
