import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { Actions } from "../../store/useAppStore";
import type { Message } from "../../types";
import { answerLabel } from "./answerLabel";
import MessageBubble from "./MessageBubble";

const actions = new Proxy({}, { get: () => () => undefined }) as unknown as Actions;
const bot = (extra: Partial<Message>): Message => ({ role: "bot", markdown: "Trả lời.", ...extra });
const render = (message: Message) => renderToStaticMarkup(<MessageBubble message={message} index={1} isLast proc={false} actions={actions} />);

describe("nhãn câu trả lời", () => {
  it.each([
    [{ route: "kb", approved: true }, "Tra bảng đã duyệt"],
    [{ route: "kb", approved: false }, "Tra bảng (bản nháp, chưa duyệt)"],
    [{ route: "approved_formula" }, "Công thức đã duyệt"],
    [{ route: "rag.llm", family: "rag" }, "AI tổng hợp, cần đối chiếu"],
    [{ route: "doc_sections", family: "trich_nguyen_van" }, "Trích nguyên văn tài liệu"],
  ])("%o", (extra, text) => {
    expect(answerLabel(bot(extra))?.text).toBe(text);
  });

  it("câu từ chối không có nhãn", () => {
    expect(answerLabel(bot({ route: "calculation_guide", family: "tu_choi" }))).toBeNull();
  });

  it("chỉ câu có mã câu hỏi mới có nút Báo sai", () => {
    expect(render(bot({ requestId: "abc" }))).toContain("Báo sai");
    expect(render(bot({}))).not.toContain("Báo sai");
  });
});
