import type { FormulaDraft } from "../../../services/formulaApi";
import { COLOR } from "../../../theme";

const LABEL: Record<string, string> = {
  M1: "Tài liệu còn nguyên, LaTeX có trong Markdown",
  M2: "Biểu thức khớp phân tích từ LaTeX nguyên văn",
  M3: "Nhãn và đơn vị lấy từ tài liệu, trong bảng quy đổi",
  M4: "Thứ nguyên và hệ số thang khớp đơn vị kết quả",
  M5: "Ví dụ số chạy lại đúng",
  M6: "Không trong danh sách chặn, chưa bị từ chối",
};

/** Kết quả kiểm máy cho quản trị. Đạt chỉ là điều kiện cần: công thức vẫn "chưa duyệt". */
export default function FormulaMachineCheck({ draft }: { draft: FormulaDraft }) {
  const mc = draft.machine_check;
  if (!mc) return null;
  const valid = draft.machine_check_valid !== false || !mc.passed;
  const stale = draft.machine_check_valid === false;
  const head = stale ? "Kiểm máy đã cũ (bản nháp hoặc bộ kiểm đã đổi): cần kiểm lại" : mc.passed ? "Đạt kiểm máy (vẫn chưa được duyệt)" : "Trượt kiểm máy";
  return (
    <details className="rounded-md border px-3 py-2 text-[14px]" style={{ borderColor: COLOR.border }} open={!mc.passed}>
      <summary className="cursor-pointer font-semibold" style={{ color: stale ? COLOR.warning : mc.passed && valid ? COLOR.success : COLOR.danger }}>
        {head}
      </summary>
      <ul className="mt-1 list-none pl-0">
        {mc.results.map((r) => (
          <li key={r.check}>
            <span style={{ color: r.ok === false ? COLOR.danger : r.ok ? COLOR.success : undefined }}>{r.ok === false ? "✕" : r.ok ? "✓" : "–"}</span> {r.check}
            : {LABEL[r.check] ?? ""}
            {r.note ? <span className="opacity-80"> — {r.note}</span> : null}
          </li>
        ))}
      </ul>
      <p className="mt-1 opacity-80">Kiểm máy không bắt được dấu sai hay hệ số gõ sai trong tài liệu gốc. Đối chiếu với tài liệu trước khi dùng.</p>
    </details>
  );
}
