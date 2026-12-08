import type { UserRole } from "../types";
import { AuthError, ROLES, authFetch } from "./auth";

/** Tài khoản do quản trị quản lý - khớp `api/routes/users.py` (_view). */
export interface ManagedUser {
  id: number;
  username: string;
  full_name: string | null;
  role: UserRole;
  is_active: boolean;
  created_at: string | null;
}

export interface NewUser {
  username: string;
  full_name: string;
  password: string;
  role: UserRole;
}

export type UserChange = Partial<{ full_name: string; role: UserRole; is_active: boolean }>;

/** Khớp ràng buộc ở backend (USERNAME_PATTERN, PASSWORD_MIN). */
export const USERNAME_PATTERN = /^[A-Za-z0-9._@-]{2,50}$/;
export const PASSWORD_MIN = 8;

/** Lỗi của ô nhập, hoặc null khi gửi được. */
export function validateNewUser(user: NewUser): string | null {
  if (!USERNAME_PATTERN.test(user.username.trim())) {
    return "Tên đăng nhập 2-50 ký tự, chỉ gồm chữ không dấu, số và . _ @ -";
  }
  if (user.password.length < PASSWORD_MIN) return `Mật khẩu cần ít nhất ${PASSWORD_MIN} ký tự.`;
  return null;
}

const INVALID = "Máy chủ trả dữ liệu tài khoản không hợp lệ. Vui lòng tải lại.";
const isRecord = (value: unknown): value is Record<string, unknown> => value !== null && typeof value === "object" && !Array.isArray(value);

export function isManagedUser(value: unknown): value is ManagedUser {
  return (
    isRecord(value) &&
    Number.isInteger(value.id) &&
    typeof value.username === "string" &&
    (value.full_name === null || typeof value.full_name === "string") &&
    typeof value.role === "string" &&
    (ROLES as readonly string[]).includes(value.role) &&
    typeof value.is_active === "boolean" &&
    (value.created_at === null || typeof value.created_at === "string")
  );
}

function detailOf(data: unknown, status: number): string {
  if (isRecord(data)) {
    if (typeof data.detail === "string") return data.detail;
    // Lỗi kiểm tra dữ liệu của FastAPI (422) là danh sách; ô nhập đã kiểm trước nên hiếm gặp.
    if (Array.isArray(data.detail)) return "Thông tin chưa hợp lệ. Kiểm tra lại tên đăng nhập, mật khẩu và vai trò.";
  }
  return `Yêu cầu thất bại (HTTP ${status}). Vui lòng thử lại.`;
}

async function send(url: string, init: RequestInit = {}): Promise<unknown> {
  const response = await authFetch(url, init);
  const data = response.status === 204 ? null : await response.json().catch(() => null);
  if (response.status === 401) throw new AuthError("Vui lòng đăng nhập để thực hiện thao tác này.", 401);
  if (!response.ok) throw new Error(detailOf(data, response.status));
  return data;
}

const json = (method: string, body: unknown): RequestInit => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export async function listUsers(): Promise<ManagedUser[]> {
  const data = await send("/api/users");
  if (!isRecord(data) || !Array.isArray(data.users) || !data.users.every(isManagedUser)) throw new Error(INVALID);
  return data.users;
}

export async function createUser(user: NewUser): Promise<ManagedUser> {
  const data = await send("/api/users", json("POST", user));
  if (!isManagedUser(data)) throw new Error(INVALID);
  return data;
}

export async function updateUser(id: number, change: UserChange): Promise<ManagedUser> {
  const data = await send(`/api/users/${id}`, json("PATCH", change));
  if (!isManagedUser(data)) throw new Error(INVALID);
  return data;
}

export async function resetPassword(id: number, password: string): Promise<void> {
  await send(`/api/users/${id}/password`, json("POST", { password }));
}
