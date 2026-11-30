import { describe, expect, it } from "vitest";
import { exprToLatex, leftSide } from "./expr";

describe("exprToLatex", () => {
  it("đổi biểu thức của bộ tính sang công thức dễ đọc", () => {
    expect(exprToLatex("mean(t)")).toBe("\\operatorname{trung\\ bình}\\left(t\\right)");
    expect(exprToLatex("rho*g*h")).toBe("\\rho \\cdot g \\cdot h");
    expect(exprToLatex("t_k_tb-t_ref")).toBe("\\overline{t_{k}} - t_{ref}");
    expect(exprToLatex("(a)/(2*sqrt(3))")).toBe("\\frac{a}{2 \\cdot \\sqrt{3}}");
    expect(exprToLatex("abs(p-p_c)")).toBe("\\left|p - p_{c}\\right|");
    expect(exprToLatex("r_0*(1+a*t+b*t**(2))")).toContain("t^{2}");
    expect(exprToLatex("0.5*x")).toBe("0{,}5 \\cdot x");
  });
  it("không đọc được thì trả rỗng", () => {
    for (const bad of ["", "eval(x)", "a +", "A*b", "x y"]) expect(exprToLatex(bad)).toBe("");
  });
});

describe("leftSide", () => {
  it("lấy vế trái, bỏ qua dấu = trong chỉ số của tổng", () => {
    expect(leftSide("\\overline{t}_{k} = \\frac{\\sum_{i=1}^{5}t_{i}}{5}")).toBe("\\overline{t}_{k}");
    expect(leftSide("\\overline{t_{k}}-t_{ref}")).toBe("");
  });
});
