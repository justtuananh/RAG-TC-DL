import { act, createElement } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { AppState, DocItem } from "../types";
import type { Actions } from "./useAppStore";
import { toHistory, useAppStore } from "./useAppStore";

// Store tài liệu: sau khi xoá thành công phải NẠP LẠI danh sách (backend có thể
// khôi phục một tài liệu khác về xử lý), và toast báo lỗi phải mang loại "error".

const mocks = vi.hoisted(() => ({
  fetchDocuments: vi.fn(),
  fetchExamples: vi.fn(),
  pingHealth: vi.fn(),
  deleteDocument: vi.fn(),
  uploadDocument: vi.fn(),
  streamChat: vi.fn(),
  // Mở tài liệu tải Markdown nền: không mock thì jsdom gọi mạng thật (ECONNREFUSED :3000).
  fetchDocumentMarkdown: vi.fn(),
}));

vi.mock("../services/liveApi", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../services/liveApi")>();
  return { ...actual, ...mocks };
});

// Cố định người dùng đã đăng nhập (đủ quyền ghi) để thao tác xoá/upload chạy được.
vi.mock("../services/auth", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../services/auth")>();
  return {
    ...actual,
    fetchMe: async () => ({ user: { id: 1, username: "ktv", full_name: "KTV", role: "admin" as const }, authEnabled: true }),
  };
});

(globalThis as unknown as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

function doc(partial: Partial<DocItem> & Pick<DocItem, "id" | "status">): DocItem {
  return { name: `${partial.id}.docx`, ext: "DOCX", size: "1 MB", pages: 1, date: "01/01/2026", ...partial };
}

let latest!: { state: AppState; actions: Actions };

function Harness() {
  latest = useAppStore();
  return null;
}

const flush = () => new Promise((resolve) => setTimeout(resolve, 0));

describe("useAppStore - tài liệu (live)", () => {
  let container: HTMLDivElement;
  let root: Root;

  beforeEach(async () => {
    container = document.createElement("div");
    document.body.appendChild(container);
    mocks.fetchDocuments.mockReset();
    mocks.fetchExamples.mockReset().mockResolvedValue([]);
    mocks.pingHealth.mockReset().mockResolvedValue(true);
    mocks.deleteDocument.mockReset().mockResolvedValue(undefined);
    mocks.uploadDocument.mockReset();
    mocks.fetchDocumentMarkdown.mockReset().mockResolvedValue("");
    mocks.streamChat.mockReset().mockImplementation(async function* () {
      yield { type: "done", answer: "γ = 0,1 %", sources: [] };
    });
    mocks.fetchDocuments.mockResolvedValue([doc({ id: "d1", status: "ready" })]);

    await act(async () => {
      root = createRoot(container);
      root.render(createElement(Harness));
      await flush();
    });
    await act(flush);
  });

  afterEach(() => {
    act(() => root.unmount());
    container.remove();
  });

  it("xoá xong thì nạp lại danh sách (tài liệu được khôi phục về processing)", async () => {
    expect(latest.state.auth.user).not.toBeNull();
    expect(latest.state.documents.map((d) => d.id)).toEqual(["d1"]);

    // Backend trả về danh sách mới: d1 đã biến mất, d2 được khôi phục về xử lý.
    mocks.fetchDocuments.mockResolvedValue([doc({ id: "d2", status: "processing", progress: 10 })]);

    await act(async () => {
      latest.actions.deleteDoc("d1");
      await flush();
    });
    await act(flush);

    expect(mocks.deleteDocument).toHaveBeenCalledWith("d1");
    // Gọi lại /api/documents (lần mount + lần sau xoá).
    expect(mocks.fetchDocuments.mock.calls.length).toBeGreaterThanOrEqual(2);
    expect(latest.state.documents.map((d) => d.id)).toEqual(["d2"]);
    expect(latest.state.documents[0].status).toBe("processing");
  });

  it("upload thất bại báo toast loại error", async () => {
    const message = "Chỉ hỗ trợ quy trình kiểm định dạng Word (.docx/.doc) và PDF.";
    mocks.uploadDocument.mockRejectedValue(new Error(message));

    await act(async () => {
      latest.actions.uploadDoc(new File(["x"], "bảng.xlsx"));
      await flush();
    });

    expect(latest.state.toast).toEqual({ message, kind: "error" });
  });

  it("mở công thức từ link trong chat: sang Tài liệu, mở đúng tài liệu và công thức", async () => {
    await act(async () => latest.actions.openFormula("d1", "f9"));
    expect(latest.state.tab).toBe("docs");
    expect(latest.state.viewingDoc).toMatchObject({ code: "d1", name: "d1.docx", ext: "DOCX", focusFormula: "f9" });
  });

  it("tài liệu chưa có trong danh sách vẫn mở được theo mã", async () => {
    await act(async () => latest.actions.openFormula("khac", "f1"));
    expect(latest.state.viewingDoc).toMatchObject({ code: "khac", name: "khac", focusFormula: "f1" });
  });

  it("chế độ Tính toán: gửi mode calc, gắn nhãn câu hỏi và lưu theo hội thoại", async () => {
    expect(latest.state.calcMode).toBe(false);
    await act(async () => latest.actions.toggleCalcMode());
    expect(latest.state.calcMode).toBe(true);

    await act(async () => {
      latest.actions.send("δmax = 0,2; δmin = 0,1. Tính γ");
      await flush();
    });

    expect(mocks.streamChat.mock.calls[0][2]).toMatchObject({ mode: "calc" });
    expect(latest.state.messages[0]).toMatchObject({ role: "user", mode: "calc" });
    const conv = latest.state.conversations.find((c) => c.id === latest.state.activeConvId)!;
    expect(conv.calcMode).toBe(true);

    await act(async () => latest.actions.newChat());
    expect(latest.state.calcMode).toBe(false);

    await act(async () => latest.actions.openConv(conv));
    expect(latest.state.calcMode).toBe(true);

    await act(async () => latest.actions.toggleCalcMode());
    expect(latest.state.calcMode).toBe(false);
    expect(latest.state.conversations.find((c) => c.id === conv.id)!.calcMode).toBe(false);
  });

  it("hội thoại cũ chưa có chế độ mở ra là tắt; tạo lại câu trả lời giữ chế độ của câu hỏi", async () => {
    const old = {
      id: "c_old",
      title: "Cũ",
      snippet: "",
      pinned: false,
      createdAt: "2026-01-01",
      updatedAt: "2026-01-01",
      messages: [
        { role: "user" as const, text: "Tính γ", mode: "calc" as const },
        { role: "bot" as const, markdown: "x" },
      ],
      liveSources: [],
      activeCite: "1",
    };
    await act(async () => latest.actions.toggleCalcMode());
    await act(async () => latest.actions.openConv(old));
    expect(latest.state.calcMode).toBe(false);

    await act(async () => {
      latest.actions.regenerate();
      await new Promise((r) => setTimeout(r, 60));
    });
    expect(mocks.streamChat.mock.calls[mocks.streamChat.mock.calls.length - 1][2]).toMatchObject({ mode: "calc" });
  });
});

describe("toHistory: phiếu tính chờ số liệu", () => {
  const pending = { phep: "sai_so", vong: 1 };
  const user = { role: "user" as const, text: "Áp kế chỉ 10,2 bar. Tính sai số" };
  const bot = { role: "bot" as const, markdown: "Còn thiếu giá trị chuẩn.", phieu: pending };

  it("gửi lại phiếu ở lượt trợ lý ngay trước câu mới", () => {
    expect(toHistory([user, bot])).toEqual([
      { role: "user", content: user.text },
      { role: "assistant", content: bot.markdown, phieu: pending },
    ]);
  });

  it("phiếu của lượt cũ hơn không gửi lại", () => {
    const hist = toHistory([user, bot, { role: "user", text: "chuẩn 10 bar" }, { role: "bot", markdown: "Kết quả." }]);
    expect(hist.some((h) => "phieu" in h)).toBe(false);
  });
});
