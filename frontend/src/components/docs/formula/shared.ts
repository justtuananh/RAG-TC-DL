import type { FormulaDraft } from "../../../services/formulaApi";
import type { UserRole } from "../../../types";
import { COLOR } from "../../../theme";

export const field =
  "block min-w-0 w-full mt-1 border border-line rounded-lg px-3 py-2 text-[15px] font-sans font-normal text-on-surface bg-surface outline-none transition-colors placeholder:text-icon-muted focus:border-brand focus:ring-2 focus:ring-primary-container disabled:bg-surface-container-low disabled:text-icon-muted";
export const buttonBase =
  "items-center justify-center gap-2 min-h-9 border rounded-lg px-3 py-2 font-sans text-[14.5px] font-semibold transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand disabled:opacity-40 disabled:cursor-not-allowed";
export const button = `${buttonBase} inline-flex border-line text-secondary bg-surface hover:border-brand hover:text-brand hover:bg-primary-container`;
export const primaryButton = `${buttonBase} inline-flex border-brand bg-brand text-on-primary hover:bg-brand-dark hover:border-brand-dark`;
export const card = "min-w-0 border border-line bg-surface rounded-[14px] p-4";
export const notice = "border rounded-[10px] px-3 py-2.5 text-[14.5px] leading-relaxed";

export const tone = {
  pending_review: { color: COLOR.warning, background: COLOR.warningBg, borderColor: COLOR.warningBorder },
  approved: { color: COLOR.success, background: COLOR.successBg, borderColor: COLOR.successBorder },
  rejected: { color: COLOR.danger, background: COLOR.dangerBg, borderColor: COLOR.dangerBorder },
  stale: { color: COLOR.neutral, background: COLOR.neutralBg, borderColor: COLOR.neutralBorder },
};
export const labels: Record<FormulaDraft["status"], string> = {
  pending_review: "Chờ duyệt",
  approved: "Đã duyệt",
  rejected: "Đã từ chối / bỏ qua",
  stale: "Nguồn hết hiệu lực",
};

/** Công thức chỉ là ký hiệu nhắc lại (không có "="): thường không cần tính, bỏ qua được. */
export const symbolOnly = (d: FormulaDraft) => !(d.proposal.latex ?? d.source.latex).includes("=");
export const dismissed = (d: FormulaDraft) => d.status === "rejected" && d.review?.decision === "dismiss";

export const clone = <T>(value: T): T => JSON.parse(JSON.stringify(value)) as T;

/**
 * Tên hiển thị gọn: bỏ tiền tố trạng thái kiểu "[Chờ chuyên gia]", mã công thức lặp lại ở đầu
 * và đuôi tên tài liệu " — QTKĐ 1.160 (…)". Chỉ đổi cách hiển thị; dữ liệu lưu giữ nguyên.
 * Không khớp mẫu thì trả nguyên tên để không cắt sai.
 */
export function shortTitle(title: string, fid: string): string {
  let text = title.trim().replace(/^\[[^\]]*\]\s*/, "");
  if (fid && text.startsWith(fid)) text = text.slice(fid.length).replace(/^\s*[—–-]\s*/, "");
  text = text.replace(/\s+[—–]\s+(QT[A-ZĐ]*|DPI)\s*[\d.]+.*$/u, "");
  return text.trim() || title.trim() || fid;
}

export type FormulaPermissions = { edit: boolean; approve: boolean };
// Khớp ma trận quyền backend (formula_registry/api.py): sửa = Kỹ thuật viên/Quản trị, duyệt = Người duyệt/Quản trị.
export function permissionsFor(role: UserRole | null | undefined): FormulaPermissions {
  return {
    edit: role === "technician" || role === "admin",
    approve: role === "approver" || role === "admin",
  };
}
