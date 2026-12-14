import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import KbReviewPanel from "./KbReviewPanel";
import * as api from "../../services/kbApi";

vi.mock("../../services/kbApi");

const FACT: api.KbFact = {
  fact_id: "1061-02",
  procedure: "QTKĐ 1.061",
  param: "Chu kỳ kiểm định",
  condition_text: "",
  value_text: "12 tháng",
  answer_tpl: "Chu kỳ kiểm định là 12 tháng.",
  source_ref: "Mục 7",
  quote: "Chu kỳ kiểm định là 12 tháng",
  status: "draft",
  version: 1,
  review_note: "",
  edited_by: null,
  reviewed_by: null,
  group: null,
  lookup: [],
  problems: [],
  excerpt: "7 Xử lý chung",
};

let host: HTMLDivElement;
let root: Root;

beforeEach(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  host = document.createElement("div");
  document.body.append(host);
  root = createRoot(host);
  vi.mocked(api.getProcedures).mockResolvedValue({
    procedures: [{ procedure: "QTKĐ 1.061", file_stem: "a", counts: { draft: 1, review: 0, approved: 0, returned: 0 }, stale: false }],
    enabled: false,
  });
  vi.mocked(api.getReports).mockResolvedValue([]);
  vi.mocked(api.getAliases).mockResolvedValue([{ id: 7, phrase: "chu kỳ", kind: "fact", target: "1061-02", status: "draft" }]);
  vi.mocked(api.getFacts).mockResolvedValue([FACT]);
});

afterEach(async () => {
  await act(async () => root.unmount());
  host.remove();
  vi.resetAllMocks();
});

const render = () => act(async () => root.render(<KbReviewPanel documents={[]} onClose={() => undefined} />));
const press = (label: string) =>
  act(async () => {
    [...host.querySelectorAll("button")].find((b) => b.textContent === label)?.click();
  });

it("duyệt một dòng theo phiên bản đang xem", async () => {
  await render();
  expect(host.textContent).toContain("Chat chưa dùng bảng");
  expect(host.textContent).toContain("7 Xử lý chung");
  await press("Duyệt");
  expect(api.decideFact).toHaveBeenCalledWith("1061-02", "approve", 1, "");
});

it("không duyệt được dòng còn lỗi kiểm tra", async () => {
  vi.mocked(api.getFacts).mockResolvedValue([{ ...FACT, problems: ["số 18 không có trong nguyên văn"] }]);
  await render();
  const approve = [...host.querySelectorAll("button")].find((b) => b.textContent === "Duyệt");
  expect(approve?.disabled).toBe(true);
});

it("duyệt cách hỏi của dòng", async () => {
  await render();
  await press("Duyệt 1 cách hỏi");
  expect(api.decideAliases).toHaveBeenCalledWith("approve", [7]);
});
