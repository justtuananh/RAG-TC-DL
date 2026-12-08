import { useCallback, useEffect, useState } from "react";
import { ROLE_LABEL } from "../../services/auth";
import { createUser, listUsers, resetPassword, updateUser, type ManagedUser, type NewUser, type UserChange } from "../../services/userApi";
import { IcRefresh } from "../common/icons";
import CreateUserForm from "./CreateUserForm";
import UserRow from "./UserRow";
import { ghostButton } from "./ui";

interface Props {
  /** id của tài khoản đang đăng nhập (đánh dấu "(bạn)", khoá tự hạ quyền). */
  currentUserId: number;
}

type Notice = { kind: "ok" | "error"; text: string } | null;

const errorText = (e: unknown) => (e instanceof Error ? e.message : "Có lỗi xảy ra. Vui lòng thử lại.");

/** Tab Quản trị (chỉ quản trị): tạo tài khoản, gán vai trò, khoá, đặt lại mật khẩu. */
export default function AdminTab({ currentUserId }: Props) {
  const [users, setUsers] = useState<ManagedUser[] | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [notice, setNotice] = useState<Notice>(null);

  const load = useCallback(async () => {
    setLoadError(null);
    try {
      setUsers(await listUsers());
    } catch (e) {
      setLoadError(errorText(e));
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const replace = (user: ManagedUser) => setUsers((list) => (list ?? []).map((u) => (u.id === user.id ? user : u)));

  async function run(action: () => Promise<string>): Promise<boolean> {
    try {
      setNotice({ kind: "ok", text: await action() });
      return true;
    } catch (e) {
      setNotice({ kind: "error", text: errorText(e) });
      return false;
    }
  }

  const onCreate = (user: NewUser) =>
    run(async () => {
      const created = await createUser(user);
      setUsers((list) => [...(list ?? []), created].sort((a, b) => a.username.localeCompare(b.username)));
      return `Đã tạo tài khoản ${created.username} (${ROLE_LABEL[created.role]}).`;
    });

  const onUpdate = (id: number, change: UserChange) =>
    run(async () => {
      const updated = await updateUser(id, change);
      replace(updated);
      if (change.role) return `${updated.username} giờ là ${ROLE_LABEL[updated.role]}.`;
      if (change.is_active !== undefined) return updated.is_active ? `Đã mở khoá ${updated.username}.` : `Đã khoá ${updated.username}.`;
      return `Đã lưu họ tên của ${updated.username}.`;
    });

  const onResetPassword = (id: number, password: string) =>
    run(async () => {
      await resetPassword(id, password);
      const name = users?.find((u) => u.id === id)?.username ?? "";
      return `Đã đặt mật khẩu mới cho ${name}.`;
    });

  return (
    <main className="min-h-0 flex-1 overflow-y-auto bg-background">
      <div className="mx-auto grid max-w-[1280px] grid-cols-[minmax(0,1fr)] gap-5 px-4 pb-14 pt-6 sm:px-6">
        <header>
          <h1 className="mb-1 text-[26px] font-bold text-on-surface">Quản trị</h1>
          <p className="text-[16px] text-secondary">
            Tạo tài khoản và gán vai trò: Người xem chỉ tra cứu, Quản trị làm mọi việc. Đổi vai trò có hiệu lực ngay ở lần thao tác tiếp theo của người dùng.
            Tài khoản không xoá được, chỉ khoá (lịch sử thao tác vẫn giữ tên người làm).
          </p>
        </header>

        <CreateUserForm onCreate={onCreate} />

        {notice && (
          <div
            role={notice.kind === "error" ? "alert" : "status"}
            className={`rounded-lg border px-3 py-2 text-[15px] ${
              notice.kind === "error"
                ? "border-danger-border bg-error-container text-error"
                : "border-accent-soft-border bg-primary-container text-on-primary-container"
            }`}
          >
            {notice.text}
          </div>
        )}

        <section aria-label="Danh sách tài khoản" className="rounded-[14px] border border-line bg-surface">
          <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-3">
            <h2 className="text-[18px] font-bold text-on-surface">
              Danh sách tài khoản{users ? <span className="ml-1.5 font-normal text-secondary">({users.length})</span> : null}
            </h2>
            <button className={ghostButton} onClick={() => void load()} title="Tải lại danh sách">
              <IcRefresh size={14} /> Tải lại
            </button>
          </div>
          {loadError ? (
            <p role="alert" className="px-4 py-6 text-[15px] text-error">
              {loadError}
            </p>
          ) : users === null ? (
            <p className="px-4 py-6 text-[15px] text-secondary">Đang tải…</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[760px] border-collapse text-left text-[15px]">
                <thead className="whitespace-nowrap bg-surface-container-low text-[14px] text-secondary">
                  <tr>
                    <th className="px-3 py-2 font-semibold">Tên đăng nhập</th>
                    <th className="px-3 py-2 font-semibold">Họ tên</th>
                    <th className="px-3 py-2 font-semibold">Vai trò</th>
                    <th className="px-3 py-2 font-semibold">Trạng thái</th>
                    <th className="px-3 py-2 text-right font-semibold">Thao tác</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {users.map((user) => (
                    <UserRow key={user.id} user={user} isSelf={user.id === currentUserId} onUpdate={onUpdate} onResetPassword={onResetPassword} />
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
