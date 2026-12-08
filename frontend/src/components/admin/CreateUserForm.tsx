import { useState, type FormEvent } from "react";
import type { UserRole } from "../../types";
import { ROLE_DUTIES, ROLE_LABEL, ROLES } from "../../services/auth";
import { PASSWORD_MIN, validateNewUser, type NewUser } from "../../services/userApi";
import { IcPlus } from "../common/icons";
import { input, label, primaryButton } from "./ui";

interface Props {
  onCreate: (user: NewUser) => Promise<boolean>;
}

const EMPTY: NewUser = { username: "", full_name: "", password: "", role: "viewer" };

export default function CreateUserForm({ onCreate }: Props) {
  const [form, setForm] = useState<NewUser>(EMPTY);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const set = (patch: Partial<NewUser>) => setForm((f) => ({ ...f, ...patch }));

  async function submit(e: FormEvent) {
    e.preventDefault();
    const invalid = validateNewUser(form);
    setError(invalid);
    if (invalid) return;
    setBusy(true);
    const ok = await onCreate({ ...form, username: form.username.trim(), full_name: form.full_name.trim() });
    setBusy(false);
    if (ok) setForm(EMPTY);
  }

  return (
    <form onSubmit={submit} aria-label="Tạo tài khoản" className="rounded-[14px] border border-line bg-surface p-4 sm:p-5" noValidate>
      <h2 className="mb-3 text-[18px] font-bold text-on-surface">Tạo tài khoản</h2>
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <label className={label}>
          Tên đăng nhập
          <input
            className={input}
            value={form.username}
            onChange={(e) => set({ username: e.target.value })}
            autoComplete="off"
            spellCheck={false}
            placeholder="vd: nguyenvana"
            required
          />
        </label>
        <label className={label}>
          Họ tên
          <input
            className={input}
            value={form.full_name}
            onChange={(e) => set({ full_name: e.target.value })}
            autoComplete="off"
            placeholder="Không bắt buộc"
          />
        </label>
        <label className={label}>
          Mật khẩu
          <input
            className={input}
            type="password"
            value={form.password}
            onChange={(e) => set({ password: e.target.value })}
            autoComplete="new-password"
            placeholder={`Ít nhất ${PASSWORD_MIN} ký tự`}
            required
          />
        </label>
        <label className={label}>
          Vai trò
          <select className={input} value={form.role} onChange={(e) => set({ role: e.target.value as UserRole })}>
            {ROLES.map((role) => (
              <option key={role} value={role}>
                {ROLE_LABEL[role]}
              </option>
            ))}
          </select>
        </label>
      </div>
      <p className="mt-3 rounded-lg bg-surface-container-low px-3 py-2 text-[14.5px] leading-relaxed text-secondary">
        <b className="text-on-surface">{ROLE_LABEL[form.role]}:</b> {ROLE_DUTIES[form.role]}
      </p>
      <div className="mt-3 flex flex-wrap items-center gap-3">
        <button type="submit" className={primaryButton} disabled={busy}>
          <IcPlus size={15} /> {busy ? "Đang tạo…" : "Tạo tài khoản"}
        </button>
        {error && (
          <span role="alert" className="text-[14.5px] text-error">
            {error}
          </span>
        )}
      </div>
    </form>
  );
}
