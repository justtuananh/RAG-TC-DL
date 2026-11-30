import { useState } from "react";
import { calculateFormula } from "../../../services/formulaApi";
import type { FormulaDraft, FormulaInput } from "../../../services/formulaApi";
import ErrorNote from "./ErrorNote";
import { field, notice, primaryButton, tone } from "./shared";

/** Form tính cho công thức đã duyệt. Backend vẫn kiểm tra đơn vị, điều kiện và phiên bản. */
export default function FormulaCalculator({ draft, units }: { draft: FormulaDraft; units: string[] }) {
  // Object.create(null): tên biến/điều kiện như "constructor" không đụng thuộc tính kế thừa.
  const [inputs, setInputs] = useState<Record<string, FormulaInput>>(() => Object.create(null));
  const [checks, setChecks] = useState<Record<string, boolean>>(() => Object.create(null));
  const [result, setResult] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const { variables, conditions } = draft.proposal;

  const filled = (key: string) => {
    const value = inputs[key]?.value;
    return value !== undefined && (Array.isArray(value) ? value.every((x) => x.trim()) : value.trim() !== "");
  };
  const ready = variables.every((v) => filled(v.key)) && conditions.every((c) => checks[c.key]);

  async function run() {
    setBusy(true);
    setError("");
    setResult("");
    try {
      const r = await calculateFormula(draft, inputs, checks);
      setResult(`${r.value} ${r.unit} - ${r.source} - người duyệt: ${r.approved_by}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Không tính được.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <fieldset disabled={busy} className="space-y-3 border-t border-line pt-3">
      <legend className="sr-only">Tính thử với công thức đã duyệt</legend>
      {variables.map((v) => (
        <div className="grid grid-cols-[minmax(0,1fr)_8rem] gap-2" key={v.key}>
          <label>
            {v.label || v.key}
            <input
              aria-label={`Tính ${v.key}`}
              className={field}
              value={Array.isArray(inputs[v.key]?.value) ? (inputs[v.key].value as string[]).join(";") : ((inputs[v.key]?.value as string) ?? "")}
              placeholder={v.kind === "series" ? "Mỗi số ngăn bằng dấu ;" : "Giá trị"}
              onChange={(e) => {
                const value = v.kind === "series" ? e.target.value.split(";").map((x) => x.trim()) : e.target.value;
                setInputs((old) => Object.assign(Object.create(null), old, { [v.key]: { value, unit: old[v.key]?.unit || v.unit } }));
                setResult("");
              }}
            />
          </label>
          <label>
            Đơn vị
            <select
              aria-label={`Đơn vị tính ${v.key}`}
              className={field}
              value={inputs[v.key]?.unit || v.unit}
              onChange={(e) => {
                const unit = e.target.value;
                setInputs((old) => Object.assign(Object.create(null), old, { [v.key]: { value: old[v.key]?.value ?? "", unit } }));
                setResult("");
              }}
            >
              <option value="">—</option>
              {units.map((u) => (
                <option key={u}>{u}</option>
              ))}
            </select>
          </label>
        </div>
      ))}
      {conditions.map((c) => (
        <label key={c.key} className="flex gap-2">
          <input
            type="checkbox"
            checked={checks[c.key] ?? false}
            onChange={(e) => {
              const checked = e.target.checked;
              setChecks((old) => Object.assign(Object.create(null), old, { [c.key]: checked }));
              setResult("");
            }}
          />
          {c.label}
        </label>
      ))}
      <button className={primaryButton} disabled={!ready} onClick={run}>
        Tính kết quả
      </button>
      {error && <ErrorNote>{error}</ErrorNote>}
      {result && (
        <p role="status" className={`${notice} font-semibold`} style={tone.approved}>
          {result}
        </p>
      )}
    </fieldset>
  );
}
