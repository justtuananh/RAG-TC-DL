import { describe, expect, it } from "vitest";
import { formulaLinkTarget } from "./formulaLink";

describe("formulaLinkTarget", () => {
  it("reads the document and formula ids of a chat link", () => {
    expect(formulaLinkTarget("#cong-thuc/QTHC_1.025%20%28b%E1%BA%A3n%202%29/abc123")).toEqual({
      documentId: "QTHC_1.025 (bản 2)",
      formulaId: "abc123",
    });
  });

  it("ignores other hashes and malformed links", () => {
    expect(formulaLinkTarget("#huong-dan/cong-thuc")).toBeNull();
    expect(formulaLinkTarget("#cong-thuc/only-one")).toBeNull();
    expect(formulaLinkTarget("#cong-thuc/a/b/c")).toBeNull();
    expect(formulaLinkTarget("#cong-thuc/%E0%A4%A/x")).toBeNull();
  });
});
