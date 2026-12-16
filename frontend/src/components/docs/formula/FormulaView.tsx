import FormulaMachineCheck from "./FormulaMachineCheck";
import { useState } from "react";
import { dismissFormulaDraft, saveFormulaDraft } from "../../../services/formulaApi";
import type { FormulaDraft } from "../../../services/formulaApi";
import { COLOR } from "../../../theme";
import FormulaMath from "./FormulaMath";
import { exprToLatex } from "./expr";
import FormulaCalculator from "./FormulaCalculator";
import FormulaDecision from "./FormulaDecision";
import FormulaEditor from "./FormulaEditor";
import { button, notice, primaryButton, tone, type FormulaPermissions } from "./shared";

const when = (at: string) => new Date(at).toLocaleString("vi-VN");
// Mã hành động trong lịch sử của sổ công thức (formula_registry/store.py) -> nhãn tiếng Việt.
const ACTION_LABELS: Record<string, string> = {
  draft_created: "Tạo bản nháp",
  draft_updated: "Sửa bản nháp",
  approve: "Duyệt",
  reject: "Từ chối",
  document_deleted: "Tài liệu nguồn bị xoá",
  source_superseded: "Nguồn được thay bằng phiên bản mới",
  source_restored_for_review: "Khôi phục nguồn, chờ rà soát lại",
};
const actionLabel = (action: string) => ACTION_LABELS[action] ?? action;

/**
 * Chi tiết một công thức. Mặc định chỉ xem: công thức, biến, đơn vị, nguồn.
 * Form sửa, form tính và phần duyệt chỉ mở khi cần và khi tài khoản có quyền.
 */
export default function FormulaView({
  draft,
  units,
  can,
  reviewer,
  locked,
  onUpdated,
  onDirtyChange,
  onBusyChange,
}: {
  draft: FormulaDraft;
  units: string[];
  can: FormulaPermissions;
  reviewer: string;
  locked: boolean;
  onUpdated: (draft: FormulaDraft) => void;
  onDirtyChange: (dirty: boolean) => void;
  onBusyChange: (busy: boolean) => void;
}) {
  const [mode, setMode] = useState<"view" | "edit" | "calc">("view");
  const [dirty, setDirty] = useState(false);
  const { proposal, source, status } = draft;
  const stale = status === "stale";
  const pending = status === "pending_review";

  const [working, setWorking] = useState(false);
  const [actionError, setActionError] = useState("");
  async function run(action: () => Promise<FormulaDraft>) {
    setWorking(true);
    setActionError("");
    try {
      onUpdated(await action());
    } catch (e) {
      setActionError(e instanceof Error ? e.message : "Không thực hiện được.");
    } finally {
      setWorking(false);
    }
  }
  const dismiss = () => {
    if (window.confirm(`Bỏ qua ${source.fid}? Công thức chuyển sang "Từ chối / bỏ qua"; có thể khôi phục lại sau.`)) void run(() => dismissFormulaDraft(draft));
  };
  // Lưu lại đúng bản nháp thì máy chủ đưa về "Chờ duyệt".
  const restore = () => void run(() => saveFormulaDraft(draft, draft.proposal));

  function reportDirty(value: boolean) {
    setDirty(value);
    onDirtyChange(value);
  }
  function closeEditor() {
    if (dirty && !window.confirm("Có chỉnh sửa chưa lưu. Bỏ các chỉnh sửa này?")) return;
    reportDirty(false);
    setMode("view");
  }

  return (
    <div className="space-y-3 px-3 pb-3 pt-1">
      {/* Khi sửa, trình soạn công thức hiện công thức; không lặp lại ở đây. */}
      {mode !== "edit" &&
        (proposal.latex || source.latex ? (
          <>
            <div className="formula-display overflow-x-auto rounded-xl border border-line bg-surface px-4 py-5 text-center">
              <FormulaMath latex={proposal.latex ?? source.latex} display />
            </div>
            {proposal.latex !== undefined && (
              <div className="text-[14px] text-secondary">
                <span style={{ color: COLOR.warning }}>Công thức đã được sửa so với tài liệu.</span> Bản trích từ tài liệu:
                {source.latex ? (
                  <div className="overflow-x-auto text-center">
                    <FormulaMath latex={source.latex} display />
                  </div>
                ) : (
                  " (không đọc được)"
                )}
              </div>
            )}
          </>
        ) : (
          <p className={notice} style={tone.pending_review}>
            Chưa đọc được công thức từ tài liệu. Bấm "Chỉnh sửa" để nhập công thức, hoặc xem tài liệu gốc.
          </p>
        ))}

      {/* Khi sửa, form đã có các trường này; ẩn bản xem để không lặp. */}
      {mode !== "edit" && (
        <>
          {proposal.variables.length > 0 ? (
            <table className="w-full text-[14.5px]">
              <thead className="text-left text-secondary">
                <tr>
                  <th className="font-normal pr-3 w-28">Ký hiệu</th>
                  <th className="font-normal pr-3">Ý nghĩa</th>
                  <th className="font-normal w-24">Đơn vị</th>
                </tr>
              </thead>
              <tbody>
                {proposal.variables.map((v) => (
                  <tr key={v.key} className="border-t border-line align-top">
                    <td className="pr-3 py-1 font-mono">{v.key}</td>
                    <td className="pr-3 py-1">{v.label || "—"}</td>
                    <td className="py-1">{v.unit || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="text-secondary">Chưa khai báo biến đầu vào.</p>
          )}
          <p className="text-secondary">
            Kết quả: <strong className="text-on-surface">{proposal.unit || "chưa có đơn vị"}</strong>
            {proposal.expression && (
              <>
                {" "}
                · cách tính{" "}
                {exprToLatex(proposal.expression) ? (
                  <span className="text-[18px] text-on-surface">
                    <FormulaMath latex={exprToLatex(proposal.expression)} />
                  </span>
                ) : (
                  <code className="font-mono text-on-surface">{proposal.expression}</code>
                )}
              </>
            )}
          </p>
          {/* Bản nháp tự tạo có sẵn một điều kiện rỗng: không vẽ dấu đầu dòng trống. */}
          {proposal.conditions.some((c) => c.label.trim()) ? (
            <div className="text-secondary">
              Điều kiện áp dụng:
              <ul className="list-disc pl-5">
                {proposal.conditions
                  .filter((c) => c.label.trim())
                  .map((c) => (
                    <li key={c.key}>{c.label}</li>
                  ))}
              </ul>
            </div>
          ) : (
            <p className="text-secondary">Chưa nêu điều kiện áp dụng.</p>
          )}
        </>
      )}

      {stale && (
        <p className={notice} style={tone.stale}>
          Tài liệu nguồn đã thay đổi hoặc bị xóa nên công thức này không còn dùng được. Hãy tạo lại bản nháp từ tài liệu hiện tại.
        </p>
      )}
      {status === "rejected" && draft.review && draft.review.decision === "dismiss" && (
        <div className={`${notice} flex flex-wrap items-center gap-2`} style={tone.stale}>
          <span className="mr-auto">Đã bỏ qua (không cần tính) bởi {draft.review.reviewer}.</span>
          {(can.edit || can.approve) && (
            <button className={button} disabled={locked || working} onClick={restore}>
              Khôi phục để rà soát
            </button>
          )}
        </div>
      )}
      {status === "rejected" && draft.review && draft.review.decision !== "dismiss" && (
        <p className={notice} style={tone.rejected}>
          Đã từ chối bởi {draft.review.reviewer}: {draft.review.note}
        </p>
      )}
      {mode !== "edit" && pending && (can.edit || can.approve) && <FormulaMachineCheck draft={draft} />}
      {/* Đang sửa: form tự liệt kê phần còn thiếu theo bản đang sửa, không hiện lỗi của bản đã lưu. */}
      {mode !== "edit" && pending && (can.edit || can.approve) && draft.validation_errors.length > 0 && (
        <div className={notice} style={tone.pending_review} role="status">
          <strong>Cần bổ sung trước khi duyệt</strong>
          <ul className="list-disc pl-5">
            {draft.validation_errors.map((e, i) => (
              <li key={i}>{e}</li>
            ))}
          </ul>
        </div>
      )}

      {mode !== "edit" && (
        <div className="flex flex-wrap items-center gap-2">
          {status === "approved" && (
            <button className={mode === "calc" ? button : primaryButton} onClick={() => setMode(mode === "calc" ? "view" : "calc")}>
              {mode === "calc" ? "Đóng form tính" : "Tính thử"}
            </button>
          )}
          {can.edit && !stale && (
            <button className={button} disabled={locked} onClick={() => setMode("edit")}>
              ✎ Chỉnh sửa
            </button>
          )}
          {pending && (can.edit || can.approve) && (
            <button className={button} disabled={locked || working} onClick={dismiss} title="Công thức không cần tính (ký hiệu nhắc lại, ví dụ minh hoạ)">
              ✕ Bỏ qua công thức này
            </button>
          )}
          <a className="text-brand underline ml-auto" href={`/api/documents/${encodeURIComponent(source.document_id)}/file`} target="_blank" rel="noreferrer">
            Mở tài liệu gốc
          </a>
        </div>
      )}
      {actionError && (
        <p className="text-[14px]" style={{ color: COLOR.danger }}>
          {actionError}
        </p>
      )}
      {mode === "calc" && status === "approved" && <FormulaCalculator draft={draft} units={units} />}
      {mode === "edit" && (
        <FormulaEditor
          draft={draft}
          units={units}
          locked={locked}
          onSaved={(value) => {
            reportDirty(false);
            onUpdated(value);
          }}
          onCancel={closeEditor}
          onDirtyChange={reportDirty}
          onBusyChange={onBusyChange}
        />
      )}
      {mode !== "edit" && pending && can.approve && <FormulaDecision draft={draft} reviewer={reviewer} onDecided={onUpdated} />}

      <details className="text-xs text-secondary">
        <summary className="cursor-pointer">Chi tiết nguồn và lịch sử</summary>
        <div className="space-y-1 pt-2">
          <p>
            {source.file} · {source.section} · phiên bản {draft.revision}
          </p>
          {(status === "approved" || status === "rejected") && draft.review && (
            <p>
              {status === "approved" ? "Duyệt" : "Từ chối"} bởi {draft.review.reviewer} lúc {when(draft.review.at)}
              {draft.review.note && ` - ${draft.review.note}`}
            </p>
          )}
          {/* Gợi ý lúc trích xuất chỉ còn ý nghĩa khi công thức đang chờ duyệt. */}
          {pending && draft.warnings.length > 0 && (
            <ul className="list-disc pl-5" style={{ color: tone.pending_review.color }}>
              {draft.warnings.map((w) => (
                <li key={w}>{w}</li>
              ))}
            </ul>
          )}
          <pre className="whitespace-pre-wrap">{source.context || "Không có trích đoạn định vị."}</pre>
          <p className="break-all">SHA-256: {source.sha256}</p>
          <ul className="space-y-0.5">
            {draft.history.map((event, index) => (
              <li key={index}>
                Phiên bản {event.revision} · {actionLabel(event.action)} · {when(event.at)} {event.reviewer && `· ${event.reviewer}`}{" "}
                {event.note && `- ${event.note}`}
              </li>
            ))}
          </ul>
        </div>
      </details>
    </div>
  );
}
