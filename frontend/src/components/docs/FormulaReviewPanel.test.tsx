import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import FormulaReviewPanel from "./FormulaReviewPanel";
import * as api from "../../services/formulaApi";
import type { FormulaDraft } from "../../services/formulaApi";

vi.mock("../../services/formulaApi");
// Người phê duyệt lấy từ tài khoản đang đăng nhập, không phải ô nhập tay.
// Người phê duyệt lấy từ tài khoản đang đăng nhập, không phải ô nhập tay.
const auth = vi.hoisted(() => ({ role: "admin" }));
vi.mock("../../services/auth", async (importOriginal) => ({
  ...(await importOriginal<typeof import("../../services/auth")>()),
  getToken: () => "token",
  userFromToken: () => ({ id: 7, username: "nguoi_duyet", full_name: null, role: auth.role }),
}));
const sample = (id = "first", status: FormulaDraft["status"] = "pending_review"): FormulaDraft => ({
  id,
  revision: 1,
  status,
  proposal: {
    title: `Formula ${id}`,
    expression: "x*2",
    unit: "m",
    variables: [{ key: "x", label: "Chiều dài", unit: "m" }],
    conditions: [{ key: "valid", label: "Số liệu phù hợp" }],
    test_cases: [{ inputs: { x: { value: "2", unit: "m" } }, expected: "4", unit: "m" }],
  },
  source: { document_id: "test.docx", file: "test.docx", sha256: "hash", fid: id, kind: "equation", section: "1", latex: "y=2x", context: "Example" },
  warnings: [],
  validation_errors: [],
  review: null,
  history: [],
});
let host: HTMLDivElement;
let root: Root;
function button(text: string) {
  const match = [...host.querySelectorAll("button")].find((b) => b.textContent?.includes(text));
  if (!match) throw new Error(`Missing button: ${text}`);
  return match;
}
async function click(element: HTMLElement) {
  await act(async () => {
    element.click();
  });
}
async function input(label: string, value: string) {
  const element = host.querySelector(`[aria-label="${label}"]`) as HTMLInputElement;
  await act(async () => {
    const proto = element.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, "value")!.set!.call(element, value);
    element.dispatchEvent(new Event("input", { bubbles: true }));
  });
}
async function mount(drafts: FormulaDraft[] = [sample()]) {
  vi.mocked(api.listFormulaDrafts).mockResolvedValue({ drafts, units: ["m", "cm"] });
  await act(async () => {
    root.render(<FormulaReviewPanel documentId="test.docx" isDocx />);
  });
}
beforeEach(() => {
  vi.resetAllMocks();
  auth.role = "admin";
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  host = document.createElement("div");
  document.body.append(host);
  root = createRoot(host);
});
afterEach(async () => {
  await act(async () => {
    root.unmount();
  });
  host.remove();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

const field = (label: string) => host.querySelector(`[aria-label="${label}"]`) as HTMLInputElement | null;
const checkbox = (text: string) =>
  [...host.querySelectorAll<HTMLInputElement>('input[type="checkbox"]')].find((e) => e.parentElement?.textContent?.includes(text))!;

describe("Formula review workflow", () => {
  it("opens in read-only view: formula, variables and unit without form fields", async () => {
    await mount([sample("first", "approved")]);
    expect(host.textContent).toContain("Chiều dài");
    expect(host.textContent).toContain("Kết quả: m");
    expect(field("Tên công thức")).toBeNull();
    expect(field("Tính x")).toBeNull();
    await click(button("Chỉnh sửa"));
    expect(field("Tên công thức")?.value).toBe("Formula first");
  });

  it("shortens titles for display only and hides extraction hints once approved", async () => {
    const draft = sample("F001", "approved");
    draft.proposal.title = "[Chờ chuyên gia] F001 — Bù áp suất — QTKĐ 1.160 (áp kế chuẩn hiện số/lò xo)";
    draft.warnings = ["Bản nháp chưa được người dùng phê duyệt."];
    await mount([draft]);
    expect(host.textContent).toContain("Bù áp suất");
    expect(host.textContent).not.toContain("QTKĐ 1.160");
    expect(host.textContent).not.toContain("[Chờ chuyên gia]");
    expect(host.textContent).not.toContain("Bản nháp chưa được người dùng phê duyệt.");
  });

  it("viewers only see approved formulas, with no edit or decision controls", async () => {
    auth.role = "viewer";
    await mount([sample("pending"), sample("done", "approved")]);
    expect(host.textContent).toContain("done");
    expect(host.textContent).not.toContain("pending");
    expect(field("Lọc trạng thái công thức")).toBeNull();
    expect(host.textContent).not.toContain("Chỉnh sửa");
    expect(host.textContent).not.toContain("Tạo bản nháp từ DOCX");
    expect(field("Nhận xét và căn cứ")).toBeNull();
  });

  it("requires explicit confirmation to approve, note optional, as the signed-in reviewer", async () => {
    const draft = sample();
    vi.mocked(api.decideFormulaDraft).mockResolvedValue({ ...draft, revision: 2, status: "approved" });
    await mount([draft]);
    expect(host.textContent).toContain("Ghi nhận với tài khoản: nguoi_duyet");
    expect(button("Duyệt").disabled).toBe(true);
    expect(host.textContent).not.toContain("Tính thử");
    await click(checkbox("Tôi đã đối chiếu"));
    expect(button("Duyệt").disabled).toBe(false);
    await click(button("Duyệt"));
    expect(api.decideFormulaDraft).toHaveBeenCalledWith(draft, "approve", "nguoi_duyet", "", true);
    expect(host.textContent).toContain("Tính thử");
  });

  it("blocks approval while validation errors remain", async () => {
    const draft = { ...sample(), validation_errors: ["Cần ít nhất một ca đối chứng."] };
    await mount([draft]);
    expect(host.textContent).toContain("Cần bổ sung trước khi duyệt");
    await click(checkbox("Tôi đã đối chiếu"));
    expect(button("Duyệt").disabled).toBe(true);
  });

  it("rejects only with a reason, without enabling calculation", async () => {
    const draft = sample();
    vi.mocked(api.decideFormulaDraft).mockResolvedValue({ ...draft, revision: 2, status: "rejected" });
    await mount([draft]);
    expect(button("Từ chối").disabled).toBe(true);
    await input("Nhận xét và căn cứ", "Thiếu điều kiện nguồn");
    await click(button("Từ chối"));
    expect(api.decideFormulaDraft).toHaveBeenCalledWith(draft, "reject", "nguoi_duyet", "Thiếu điều kiện nguồn", false);
    expect(host.textContent).toContain("Đã từ chối");
    expect(host.textContent).not.toContain("Tính thử");
  });

  it("saving changes to an approved definition returns to review", async () => {
    const draft = sample("first", "approved");
    await mount([draft]);
    vi.mocked(api.saveFormulaDraft).mockImplementation(async (_, proposal) => ({ ...draft, proposal, revision: 2, status: "pending_review" }));
    await click(button("Chỉnh sửa"));
    await input("Tên công thức", "Cần duyệt lại");
    expect(host.textContent).toContain("Lưu sẽ thu hồi duyệt");
    await click(button("Lưu thay đổi"));
    expect(field("Tên công thức")).toBeNull();
    expect(host.textContent).toContain("Cần duyệt lại");
    expect(host.textContent).toContain("phiên bản 2");
    expect(button("Duyệt").disabled).toBe(true);
    expect(host.textContent).not.toContain("Tính thử");
  });

  it("keeps unsaved edits if switching, cancelling or refresh is declined", async () => {
    await mount([sample(), sample("second")]);
    const confirm = vi.fn().mockReturnValue(false);
    vi.stubGlobal("confirm", confirm);
    await click(button("Chỉnh sửa"));
    await input("Tên công thức", "Chỉnh sửa chưa lưu");
    await click(button("second"));
    await click(button("Hủy"));
    expect(field("Tên công thức")?.value).toBe("Chỉnh sửa chưa lưu");
    await click(button("Tải lại danh sách"));
    expect(api.listFormulaDrafts).toHaveBeenCalledTimes(1);
    expect(confirm).toHaveBeenCalledTimes(3);
    confirm.mockReturnValue(true);
    await click(button("Tải lại danh sách"));
    expect(field("Tên công thức")).toBeNull();
    expect(host.textContent).toContain("Formula first");
  });

  it("retains edits and shows version conflicts without approving", async () => {
    await mount();
    vi.mocked(api.saveFormulaDraft).mockRejectedValue(new Error("Phiên bản đã thay đổi"));
    await click(button("Chỉnh sửa"));
    await input("Tên công thức", "Bản của tôi");
    await click(button("Lưu thay đổi"));
    expect(host.querySelector('[role="alert"]')?.textContent).toContain("Phiên bản đã thay đổi");
    expect(field("Tên công thức")?.value).toBe("Bản của tôi");
    expect(api.decideFormulaDraft).not.toHaveBeenCalled();
  });

  it("calculates an approved version with inputs, units and conditions; clears obsolete results", async () => {
    const draft = sample("first", "approved");
    await mount([draft]);
    vi.mocked(api.calculateFormula).mockResolvedValue({ value: "6", unit: "m", source: "test.docx", source_hash: "hash", approved_by: "Reviewer" });
    await click(button("Tính thử"));
    expect(button("Tính kết quả").disabled).toBe(true);
    await input("Tính x", "3");
    expect(button("Tính kết quả").disabled).toBe(true);
    const condition = [...host.querySelectorAll('input[type="checkbox"]')].find((e) => e.parentElement?.textContent === "Số liệu phù hợp")!;
    await click(condition as HTMLElement);
    await click(button("Tính kết quả"));
    expect(api.calculateFormula).toHaveBeenCalledWith(draft, { x: { value: "3", unit: "m" } }, { valid: true });
    expect(host.textContent).toContain("6 m - test.docx - người duyệt: Reviewer");
    await input("Tính x", "4");
    expect(host.textContent).not.toContain("6 m - test.docx");
  });

  it("renames a variable in test case inputs so saved cases remain editable", async () => {
    await mount();
    vi.mocked(api.saveFormulaDraft).mockResolvedValue({ ...sample(), revision: 2 });
    await click(button("Chỉnh sửa"));
    await input("Tên biến 1", "length");
    await click(button("Lưu thay đổi"));
    const proposal = vi.mocked(api.saveFormulaDraft).mock.calls[0][1];
    expect(proposal.test_cases[0].inputs).toEqual({ length: { value: "2", unit: "m" } });
  });

  it("shows the missing test case as step 5 of the checklist, outside the advanced section", async () => {
    const draft = sample();
    draft.proposal.test_cases = [];
    await mount([draft]);
    await click(button("Chỉnh sửa"));
    expect(host.textContent).toContain("○ Bước 5. Một ca kiểm tra");
    expect(button("+ Nhập ca kiểm tra")).toBeTruthy();
    expect(host.querySelector("details[open]")).toBeNull();
  });

  it("disables stale definitions and reports loading failures", async () => {
    await mount([sample("old", "stale")]);
    await act(async () => {
      const select = field("Lọc trạng thái công thức") as unknown as HTMLSelectElement;
      Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value")!.set!.call(select, "stale");
      select.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await click(button("old"));
    expect(host.textContent).toContain("không còn dùng được");
    expect(host.textContent).not.toContain("Chỉnh sửa");
    expect(host.textContent).not.toContain("Tính thử");
    vi.mocked(api.listFormulaDrafts).mockRejectedValue(new Error("Mất kết nối máy chủ"));
    await click(button("Tải lại danh sách"));
    expect(host.querySelector('[role="alert"]')?.textContent).toContain("Mất kết nối máy chủ");
  });
});

it("handles constructor variables and conditions without inherited values", async () => {
  const draft = sample("prototype", "approved");
  draft.proposal.variables.push({ key: "constructor", label: "Second", unit: "m" });
  draft.proposal.conditions.push({ key: "constructor", label: "Explicit second condition" });
  await mount([draft]);
  await click(button("Tính thử"));
  const checks = [...host.querySelectorAll<HTMLInputElement>('input[type="checkbox"]')].filter((c) =>
    ["Số liệu phù hợp", "Explicit second condition"].includes(c.parentElement?.textContent ?? ""),
  );
  expect(checks).toHaveLength(2);
  expect(checks.every((c) => !c.checked)).toBe(true);
  await input("Tính x", "3");
  for (const c of checks) await click(c);
  expect(button("Tính kết quả").disabled).toBe(true);
  await input("Tính constructor", "4");
  expect(button("Tính kết quả").disabled).toBe(false);
  vi.mocked(api.calculateFormula).mockResolvedValue({ value: "7", unit: "m", source: "test.docx", source_hash: "hash", approved_by: "Reviewer" });
  await click(button("Tính kết quả"));
  expect(api.calculateFormula).toHaveBeenCalledWith(
    draft,
    { x: { value: "3", unit: "m" }, constructor: { value: "4", unit: "m" } },
    { valid: true, constructor: true },
  );
});

describe("Opening a formula from a chat link", () => {
  async function mountFocused(drafts: FormulaDraft[], focusId: string) {
    vi.mocked(api.listFormulaDrafts).mockResolvedValue({ drafts, units: ["m"] });
    await act(async () => {
      root.render(<FormulaReviewPanel documentId="test.docx" isDocx focusId={focusId} />);
    });
  }

  it("opens the linked draft even when it is not first in the list", async () => {
    await mountFocused([sample("first"), sample("linked")], "linked");
    const open = host.querySelector('[aria-expanded="true"]');
    expect(open?.textContent).toContain("linked");
    expect(host.querySelectorAll('[aria-expanded="true"]')).toHaveLength(1);
    expect(button("Chỉnh sửa")).toBeTruthy();
  });

  it("switches the filter to the linked draft's status", async () => {
    await mountFocused([sample("first"), sample("done", "approved")], "done");
    expect((host.querySelector('[aria-label="Lọc trạng thái công thức"]') as HTMLSelectElement).value).toBe("approved");
    expect(host.querySelector('[aria-expanded="true"]')?.textContent).toContain("done");
  });

  it("says so when the linked draft no longer exists", async () => {
    await mountFocused([sample("first")], "gone");
    expect(host.textContent).toContain("Không tìm thấy công thức được liên kết");
  });
});

it("shows a note instead of an empty bullet when no condition has text", async () => {
  const draft = sample("first");
  draft.proposal.conditions = [{ key: "applicability", label: "" }];
  await mount([draft]);
  expect(host.textContent).toContain("Chưa nêu điều kiện áp dụng.");
  expect(host.textContent).not.toContain("Điều kiện áp dụng:");
});
