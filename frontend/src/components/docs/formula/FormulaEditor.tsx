import { useEffect, useRef, useState } from "react";
import { analyzeFormula, saveFormulaDraft } from "../../../services/formulaApi";
import type { FormulaCase, FormulaDraft, FormulaProposal, FormulaSuggestion, FormulaVariable } from "../../../services/formulaApi";
import { COLOR } from "../../../theme";
import ErrorNote from "./ErrorNote";
import MathInput from "./MathInput";
import UnitField from "./UnitField";
import FormulaMath from "./FormulaMath";
import { exprToLatex, leftSide } from "./expr";
import Markdown from "../../common/Markdown";
import { applySuggestion, keyToLatex, readySteps } from "./suggest";
import type { ReadyStep } from "./suggest";
import { button, clone, field, notice, primaryButton, tone } from "./shared";

const caseValue = (c: FormulaCase, key: string) => {
  const value = c.inputs[key]?.value;
  return Array.isArray(value) ? value.join(";") : (value ?? "");
};

/** Ô còn trống cần người dùng nhập: viền vàng để thấy ngay. */
const need = (empty: boolean) => (empty ? { borderColor: COLOR.warningBorder, background: COLOR.warningBg } : undefined);

/** Form sửa: công thức (soạn trực quan), tên, biểu thức, đơn vị, biến và mục "Nâng cao" đóng sẵn. */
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
  const [advanced, setAdvanced] = useState(false);
  const sourceLatex = draft.source.latex;
  const latex = proposal.latex ?? sourceLatex;
  const fid = draft.source.fid;
  // Người dùng tự sửa biểu thức thì nhận diện không ghi đè (trừ khi bấm "Nhận diện lại").
  const expressionTouched = useRef(false);
  const [analysis, setAnalysis] = useState<{ state: "idle" | "busy" | "done" | "error"; result?: FormulaSuggestion; message?: string }>({ state: "idle" });
  const sequence = useRef(0);
  const proposalRef = useRef(proposal);
  proposalRef.current = proposal;

  async function detect(value: string, force = false) {
    const id = ++sequence.current;
    if (!value.trim()) return setAnalysis({ state: "idle" });
    setAnalysis({ state: "busy" });
    try {
      const result = await analyzeFormula(draft, value);
      if (id !== sequence.current) return;
      if (!result) return setAnalysis({ state: "idle" });
      if (force) expressionTouched.current = false;
      const current = proposalRef.current;
      const autoTitle = !current.title.trim() || (current.title === draft.proposal.title && current.title.startsWith(`${fid} — `));
      setProposal(applySuggestion(current, result, { keepExpression: expressionTouched.current, autoTitle, fid }));
      setAnalysis({ state: "done", result });
    } catch (e) {
      if (id === sequence.current) setAnalysis({ state: "error", message: e instanceof Error ? e.message : "Không nhận diện được." });
    }
  }
  // Mở form khi chưa có biểu thức: nhận diện ngay để người dùng chỉ phải bổ sung phần thiếu.
  useEffect(() => {
    if (!draft.proposal.expression.trim() && latex.trim()) void detect(latex);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  // Sửa công thức: nhận diện lại sau khi ngừng gõ.
  const firstLatex = useRef(latex);
  useEffect(() => {
    if (latex === firstLatex.current) return;
    firstLatex.current = "\u0000";
    const timer = window.setTimeout(() => void detect(latex), 700);
    return () => window.clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [latex]);

  function changeLatex(value: string) {
    setProposal((old) => {
      const { latex: _previous, ...rest } = old;
      return value === sourceLatex ? rest : { ...rest, latex: value };
    });
  }
  const steps = readySteps(proposal, latex);
  const stepId = (id: string) => `buoc-${id}-${draft.id}`;
  const readable = exprToLatex(proposal.expression);
  // Vế trái của công thức (t̄_k) là kết quả; không có "=" thì ghi "Kết quả".
  const resultSymbol = leftSide(latex) || "\\text{Kết quả}";
  // Hệ thống đã tự điền và đọc được thì đóng sẵn phần sửa dạng máy; còn trống hoặc không đọc được thì mở.
  const [expressionOpen, setExpressionOpen] = useState(() => !exprToLatex(draft.proposal.expression) && !!draft.proposal.expression.trim());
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

  const unitSelect = (value: string, onChange: (unit: string) => void, name: string, empty = false) => (
    <UnitField value={value} units={units} onChange={onChange} label={name} empty={empty} />
  );

  return (
    <fieldset disabled={busy || locked} className="space-y-3 border-t border-line pt-3">
      <legend className="sr-only">Chỉnh sửa công thức</legend>
      <Checklist steps={steps} onGo={(id) => document.getElementById(stepId(id))?.scrollIntoView({ behavior: "smooth", block: "start" })} />
      <section id={stepId("cong-thuc")} className="space-y-2">
        <div className="flex flex-wrap items-baseline gap-2">
          <StepTitle n={1} title="Công thức" done={steps[0].done} />
          {proposal.latex !== undefined ? (
            <span className="text-[14px]" style={{ color: COLOR.warning }}>
              Đã sửa so với tài liệu ·{" "}
              <button type="button" className="underline" onClick={() => changeLatex(sourceLatex)}>
                khôi phục bản trong tài liệu
              </button>
            </span>
          ) : (
            <span className="text-[14px] text-secondary">Đúng như trong tài liệu; nếu đọc sai, sửa trực tiếp bên dưới.</span>
          )}
        </div>
        <MathInput value={latex} onChange={changeLatex} label="Công thức" />
        <div className="flex flex-wrap items-center gap-2 text-[14px]" role="status">
          {analysis.state === "busy" && <span className="text-secondary">Đang nhận diện biến và đơn vị…</span>}
          {analysis.state === "done" && analysis.result && (
            <span className="text-secondary">
              {analysis.result.expression
                ? `Đã nhận diện ${analysis.result.variables.length} biến từ công thức và phần "trong đó" của tài liệu.`
                : analysis.result.notes[0] || "Chưa nhận diện được biểu thức; hãy nhập tay."}
            </span>
          )}
          {analysis.state === "error" && <span style={{ color: COLOR.danger }}>{analysis.message}</span>}
          <button type="button" className={`${button} px-2 py-1`} disabled={analysis.state === "busy"} onClick={() => void detect(latex, true)}>
            ↻ Nhận diện lại
          </button>
        </div>
      </section>
      <section id={stepId("cach-tinh")} className="space-y-3">
        <StepTitle n={2} title="Cách tính và đơn vị kết quả" done={steps[1].done} />
        <label className="block">
          Tên công thức
          <input aria-label="Tên công thức" className={field} value={proposal.title} onChange={(e) => change("title", e.target.value)} />
        </label>
        <div className="grid sm:grid-cols-[minmax(0,1fr)_12rem] gap-3 items-start">
          <div>
            <span>Cách tính</span>
            <div
              className="mt-1 flex min-h-[2.9rem] items-center overflow-x-auto rounded-lg border border-line bg-surface px-3 py-2"
              style={need(!proposal.expression.trim())}
              aria-label="Cách tính dễ đọc"
            >
              {readable ? (
                <span className="text-[20px]">
                  <FormulaMath latex={`${resultSymbol} = ${readable}`} />
                </span>
              ) : proposal.expression.trim() ? (
                <code className="font-mono">{proposal.expression}</code>
              ) : (
                <span className="text-secondary">Chưa có cách tính: nhập ở "Sửa cách tính" bên dưới.</span>
              )}
            </div>
            <details open={expressionOpen} onToggle={(e) => setExpressionOpen(e.currentTarget.open)} className="mt-1">
              <summary className="cursor-pointer text-[14px] text-secondary">Sửa cách tính (dạng cho bộ tính)</summary>
              <div className="pt-1">
                <input
                  aria-label="Biểu thức tính"
                  className={`${field} font-mono`}
                  value={proposal.expression}
                  style={need(!proposal.expression.trim())}
                  onChange={(e) => {
                    expressionTouched.current = true;
                    change("expression", e.target.value);
                  }}
                  placeholder="Ví dụ: rho*g*h hoặc abs(p-pc)"
                  title="Phép tính + - * / **; hàm sqrt, abs, mean, rss, slope, max; số thập phân dùng dấu chấm."
                />
                <p className="mt-1 text-[13px] text-secondary">
                  Phép tính + - * / ** (luỹ thừa); hàm mean (trung bình), sqrt (căn), abs (trị tuyệt đối), rss, slope, max. Số thập phân dùng dấu chấm. Tên biến
                  là cột "Ký hiệu" bên dưới.
                </p>
              </div>
            </details>
          </div>
          <label className="block">Đơn vị kết quả{unitSelect(proposal.unit, (u) => change("unit", u), "Đơn vị kết quả", !proposal.unit)}</label>
        </div>
      </section>

      <section id={stepId("dai-luong")}>
        <StepTitle n={3} title="Đại lượng cần nhập khi tính" done={steps[2].done} />
        <p className="mb-1 text-[14px] text-secondary">Người tính sẽ thấy "Ý nghĩa" để biết cần nhập số gì, theo đơn vị bên phải.</p>
        <div className="grid grid-cols-[11rem_minmax(0,1fr)_8rem_auto] gap-2 text-[14px] text-secondary">
          <span>Ký hiệu</span>
          <span>Ý nghĩa</span>
          <span>Đơn vị</span>
          <span className="w-8" />
        </div>
        {proposal.variables.map((v, index) => (
          <div key={index} className="grid grid-cols-[11rem_minmax(0,1fr)_8rem_auto] gap-2 items-center">
            <div className="flex items-center gap-1 min-w-0">
              {keyToLatex(v.key) && (
                <span className="shrink-0 mt-1 text-[17px]" title="Ký hiệu trong công thức">
                  <Markdown>{`$${keyToLatex(v.key)}$`}</Markdown>
                </span>
              )}
              <input
                aria-label={`Tên biến ${index + 1}`}
                className={`${field} font-mono`}
                value={v.key}
                onChange={(e) => editVariable(index, { key: e.target.value })}
              />
            </div>
            <input
              aria-label={`Ý nghĩa biến ${index + 1}`}
              className={field}
              value={v.label}
              style={need(!v.label.trim())}
              placeholder="Cần nhập ý nghĩa"
              onChange={(e) => editVariable(index, { label: e.target.value })}
            />
            {unitSelect(v.unit, (u) => editVariable(index, { unit: u }), `Đơn vị biến ${index + 1}`, !v.unit)}
            <button aria-label={`Xóa biến ${index + 1}`} title="Xóa biến" className={`${button} mt-1 w-8 px-0`} onClick={() => removeVariable(index)}>
              ×
            </button>
            {v.kind === "series" && (
              <p className="col-start-2 col-span-3 -mt-1 text-[13px] text-secondary">
                Nhập nhiều số (ít nhất {v.min_items ?? 1}), ví dụ các lần đo; bộ tính dùng cả danh sách.
              </p>
            )}
          </div>
        ))}
        <button
          className={`${button} mt-2`}
          disabled={proposal.variables.length >= 12}
          onClick={() => change("variables", [...proposal.variables, { key: "", label: "", unit: "" }])}
        >
          + Thêm biến
        </button>
      </section>

      <section id={stepId("dieu-kien")} className="space-y-2">
        <StepTitle n={4} title="Điều kiện áp dụng" done={steps[3].done} />
        <p className="text-[14px] text-secondary">Ghi ngắn gọn khi nào được dùng công thức. Người tính phải tick xác nhận từng điều kiện trước khi tính.</p>
        {proposal.conditions.map((c, index) => (
          <div key={index} className="flex gap-2">
            <input
              aria-label={`Điều kiện ${index + 1}`}
              className={field}
              style={need(!c.label.trim())}
              placeholder="Ví dụ: Đọc đủ 5 lần tại mỗi điểm kiểm tra, sau khi thiết bị đã ổn định"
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

      <section id={stepId("ca-kiem-tra")} className="space-y-2">
        <StepTitle n={5} title="Ca kiểm tra (đối chứng)" done={steps[4].done} />
        <p className="text-[14px] text-secondary">
          Nhập một bộ số liệu và kết quả bạn <strong>tự tính tay</strong> (hoặc lấy ví dụ có sẵn trong tài liệu). Khi duyệt, hệ thống tính lại bằng cách tính ở
          bước 2; khác kết quả thì không cho duyệt, để tránh duyệt nhầm cách tính sai.
        </p>
        {proposal.test_cases.length === 0 && (
          <button className={primaryButton} disabled={!proposal.variables.length} onClick={addCase}>
            + Nhập ca kiểm tra
          </button>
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
                Kết quả tự tính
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
        {proposal.test_cases.length > 0 && (
          <button className={button} disabled={proposal.test_cases.length >= 10} onClick={addCase}>
            + Thêm ca kiểm tra
          </button>
        )}
      </section>

      <details open={advanced} onToggle={(e) => setAdvanced(e.currentTarget.open)} className="rounded-[10px] border border-line px-3 py-2">
        <summary className="cursor-pointer font-semibold">
          Nâng cao (không bắt buộc) <span className="font-normal text-secondary">· kiểu đại lượng, số lượng giá trị, giới hạn tối thiểu/tối đa</span>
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
        <span className="text-[14px] text-secondary">
          {steps.every((s) => s.done)
            ? "Đủ 5 bước: lưu lại, rồi đối chiếu tài liệu gốc và bấm Duyệt."
            : "Lưu được cả khi chưa đủ bước; công thức chỉ duyệt được khi đủ 5 bước."}
        </span>
        {draft.status === "approved" && dirty && (
          <span className="text-xs" style={{ color: COLOR.warning }}>
            Lưu sẽ thu hồi duyệt, công thức cần được duyệt lại.
          </span>
        )}
      </div>
    </fieldset>
  );
}

function StepTitle({ n, title, done }: { n: number; title: string; done: boolean }) {
  return (
    <h4 className="flex items-center gap-2 font-semibold" style={done ? { color: COLOR.success } : undefined}>
      <span
        aria-hidden
        className="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[13px] text-white"
        style={{ background: done ? COLOR.success : COLOR.warning }}
      >
        {done ? "✓" : n}
      </span>
      Bước {n}. {title}
      <span className="sr-only">{done ? "(đã xong)" : "(chưa xong)"}</span>
    </h4>
  );
}

/** Danh sách kiểm tra ở đầu form: cán bộ kỹ thuật thấy ngay còn thiếu bước nào để công thức dùng được. */
function Checklist({ steps, onGo }: { steps: ReadyStep[]; onGo: (id: string) => void }) {
  const done = steps.filter((s) => s.done).length;
  const all = done === steps.length;
  return (
    <div className={notice} style={all ? tone.approved : tone.pending_review} role="status">
      <strong>
        {all ? "Đã đủ 5 bước: công thức sẵn sàng để duyệt." : `Để công thức dùng được để tính, cần xong 5 bước (đã xong ${done}/${steps.length}):`}
      </strong>
      <ol className="mt-1 grid gap-0.5">
        {steps.map((s, i) => (
          <li key={s.id}>
            <button
              type="button"
              className={`text-left hover:underline ${s.done ? "font-medium" : ""}`}
              style={s.done ? { color: COLOR.success } : undefined}
              onClick={() => onGo(s.id)}
            >
              {s.done ? "✓" : "○"} Bước {i + 1}. {s.title}
              {!s.done && <span className="text-secondary"> · {s.hint}</span>}
            </button>
          </li>
        ))}
      </ol>
    </div>
  );
}
