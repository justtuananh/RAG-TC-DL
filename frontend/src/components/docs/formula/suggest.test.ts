import { describe, expect, it } from "vitest";
import type { FormulaProposal } from "../../../services/formulaApi";
import { applySuggestion, keyToLatex, missingFields } from "./suggest";

const base: FormulaProposal = { title: "F001 — 5.3", expression: "", unit: "", variables: [], conditions: [], test_cases: [] };
const s = {
  title: "Giá trị trung bình",
  expression: "mean(t)",
  unit: "°C",
  variables: [{ key: "t", label: "Số đọc lần đo thứ i", unit: "°C", kind: "series" as const, min_items: 5, max_items: 100 }],
  missing: [],
  notes: [],
};

describe("applySuggestion", () => {
  it("điền biểu thức, biến, đơn vị và tên từ nhận diện", () => {
    const p = applySuggestion(base, s, { keepExpression: false, autoTitle: true, fid: "F001" });
    expect(p.expression).toBe("mean(t)");
    expect(p.unit).toBe("°C");
    expect(p.title).toBe("F001 — Giá trị trung bình");
    expect(p.variables[0]).toMatchObject({ key: "t", kind: "series", min_items: 5 });
    expect(missingFields(p)).toEqual([]);
  });
  it("giữ ý nghĩa/đơn vị người dùng đã nhập và biểu thức người dùng tự sửa", () => {
    const old = { ...base, expression: "t*2", unit: "m", variables: [{ key: "t", label: "Nhập tay", unit: "" }] };
    const p = applySuggestion(old, s, { keepExpression: true, autoTitle: false, fid: "F001" });
    expect(p.expression).toBe("t*2");
    expect(p.unit).toBe("m");
    expect(p.title).toBe("F001 — 5.3");
    const q = applySuggestion(old, s, { keepExpression: false, autoTitle: false, fid: "F001" });
    expect(q.variables[0]).toMatchObject({ key: "t", label: "Nhập tay", unit: "°C" });
  });
  it("liệt kê chỗ còn thiếu", () => {
    expect(missingFields({ ...base, variables: [{ key: "h", label: "", unit: "m" }] })).toEqual(["Biểu thức tính", "Đơn vị kết quả", "Ý nghĩa của h"]);
  });
});

describe("keyToLatex", () => {
  it("dựng lại ký hiệu từ tên biến", () => {
    expect(keyToLatex("t_k_tb")).toBe("\\overline{t_{k}}");
    expect(keyToLatex("delta_t_k")).toBe("\\Delta t_{k}");
    expect(keyToLatex("rho")).toBe("\\rho");
    expect(keyToLatex("h_ref")).toBe("h_{ref}");
    expect(keyToLatex("Sai")).toBe("");
  });
});
