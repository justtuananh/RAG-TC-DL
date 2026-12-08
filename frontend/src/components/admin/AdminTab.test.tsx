import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import AdminTab from "./AdminTab";

const USERS = [
  { id: 1, username: "admin", full_name: "Quản trị", role: "admin", is_active: true, created_at: null },
  { id: 2, username: "xem", full_name: null, role: "viewer", is_active: true, created_at: null },
];

let root: Root;
let host: HTMLDivElement;
let fetcher: ReturnType<typeof vi.fn>;

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

beforeEach(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  fetcher = vi.fn(async (url: string, init?: RequestInit) => {
    if (url === "/api/users" && init?.method === "POST") {
      const body = JSON.parse(String(init.body));
      return json({ id: 3, username: body.username, full_name: body.full_name || null, role: body.role, is_active: true, created_at: null }, 201);
    }
    if (url === "/api/users/2" && init?.method === "PATCH") return json({ ...USERS[1], ...JSON.parse(String(init.body)) });
    return json({ users: USERS });
  });
  vi.stubGlobal("fetch", fetcher);
  host = document.createElement("div");
  document.body.append(host);
  root = createRoot(host);
});

afterEach(async () => {
  await act(async () => root.unmount());
  host.remove();
  vi.unstubAllGlobals();
});

async function mount() {
  await act(async () => root.render(<AdminTab currentUserId={1} />));
}

const select = (label: string) => host.querySelector(`select[aria-label="${label}"]`) as HTMLSelectElement;
const button = (text: string) => [...host.querySelectorAll("button")].find((b) => b.textContent?.trim() === text) as HTMLButtonElement;
const createForm = () => host.querySelector('form[aria-label="Tạo tài khoản"]') as HTMLFormElement;

async function type(input: HTMLInputElement | HTMLSelectElement, value: string) {
  const proto = input instanceof HTMLSelectElement ? HTMLSelectElement.prototype : HTMLInputElement.prototype;
  await act(async () => {
    Object.getOwnPropertyDescriptor(proto, "value")!.set!.call(input, value);
    input.dispatchEvent(new Event(input instanceof HTMLSelectElement ? "change" : "input", { bubbles: true }));
  });
}

it("offers only the two roles and protects the signed-in admin", async () => {
  await mount();
  expect(host.textContent).toContain("Danh sách tài khoản(2)");
  const own = select("Vai trò của admin");
  expect([...own.options].map((o) => o.textContent)).toEqual(["Người xem", "Quản trị"]);
  expect(own.disabled).toBe(true);
  expect(select("Vai trò của xem").disabled).toBe(false);
});

it("creates an account with the chosen role", async () => {
  await mount();
  const [username, , password] = [...createForm().querySelectorAll("input")];
  await type(username, "moi");
  await type(password, "mat-khau-1");
  await type(createForm().querySelector("select")!, "admin");
  await act(async () => button("Tạo tài khoản").click());

  const [, init] = fetcher.mock.calls.find(([url, i]) => url === "/api/users" && i?.method === "POST")!;
  expect(JSON.parse(String(init.body))).toEqual({ username: "moi", full_name: "", password: "mat-khau-1", role: "admin" });
  expect(host.textContent).toContain("Đã tạo tài khoản moi (Quản trị).");
  expect(host.textContent).toContain("Danh sách tài khoản(3)");
});

it("rejects a short password before calling the server", async () => {
  await mount();
  const [username, , password] = [...createForm().querySelectorAll("input")];
  await type(username, "moi");
  await type(password, "123");
  await act(async () => button("Tạo tài khoản").click());
  expect(host.textContent).toContain("Mật khẩu cần ít nhất 8 ký tự.");
  expect(fetcher.mock.calls.some(([, i]) => i?.method === "POST")).toBe(false);
});

it("promotes a viewer to admin", async () => {
  await mount();
  await type(select("Vai trò của xem"), "admin");
  const [url, init] = fetcher.mock.calls[fetcher.mock.calls.length - 1];
  expect(url).toBe("/api/users/2");
  expect(JSON.parse(String(init.body))).toEqual({ role: "admin" });
  expect(host.textContent).toContain("xem giờ là Quản trị.");
});
