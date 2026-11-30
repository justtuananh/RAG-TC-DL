import { useState } from "react";
import { decideFormulaDraft } from "../../../services/formulaApi";
import type { FormulaDraft } from "../../../services/formulaApi";
import ErrorNote from "./ErrorNote";
import { button, primaryButton } from "./shared";

/**
 * Quyết định của người duyệt. Nhận xét bắt buộc khi từ chối, không bắt buộc khi duyệt;
 * duyệt vẫn cần tick xác nhận đã đối chiếu và bản nháp phải qua kiểm tra của backend.
 */
export default function FormulaDecision({ draft, reviewer, onDecided }: { draft: FormulaDraft; reviewer: string; onDecided: (draft: FormulaDraft) => void }) {
  const [note, setNote] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const blocked = draft.validation_errors.length > 0;
  // Nút bị khóa thì nói rõ vì sao, thay vì chỉ làm mờ nút.
  const hints = [
    blocked
      ? "Cần sửa hết các lỗi kiểm tra ở trên trước khi duyệt."
      : !confirmed
        ? "Cần tick xác nhận đã đối chiếu công thức với tài liệu gốc trước khi duyệt."
        : "",
    note.trim() ? "" : "Cần nêu lý do từ chối trong ô nhận xét trước khi từ chối.",
  ].filter(Boolean);

  async function decide(decision: "approve" | "reject") {
    setBusy(true);
    setError("");
    try {
      onDecided(await decideFormulaDraft(draft, decision, reviewer, note.trim(), decision === "approve" && confirmed));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Thao tác thất bại.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <fieldset disabled={busy} className="space-y-2 border-t border-line pt-3">
      <legend className="sr-only">Quyết định duyệt</legend>
      <label className="block">
        Nhận xét <span className="text-icon-muted">(bắt buộc khi từ chối)</span>
        <textarea
          aria-label="Nhận xét và căn cứ"
          rows={2}
          className="block w-full mt-1 border border-line rounded-lg px-3 py-2 text-[13px] bg-surface outline-none focus:border-brand"
          value={note}
          onChange={(e) => setNote(e.target.value)}
        />
      </label>
      <label className="flex gap-2">
        <input type="checkbox" checked={confirmed} onChange={(e) => setConfirmed(e.target.checked)} />
        Tôi đã đối chiếu công thức với tài liệu gốc.
      </label>
      <div className="flex flex-wrap items-center gap-2">
        <button className={primaryButton} disabled={blocked || !confirmed} onClick={() => decide("approve")}>
          Duyệt
        </button>
        <button className={button} disabled={!note.trim()} onClick={() => decide("reject")}>
          Từ chối
        </button>
        <span className="text-xs text-secondary">Ghi nhận với tài khoản: {reviewer || "đang đăng nhập"}</span>
      </div>
      {hints.length > 0 && (
        <ul aria-label="Điều kiện để quyết định" className="text-xs text-secondary list-disc pl-5">
          {hints.map((hint) => (
            <li key={hint}>{hint}</li>
          ))}
        </ul>
      )}
      {error && <ErrorNote>{error}</ErrorNote>}
    </fieldset>
  );
}
