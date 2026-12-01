import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import GuideTab from "./GuideTab";
import { PARTS } from "./guideParts";
import type { AppState } from "../../types";
import type { Actions } from "../../store/useAppStore";

let root: Root;
let host: HTMLDivElement;
const actions = { go: vi.fn(), askSample: vi.fn(), toggleFaq: vi.fn() } as unknown as Actions;
const state = { examples: ["Chu kỳ kiểm định áp kế?"], faqOpen: 0 } as unknown as AppState;

const nav = () => host.querySelector('nav[aria-label="Các phần hướng dẫn"]')!;
const article = () => host.querySelector("article")!;
const navButton = (title: string) => Array.from(nav().querySelectorAll("button")).find((b) => b.textContent?.includes(title))!;

function render() {
  act(() => root.render(<GuideTab state={state} actions={actions} />));
}

beforeEach(() => {
  vi.clearAllMocks();
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  window.history.replaceState(null, "", "/");
  host = document.createElement("div");
  document.body.appendChild(host);
  root = createRoot(host);
});

afterEach(() => {
  act(() => root.unmount());
  host.remove();
});

describe("GuideTab", () => {
  it("lists every part in the navigation and opens the first one", () => {
    render();
    expect(nav().querySelectorAll("button")).toHaveLength(PARTS.length);
    expect(article().getAttribute("aria-label")).toBe("Bắt đầu");
    expect(navButton("Bắt đầu").getAttribute("aria-current")).toBe("page");
  });

  it("switches part from the navigation and records it in the address", () => {
    render();
    act(() => navButton("Công thức và phê duyệt").click());
    expect(article().getAttribute("aria-label")).toBe("Công thức và phê duyệt");
    expect(article().textContent).toContain("5 bước");
    expect(window.location.hash).toBe("#huong-dan/cong-thuc");
  });

  it("opens the part named in the address (link from another screen)", () => {
    window.history.replaceState(null, "", "/#huong-dan/tinh-toan");
    render();
    expect(article().getAttribute("aria-label")).toBe("Tính toán");
  });

  it("follows hash changes while open and ignores unknown parts", () => {
    render();
    act(() => {
      window.history.replaceState(null, "", "/#huong-dan/tai-lieu");
      window.dispatchEvent(new HashChangeEvent("hashchange"));
    });
    expect(article().getAttribute("aria-label")).toBe("Nạp và quản lý tài liệu");
    act(() => {
      window.history.replaceState(null, "", "/#huong-dan/khong-co");
      window.dispatchEvent(new HashChangeEvent("hashchange"));
    });
    expect(article().getAttribute("aria-label")).toBe("Bắt đầu");
  });

  it("asks a sample question from the chat part", () => {
    render();
    act(() => navButton("Hỏi đáp với chatbot").click());
    const sample = Array.from(article().querySelectorAll("button")).find((b) => b.textContent?.includes("Chu kỳ kiểm định áp kế?"))!;
    act(() => sample.click());
    expect(actions.askSample).toHaveBeenCalledWith("Chu kỳ kiểm định áp kế?");
  });

  it("moves to the next part from the footer", () => {
    render();
    const next = Array.from(article().querySelectorAll("footer button")).find((b) => b.textContent?.includes("Tiếp:"))!;
    act(() => (next as HTMLButtonElement).click());
    expect(article().getAttribute("aria-label")).toBe("Hỏi đáp với chatbot");
  });
});
