import { useEffect, useState } from "react";
import { saveFormulaDraft } from "../../../services/formulaApi";
import type { FormulaCase, FormulaDraft, FormulaProposal, FormulaVariable } from "../../../services/formulaApi";
import { COLOR } from "../../../theme";
import ErrorNote from "./ErrorNote";
import { button, clone, field, notice, primaryButton, tone } from "./shared";

const caseValue = (c: FormulaCase, key: string) => {
  const value = c.inputs[key]?.value;
  return Array.isArray(value) ? value.join(";") : (value ?? "");
};

/** Form sửa: phần chính (tên, biểu thức, đơn vị, biến) và mục "Nâng cao" đóng sẵn. */
export default function FormulaEditor({
  draft,
  units,
  locked,
  onSaved,
  onCancel,
  onDirtyChange,
  onBusyChange,
}: {
  draft: FormulaDraft;
  units: string[];
  locked: boolean;
  onSaved: (draft: FormulaDraft) => void;
  onCancel: () => void;
  onDirtyChange: (dirty: boolean) => void;
  onBusyChange: (busy: boolean) => void;
}) {
  const [proposal, setProposal] = useState<FormulaProposal>(() => clone(draft.proposal));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  // Thiếu ca đối chứng là lý do hay gặp nhất khiến không duyệt được: mở sẵn để người sửa thấy ngay.
  const [advanced, setAdvanced] = useState(() => draft.proposal.test_cases.length === 0);
  const dirty = JSON.stringify(proposal) !== JSON.stringify(draft.proposal);
  useEffect(() => onDirtyChange(dirty), [dirty, onDirtyChange]);
  useEffect(() => {
    onBusyChange(busy);
    return () => onBusyChange(false);
  }, [busy, onBusyChange]);

  const change = <K extends keyof FormulaProposal>(key: K, value: FormulaProposal[K]) => setProposal((old) => ({ ...old, [key]: value }));

  function editVariable(index: number, changes: Partial<FormulaVariable>) {
    const previous = proposal.variables[index];
    const next = { ...previous, ...changes };
    // Đổi tên/kiểu biến thì đổi theo trong các ca đối chứng để ca đã nhập vẫn dùng được.
    const cases = proposal.test_cases.map((c) => {
      const inputs = { ...c.inputs };
      const input = inputs[previous.key];
      delete inputs[previous.key];
      if (input) {
        const value =
          next.kind === "series"
            ? Array.isArray(input.value)
              ? input.value
              : [input.value]
            : Array.isArray(input.value)
              ? (input.value[0] ?? "")
              : input.value;
        inputs[next.key] = { ...input, value };
      }
      return { ...c, inputs };
    });
    setProposal((old) => ({ ...old, variables: old.variables.map((v, i) => (i === index ? next : v)), test_cases: cases }));
  }
  function removeVariable(index: number) {
    const key = proposal.variables[index].key;
    setProposal((old) => ({
      ...old,
      variables: old.variables.filter((_, i) => i !== index),
      test_cases: old.test_cases.map((c) => ({ ...c, inputs: Object.fromEntries(Object.entries(c.inputs).filter(([k]) => k !== key)) })),
    }));
  }
  function addCase() {
    const inputs = Object.fromEntries(proposal.variables.map((v) => [v.key, { value: v.kind === "series" ? [""] : "", unit: v.unit }]));
    change("test_cases", [...proposal.test_cases, { inputs, expected: "", unit: proposal.unit }]);
  }
  const editCase = (index: number, value: FormulaCase) =>
    change(
      "test_cases",
      proposal.test_cases.map((c, i) => (i === index ? value : c)),
    );

  async function save() {
    setBusy(true);
    setError("");
    try {
      onSaved(await saveFormulaDraft(draft, proposal));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Không lưu được.");
    } finally {
      setBusy(false);
    }
  }

  const unitSelect = (value: string, onChange: (unit: string) => void, name: string) => (
    <select aria-label={name} className={field} value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="">Chọn đơn vị</option>
      {units.map((u) => (
        <option key={u}>{u}</option>
      ))}
    </select>
  );

  return (
    <fieldset disabled={busy || locked} className="space-y-3 border-t border-line pt-3">
      <legend className="sr-only">Chỉnh sửa công thức</legend>
      <label className="block">
        Tên công thức
        <input aria-label="Tên công thức" className={field} value={proposal.title} onChange={(e) => change("title", e.target.value)} />
      </label>
      <div className="grid sm:grid-cols-[minmax(0,1fr)_10rem] gap-3">
        <label className="block">
          Biểu thức tính
          <input
            aria-label="Biểu thức tính"
            className={`${field} font-mono`}
            value={proposal.expression}
            onChange={(e) => change("expression", e.target.value)}
            placeholder="Ví dụ: rho*g*h hoặc abs(p-pc)"
            title="Phép tính + - * / **; hàm sqrt, abs, mean, rss, slope, max; số thập phân dùng dấu chấm."
          />
        </label>
        <label className="block">Đơn vị kết quả{unitSelect(proposal.unit, (u) => change("unit", u), "Đơn vị kết quả")}</label>
      </div>

      <div>
        <div className="grid grid-cols-[7rem_minmax(0,1fr)_8rem_auto] gap-2 text-[12px] text-secondary">
          <span>Ký hiệu</span>
          <span>Ý nghĩa</span>
          <span>Đơn vị</span>
          <span className="w-8" />
        </div>
        {proposal.variables.map((v, index) => (
          <div key={index} className="grid grid-cols-[7rem_minmax(0,1fr)_8rem_auto] gap-2 items-center">
            <input
              aria-label={`Tên biến ${index + 1}`}
              className={`${field} font-mono`}
              value={v.key}
              onChange={(e) => editVariable(index, { key: e.target.value })}
            />
            <input
              aria-label={`Ý nghĩa biến ${index + 1}`}
              className={field}
              value={v.label}
              onChange={(e) => editVariable(index, { label: e.target.value })}
            />
            {unitSelect(v.unit, (u) => editVariable(index, { unit: u }), `Đơn vị biến ${index + 1}`)}
            <button aria-label={`Xóa biến ${index + 1}`} title="Xóa biến" className={`${button} mt-1 w-8 px-0`} onClick={() => removeVariable(index)}>
              ×
            </button>
          </div>
        ))}
        <button
          className={`${button} mt-2`}
          disabled={proposal.variables.length >= 12}
          onClick={() => change("variables", [...proposal.variables, { key: "", label: "", unit: "" }])}
        >
          + Thêm biến
        </button>
      </div>

      <details open={advanced} onToggle={(e) => setAdvanced(e.currentTarget.open)} className="rounded-[10px] border border-line px-3 py-2">
        <summary className="cursor-pointer font-semibold">
          Nâng cao{" "}
          <span className="font-normal text-secondary">
            · giới hạn giá trị, điều kiện áp dụng ({proposal.conditions.length}), ca đối chứng ({proposal.test_cases.length})
          </span>
        </summary>
        <div className="space-y-4 pt-3">
          <section className="space-y-2">
            <h4 className="font-semibold">Giới hạn giá trị biến</h4>
            {proposal.variables.map((v, index) => (
              <div key={index} className="grid sm:grid-cols-[6rem_9rem_minmax(0,1fr)_minmax(0,1fr)] gap-2 items-end">
                <span className="font-mono pb-2">{v.key || `biến ${index + 1}`}</span>
                <label>
                  Kiểu
                  <select
                    className={field}
                    value={v.kind ?? "scalar"}
                    onChange={(e) => editVariable(index, { kind: e.target.value as "scalar" | "series", min_items: 1, max_items: 100 })}
                  >
                    <option value="scalar">Một số</option>
                    <option value="series">Danh sách số</option>
                  </select>
                </label>
                <label>
                  Tối thiểu{" "}
                  <span className="whitespace-nowrap">
                    (<input type="checkbox" checked={v.exclusive_min ?? false} onChange={(e) => editVariable(index, { exclusive_min: e.target.checked })} />{" "}
                    không gồm)
                  </span>
                  <input className={field} value={v.min ?? ""} onChange={(e) => editVariable(index, { min: e.target.value || null })} />
                </label>
                <label>
                  Tối đa{" "}
                  <span className="whitespace-nowrap">
                    (<input type="checkbox" checked={v.exclusive_max ?? false} onChange={(e) => editVariable(index, { exclusive_max: e.target.checked })} />{" "}
                    không gồm)
                  </span>
                  <input className={field} value={v.max ?? ""} onChange={(e) => editVariable(index, { max: e.target.value || null })} />
                </label>
                {v.kind === "series" && (
                  <div className="sm:col-start-3 sm:col-span-2 grid grid-cols-2 gap-2">
                    <label>
                      Ít nhất bao nhiêu số
                      <input
                        type="number"
                        className={field}
                        value={v.min_items ?? 1}
                        onChange={(e) => editVariable(index, { min_items: Number(e.target.value) })}
                      />
                    </label>
                    <label>
                      Nhiều nhất bao nhiêu số
                      <input
                        type="number"
                        className={field}
                        value={v.max_items ?? 100}
                        onChange={(e) => editVariable(index, { max_items: Number(e.target.value) })}
                      />
                    </label>
                  </div>
                )}
              </div>
            ))}
          </section>

          <section className="space-y-2">
            <h4 className="font-semibold">Điều kiện áp dụng</h4>
            <p className="text-xs text-secondary">Người dùng phải tick xác nhận từng điều kiện trước khi tính.</p>
            {proposal.conditions.map((c, index) => (
              <div key={index} className="flex gap-2">
                <input
                  aria-label={`Điều kiện ${index + 1}`}
                  className={field}
                  value={c.label}
                  onChange={(e) =>
                    change(
                      "conditions",
                      proposal.conditions.map((item, i) => (i === index ? { ...item, label: e.target.value } : item)),
                    )
                  }
                />
                <button
                  aria-label={`Xóa điều kiện ${index + 1}`}
                  className={`${button} mt-1 w-8 px-0`}
                  onClick={() =>
                    change(
                      "conditions",
                      proposal.conditions.filter((_, i) => i !== index),
                    )
                  }
                >
                  ×
                </button>
              </div>
            ))}
            <button
              className={button}
              disabled={proposal.conditions.length >= 20}
              onClick={() => change("conditions", [...proposal.conditions, { key: `condition_${Date.now()}`, label: "" }])}
            >
              + Thêm điều kiện
            </button>
          </section>

          <section className="space-y-2">
            <h4 className="font-semibold">Ca đối chứng</h4>
            <p className="text-xs text-secondary">
              Cần ít nhất một ca để duyệt. Nhập số liệu và đáp án tính độc lập, không lấy kết quả của bộ tính làm đáp án.
            </p>
            {proposal.test_cases.length === 0 && (
              <p className={notice} style={tone.pending_review}>
                Chưa có ca đối chứng.
              </p>
            )}
            {proposal.test_cases.map((c, index) => (
              <div key={index} className="rounded-[10px] bg-surface-container-low p-3 space-y-2">
                <div className="flex items-center justify-between">
                  <strong>Ca {index + 1}</strong>
                  <button
                    className={button}
                    onClick={() =>
                      change(
                        "test_cases",
                        proposal.test_cases.filter((_, i) => i !== index),
                      )
                    }
                  >
                    Xóa ca
                  </button>
                </div>
                {proposal.variables.map((v) => (
                  <div key={v.key} className="grid grid-cols-[minmax(0,1fr)_8rem] gap-2">
                    <label>
                      {v.label || v.key}
                      <input
                        aria-label={`Ca ${index + 1} ${v.key}`}
                        className={field}
                        placeholder={v.kind === "series" ? "Mỗi số ngăn bằng dấu ;" : "Dấu chấm thập phân"}
                        value={caseValue(c, v.key)}
                        onChange={(e) =>
                          editCase(index, {
                            ...c,
                            inputs: {
                              ...c.inputs,
                              [v.key]: {
                                value: v.kind === "series" ? e.target.value.split(";").map((x) => x.trim()) : e.target.value,
                                unit: c.inputs[v.key]?.unit || v.unit,
                              },
                            },
                          })
                        }
                      />
                    </label>
                    <label>
                      Đơn vị
                      {unitSelect(
                        c.inputs[v.key]?.unit || v.unit,
                        (u) => editCase(index, { ...c, inputs: { ...c.inputs, [v.key]: { value: c.inputs[v.key]?.value ?? "", unit: u } } }),
                        `Đơn vị ca ${index + 1} ${v.key}`,
                      )}
                    </label>
                  </div>
                ))}
                <div className="grid grid-cols-[minmax(0,1fr)_8rem] gap-2">
                  <label>
                    Đáp án độc lập
                    <input
                      aria-label={`Đáp án ca ${index + 1}`}
                      className={field}
                      value={c.expected}
                      onChange={(e) => editCase(index, { ...c, expected: e.target.value })}
                    />
                  </label>
                  <label>Đơn vị{unitSelect(c.unit, (u) => editCase(index, { ...c, unit: u }), `Đơn vị đáp án ${index + 1}`)}</label>
                </div>
              </div>
            ))}
            <button className={button} disabled={proposal.test_cases.length >= 10} onClick={addCase}>
              + Thêm ca đối chứng
            </button>
          </section>
        </div>
      </details>

      {error && <ErrorNote>{error}</ErrorNote>}
      <div className="flex flex-wrap items-center gap-2">
        <button className={primaryButton} disabled={!dirty} onClick={save}>
          Lưu thay đổi
        </button>
        <button className={button} onClick={onCancel}>
          Hủy
        </button>
        {draft.status === "approved" && dirty && (
          <span className="text-xs" style={{ color: COLOR.warning }}>
            Lưu sẽ thu hồi duyệt, công thức cần được duyệt lại.
          </span>
        )}
      </div>
    </fieldset>
  );
}
