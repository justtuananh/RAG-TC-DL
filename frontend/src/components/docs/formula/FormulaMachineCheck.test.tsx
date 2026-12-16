import { renderToStaticMarkup } from "react-dom/server";
import { expect, it } from "vitest";
import type { FormulaDraft } from "../../../services/formulaApi";
import FormulaMachineCheck from "./FormulaMachineCheck";

const draft = (extra: Partial<FormulaDraft>) => extra as FormulaDraft;
const mc = (passed: boolean) => ({
  passed,
  at: "t",
  checker_version: "mc-1",
  results: [
    { check: "M1", ok: true, note: "" },
    { check: "M4", ok: passed, note: passed ? "" : "hệ số thang lệch 0.001 lần" },
    { check: "M5", ok: null, note: "Không có ví dụ số để chạy lại." },
  ],
});

it("đạt vẫn ghi là chưa duyệt, trượt nêu lý do", () => {
  expect(renderToStaticMarkup(<FormulaMachineCheck draft={draft({ machine_check: mc(true), machine_check_valid: true })} />)).toContain("vẫn chưa được duyệt");
  const failed = renderToStaticMarkup(<FormulaMachineCheck draft={draft({ machine_check: mc(false), machine_check_valid: true })} />);
  expect(failed).toContain("Trượt kiểm máy");
  expect(failed).toContain("hệ số thang lệch");
});

it("kết quả cũ báo cần kiểm lại; chưa kiểm thì không hiện", () => {
  expect(renderToStaticMarkup(<FormulaMachineCheck draft={draft({ machine_check: mc(true), machine_check_valid: false })} />)).toContain("cần kiểm lại");
  expect(renderToStaticMarkup(<FormulaMachineCheck draft={draft({})} />)).toBe("");
});
