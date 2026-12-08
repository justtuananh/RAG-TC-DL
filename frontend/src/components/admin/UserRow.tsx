import { useState, type FormEvent } from "react";
import type { UserRole } from "../../types";
import { ROLE_LABEL, ROLES } from "../../services/auth";
import { PASSWORD_MIN, type ManagedUser, type UserChange } from "../../services/userApi";
import { IcLock, IcPencil } from "../common/icons";
import { dangerButton, ghostButton, input, primaryButton } from "./ui";

interface Props {
  user: ManagedUser;
  /** Tài khoản đang đăng nhập: không tự hạ quyền hay tự khoá (backend cũng chặn). */
  isSelf: boolean;
  onUpdate: (id: number, change: UserChange) => Promise<boolean>;
  onResetPassword: (id: number, password: string) => Promise<boolean>;
}

function NameCell({ user, onSave }: { user: ManagedUser; onSave: (name: string) => Promise<boolean> }) {
  const [draft, setDraft] = useState<string | null>(null);
  if (draft === null) {
    return (
      <div className="flex max-w-[170px] items-center gap-1.5">
        <span title={user.full_name ?? undefined} className={`truncate ${user.full_name ? "text-on-surface" : "italic text-outline"}`}>
          {user.full_name || "Chưa có họ tên"}
        </span>
        <button
          onClick={() => setDraft(user.full_name ?? "")}
          aria-label={`Sửa họ tên ${user.username}`}
          title="Sửa họ tên"
          className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md text-icon-muted hover:bg-surface-container-low hover:text-brand"
        >
          <IcPencil size={13} />
        </button>
      </div>
    );
  }
  const save = async (e: FormEvent) => {
    e.preventDefault();
    if (await onSave(draft.trim())) setDraft(null);
  };
  return (
    <form onSubmit={save} className="flex items-center gap-1.5">
      <input
        autoFocus
        aria-label="Họ tên"
        className={`${input} h-9`}
        value={draft}
        maxLength={255}
        onChange={(e) => setDraft(e.target.value)}
        onKeyDown={(e) => e.key === "Escape" && setDraft(null)}
      />
      <button type="submit" className={primaryButton}>
        Lưu
      </button>
      <button type="button" className={ghostButton} onClick={() => setDraft(null)}>
        Huỷ
      </button>
    </form>
  );
}

function PasswordForm({ onSave, onCancel }: { onSave: (password: string) => Promise<boolean>; onCancel: () => void }) {
  const [password, setPassword] = useState("");
  const short = password.length < PASSWORD_MIN;
  const save = async (e: FormEvent) => {
    e.preventDefault();
    if (!short && (await onSave(password))) onCancel();
  };
  return (
    <form onSubmit={save} className="flex flex-wrap items-center gap-2">
      <input
        autoFocus
        type="password"
        aria-label="Mật khẩu mới"
        autoComplete="new-password"
        placeholder={`Mật khẩu mới, ít nhất ${PASSWORD_MIN} ký tự`}
        className={`${input} h-9 max-w-[300px]`}
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        onKeyDown={(e) => e.key === "Escape" && onCancel()}
      />
      <button type="submit" className={primaryButton} disabled={short}>
        Đặt mật khẩu
      </button>
      <button type="button" className={ghostButton} onClick={onCancel}>
        Huỷ
      </button>
      <span className="text-[13.5px] text-secondary">Báo mật khẩu mới cho người dùng; họ đăng nhập lại bằng mật khẩu này.</span>
    </form>
  );
}

export default function UserRow({ user, isSelf, onUpdate, onResetPassword }: Props) {
  const [resetting, setResetting] = useState(false);
  const selfNote = "Không thể đổi với tài khoản đang đăng nhập.";
  return (
    <>
      <tr className={`align-middle ${user.is_active ? "" : "bg-surface-container-low"}`}>
        <td className="px-3 py-2.5">
          <div className="whitespace-nowrap font-semibold text-on-surface">
            {user.username}
            {isSelf && <span className="ml-1.5 text-[13px] font-normal text-secondary">(bạn)</span>}
          </div>
        </td>
        <td className="px-3 py-2.5">
          <NameCell user={user} onSave={(full_name) => onUpdate(user.id, { full_name })} />
        </td>
        <td className="px-3 py-2.5">
          <select
            aria-label={`Vai trò của ${user.username}`}
            className={`${input} h-9 w-auto min-w-[120px]`}
            value={user.role}
            disabled={isSelf}
            title={isSelf ? selfNote : undefined}
            onChange={(e) => onUpdate(user.id, { role: e.target.value as UserRole })}
          >
            {ROLES.map((role) => (
              <option key={role} value={role}>
                {ROLE_LABEL[role]}
              </option>
            ))}
          </select>
        </td>
        <td className="px-3 py-2.5">
          {user.is_active ? (
            <span className="inline-flex items-center whitespace-nowrap rounded-full bg-primary-container px-2.5 py-0.5 text-[13.5px] font-semibold text-on-primary-container">
              Đang dùng
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 whitespace-nowrap rounded-full bg-error-container px-2.5 py-0.5 text-[13.5px] font-semibold text-error">
              <IcLock size={12} /> Đã khoá
            </span>
          )}
        </td>
        <td className="px-3 py-2.5">
          <div className="flex justify-end gap-2">
            <button className={ghostButton} onClick={() => setResetting((v) => !v)} aria-expanded={resetting}>
              Đặt lại mật khẩu
            </button>
            {user.is_active ? (
              <button className={dangerButton} disabled={isSelf} title={isSelf ? selfNote : undefined} onClick={() => onUpdate(user.id, { is_active: false })}>
                Khoá
              </button>
            ) : (
              <button className={ghostButton} onClick={() => onUpdate(user.id, { is_active: true })}>
                Mở khoá
              </button>
            )}
          </div>
        </td>
      </tr>
      {resetting && (
        <tr className="bg-surface-container-low">
          <td colSpan={5} className="px-3 py-2.5">
            <PasswordForm onSave={(password) => onResetPassword(user.id, password)} onCancel={() => setResetting(false)} />
          </td>
        </tr>
      )}
    </>
  );
}
