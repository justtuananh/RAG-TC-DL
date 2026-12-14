import { useCallback, useEffect, useState } from "react";
import type { DocItem } from "../../types";
import { COLOR, RADIUS } from "../../theme";
import {
  addAlias,
  decideAliases,
  decideFact,
  editFact,
  getAliases,
  getFacts,
  getProcedures,
  getReports,
  importKb,
  type KbAlias,
  type KbFact,
  type KbProcedure,
  type KbReport,
  type KbStatus,
} from "../../services/kbApi";

const button =
  "min-h-9 border border-line rounded-lg px-3 py-1.5 bg-surface font-sans text-[14.5px] font-semibold text-secondary transition-colors hover:border-brand hover:text-brand focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand disabled:opacity-40 disabled:cursor-not-allowed";
const primary =
  "min-h-9 border border-brand rounded-lg px-3 py-1.5 bg-brand font-sans text-[14.5px] font-semibold text-on-primary hover:bg-brand-dark disabled:opacity-40 disabled:cursor-not-allowed";
const field =
  "block w-full min-w-0 mt-1 border border-line rounded-lg px-3 py-2 text-[15px] font-sans font-normal text-on-surface bg-surface outline-none focus:border-brand";
const card = "min-w-0 border border-line bg-surface rounded-[14px] p-4";

const STATUS: Record<KbStatus, { label: string; color: string; background: string }> = {
  draft: { label: "Bản nháp", color: COLOR.neutral, background: COLOR.neutralBg },
  review: { label: "Chờ duyệt", color: COLOR.warning, background: COLOR.warningBg },
  approved: { label: "Đã duyệt", color: COLOR.success, background: COLOR.successBg },
  returned: { label: "Trả lại", color: COLOR.danger, background: COLOR.dangerBg },
};

function Badge({ status }: { status: KbStatus }) {
  const s = STATUS[status];
  return (
    <span className="inline-flex px-2 py-0.5 text-[12.5px] font-semibold whitespace-nowrap" style={{ ...s, borderRadius: RADIUS.pill }}>
      {s.label}
    </span>
  );
}

type Run = (action: () => Promise<unknown>, done: string) => Promise<void>;

function Aliases({ procedure, target, aliases, busy, run }: { procedure: string; target: string; aliases: KbAlias[]; busy: boolean; run: Run }) {
  const [phrase, setPhrase] = useState("");
  const pending = aliases.filter((a) => a.status !== "approved").map((a) => a.id);
  return (
    <div className="mt-3">
      <div className="text-[13.5px] font-semibold text-secondary">Cách hỏi</div>
      <ul className="flex flex-wrap gap-1.5 mt-1 list-none p-0">
        {aliases.map((a) => (
          <li key={a.id} className="inline-flex items-center gap-1.5 border border-line rounded-full px-2.5 py-0.5 text-[13.5px]">
            {a.phrase} <Badge status={a.status} />
            {a.status !== "returned" && (
              <button
                aria-label={`Trả lại cách hỏi ${a.phrase}`}
                title="Không dùng cách hỏi này"
                className="border-none bg-transparent cursor-pointer text-icon-muted hover:text-error"
                disabled={busy}
                onClick={() => run(() => decideAliases("return", [a.id]), "Đã trả lại cách hỏi.")}
              >
                ×
              </button>
            )}
          </li>
        ))}
      </ul>
      <div className="flex flex-wrap gap-2 mt-2">
        {pending.length > 0 && (
          <button className={button} disabled={busy} onClick={() => run(() => decideAliases("approve", pending), `Đã duyệt ${pending.length} cách hỏi.`)}>
            Duyệt {pending.length} cách hỏi
          </button>
        )}
        <input
          aria-label={`Thêm cách hỏi cho ${target}`}
          className={`${field} !mt-0 !w-auto flex-1`}
          placeholder="Thêm cách hỏi…"
          value={phrase}
          onChange={(e) => setPhrase(e.target.value)}
        />
        <button
          className={button}
          disabled={busy || phrase.trim().length < 2}
          onClick={() =>
            run(async () => {
              await addAlias(procedure, phrase.trim(), target);
              setPhrase("");
            }, "Đã thêm cách hỏi (chờ duyệt).")
          }
        >
          Thêm
        </button>
      </div>
    </div>
  );
}

function FactCard({ fact, aliases, busy, run }: { fact: KbFact; aliases: KbAlias[]; busy: boolean; run: Run }) {
  const [tpl, setTpl] = useState(fact.answer_tpl);
  const [quote, setQuote] = useState(fact.quote);
  const [ref, setRef] = useState(fact.source_ref);
  const [note, setNote] = useState(fact.review_note);
  const dirty = tpl !== fact.answer_tpl || quote !== fact.quote || ref !== fact.source_ref;

  return (
    <article className={card} aria-label={`Dòng ${fact.fact_id}`}>
      <div className="flex flex-wrap items-center gap-2">
        <h3 className="text-[15.5px] font-bold">
          {fact.fact_id} · {fact.param}
        </h3>
        <Badge status={fact.status} />
        <span className="text-[13px] text-secondary">
          phiên bản {fact.version}
          {fact.edited_by ? ` · sửa: ${fact.edited_by}` : ""}
          {fact.reviewed_by ? ` · duyệt: ${fact.reviewed_by}` : ""}
        </span>
      </div>
      {fact.problems.length > 0 && (
        <ul role="alert" className="mt-2 mb-0 pl-5 text-[14px]" style={{ color: COLOR.danger }}>
          {fact.problems.map((p) => (
            <li key={p}>{p}</li>
          ))}
        </ul>
      )}
      <div className="grid gap-3 xl:grid-cols-2 mt-2 items-start">
        <div>
          <label className="block text-[13.5px] font-semibold text-secondary">
            Câu trả lời mẫu
            <textarea className={field} rows={4} value={tpl} onChange={(e) => setTpl(e.target.value)} />
          </label>
          <label className="block mt-2 text-[13.5px] font-semibold text-secondary">
            Mục nguồn
            <input className={field} value={ref} onChange={(e) => setRef(e.target.value)} />
          </label>
          <label className="block mt-2 text-[13.5px] font-semibold text-secondary">
            Nguyên văn
            <textarea className={field} rows={3} value={quote} onChange={(e) => setQuote(e.target.value)} />
          </label>
        </div>
        <div>
          <div className="text-[13.5px] font-semibold text-secondary">Đoạn gốc trong tài liệu</div>
          <pre className="mt-1 p-3 rounded-lg border border-line text-[13.5px] whitespace-pre-wrap font-sans max-h-[260px] overflow-auto">
            {fact.excerpt || "Không tìm thấy đoạn nguyên văn trong tài liệu."}
          </pre>
          {fact.lookup.length > 0 && (
            <details className="mt-2 text-[13.5px]">
              <summary className="cursor-pointer font-semibold text-secondary">Bảng tra ({fact.lookup.length} ô)</summary>
              <ul className="pl-5">
                {fact.lookup.map((r, i) => (
                  <li key={i}>
                    {r.source_cell}: <b>{r.value}</b> {r.unit}
                  </li>
                ))}
              </ul>
            </details>
          )}
        </div>
      </div>
      <label className="block mt-2 text-[13.5px] font-semibold text-secondary">
        Ghi chú duyệt
        <input className={field} value={note} onChange={(e) => setNote(e.target.value)} />
      </label>
      <div className="flex flex-wrap gap-2 mt-2">
        <button
          className={button}
          disabled={busy || !dirty}
          onClick={() => run(() => editFact(fact.fact_id, { answer_tpl: tpl, quote, source_ref: ref }), `Đã lưu ${fact.fact_id}, chờ duyệt.`)}
        >
          Lưu
        </button>
        <button
          className={primary}
          disabled={busy || dirty || fact.problems.length > 0 || fact.status === "approved"}
          onClick={() => run(() => decideFact(fact.fact_id, "approve", fact.version, note), `Đã duyệt ${fact.fact_id}.`)}
        >
          Duyệt
        </button>
        <button
          className={button}
          disabled={busy || dirty || fact.status === "returned"}
          onClick={() => run(() => decideFact(fact.fact_id, "return", fact.version, note), `Đã trả lại ${fact.fact_id}.`)}
        >
          Trả lại
        </button>
      </div>
      <Aliases procedure={fact.procedure} target={fact.group || fact.fact_id} aliases={aliases} busy={busy} run={run} />
    </article>
  );
}

/** Trang duyệt bảng tri thức: nạp Sheet, đối chiếu từng dòng với đoạn gốc, duyệt cách hỏi, xem báo sai. */
export default function KbReviewPanel({ documents, onClose }: { documents: DocItem[]; onClose: () => void }) {
  const [procedures, setProcedures] = useState<KbProcedure[]>([]);
  const [enabled, setEnabled] = useState(false);
  const [procedure, setProcedure] = useState("");
  const [facts, setFacts] = useState<KbFact[]>([]);
  const [aliases, setAliases] = useState<KbAlias[]>([]);
  const [reports, setReports] = useState<KbReport[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [stem, setStem] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const load = useCallback(async (wanted: string) => {
    const [list, reported] = await Promise.all([getProcedures(), getReports()]);
    setProcedures(list.procedures);
    setEnabled(list.enabled);
    setReports(reported);
    const current = wanted || list.procedures[0]?.procedure || "";
    setProcedure(current);
    if (!current) return;
    const [rows, phrases] = await Promise.all([getFacts(current), getAliases(current)]);
    setFacts(rows);
    setAliases(phrases);
  }, []);

  const fail = (e: unknown) => setError(e instanceof Error ? e.message : "Thao tác thất bại.");

  useEffect(() => {
    load("").catch(fail);
  }, [load]);

  const run: Run = async (action, done) => {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await action();
      await load(procedure);
      setMessage(done);
    } catch (e) {
      fail(e);
    } finally {
      setBusy(false);
    }
  };

  const summary = procedures.find((p) => p.procedure === procedure);
  const isSheet = !!file && file.name.toLowerCase().endsWith(".xlsx");

  return (
    <section aria-label="Bảng tri thức" className="flex flex-col gap-3 font-sans text-[15px] text-on-surface [overflow-wrap:anywhere]">
      <div className={card}>
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="text-[17px] font-bold">Bảng tri thức</h2>
          <span className="text-[13.5px] text-secondary">{enabled ? "Chat đang dùng bảng." : "Chat chưa dùng bảng (đang tắt trên máy chủ)."}</span>
          <span className="flex-1" />
          <button className={button} onClick={onClose}>
            Đóng
          </button>
        </div>
        <div className="flex flex-wrap items-end gap-2 mt-3">
          <label className="text-[13.5px] font-semibold text-secondary">
            Tệp bảng (.xlsx, .json)
            <input type="file" accept=".xlsx,.json" className={field} onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
          </label>
          {isSheet && (
            <label className="text-[13.5px] font-semibold text-secondary">
              Tài liệu nguồn
              <select className={field} value={stem} onChange={(e) => setStem(e.target.value)}>
                <option value="">Chọn tài liệu…</option>
                {documents
                  .filter((d) => d.status === "ready")
                  .map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name}
                    </option>
                  ))}
              </select>
            </label>
          )}
          <button
            className={primary}
            disabled={busy || !file || (isSheet && !stem)}
            onClick={() => file && run(() => importKb(file, stem), "Đã nhập bảng. Dòng mới và dòng đổi nội dung cần được duyệt.")}
          >
            Nhập
          </button>
        </div>
      </div>

      {error && (
        <p role="alert" className="m-0 rounded-[10px] px-3 py-2" style={{ color: COLOR.danger, background: COLOR.dangerBg }}>
          {error}
        </p>
      )}
      {message && (
        <p role="status" className="m-0 rounded-[10px] px-3 py-2" style={{ color: COLOR.success, background: COLOR.successBg }}>
          {message}
        </p>
      )}

      {reports.length > 0 && (
        <details className={card}>
          <summary className="cursor-pointer font-bold">Báo sai ({reports.length})</summary>
          <ul className="pl-5">
            {reports.map((r) => (
              <li key={r.id}>
                <b>{r.question || "(không lưu câu hỏi)"}</b> — {r.route}
                {r.facts.length > 0 ? ` (${r.facts.map((f) => f.id).join(", ")})` : ""} · {r.reporter}
                {r.note ? `: ${r.note}` : ""}
              </li>
            ))}
          </ul>
        </details>
      )}

      {procedures.length === 0 ? (
        <p className="text-secondary">Chưa có bảng tri thức nào. Nạp Sheet của một quy trình để bắt đầu.</p>
      ) : (
        <div className={card}>
          <label className="text-[13.5px] font-semibold text-secondary">
            Quy trình
            <select className={field} value={procedure} onChange={(e) => load(e.target.value).catch(fail)}>
              {procedures.map((p) => (
                <option key={p.procedure} value={p.procedure}>
                  {p.procedure}
                </option>
              ))}
            </select>
          </label>
          {summary && (
            <p className="text-[14px] text-secondary mb-0">
              {summary.counts.approved} đã duyệt · {summary.counts.review} chờ duyệt · {summary.counts.draft} nháp · {summary.counts.returned} trả lại
              {summary.stale ? " · Tài liệu nguồn đã đổi hoặc không còn." : ""}
            </p>
          )}
          <Aliases procedure={procedure} target={procedure} aliases={aliases.filter((a) => a.kind === "procedure")} busy={busy} run={run} />
        </div>
      )}

      {facts.map((f) => (
        <FactCard key={`${f.fact_id}:${f.version}:${f.status}`} fact={f} aliases={aliases.filter((a) => a.target === (f.group || f.fact_id))} busy={busy} run={run} />
      ))}
    </section>
  );
}
