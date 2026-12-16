import { useCallback, useEffect, useRef, useState } from "react";
import { dismissFormulaDraft, generateFormulaDrafts, listFormulaDrafts, machineCheckDocument } from "../../services/formulaApi";
import type { FormulaDraft } from "../../services/formulaApi";
import { getToken, userFromToken } from "../../services/auth";
import type { UserRole } from "../../types";
import FormulaMath from "./formula/FormulaMath";
import FormulaView from "./formula/FormulaView";
import ErrorNote from "./formula/ErrorNote";
import { button, dismissed, field, labels, notice, permissionsFor, shortTitle, symbolOnly, tone } from "./formula/shared";

type Filter = FormulaDraft["status"] | "all";

/** Quản trị mở vào việc cần làm (chờ duyệt); người xem thấy công thức đã duyệt. */
const initialFilter = (drafts: FormulaDraft[], reviewing: boolean): Filter =>
  reviewing && drafts.some((d) => d.status === "pending_review") ? "pending_review" : "approved";

export default function FormulaReviewPanel({
  documentId,
  isDocx,
  role,
  focusId,
  onDirtyChange,
}: {
  documentId: string;
  isDocx: boolean;
  role?: UserRole | null;
  /** Bản nháp mở sẵn khi vào từ link "#cong-thuc/..." trong chat. */
  focusId?: string;
  onDirtyChange?: (dirty: boolean) => void;
}) {
  const user = userFromToken(getToken());
  const can = permissionsFor(role ?? user?.role);
  const reviewing = can.edit || can.approve;
  // Người duyệt ghi vào hồ sơ là tài khoản đang đăng nhập; máy chủ tự lấy từ token.
  const reviewer = user?.username ?? "";

  const [drafts, setDrafts] = useState<FormulaDraft[]>([]);
  const [units, setUnits] = useState<string[]>([]);
  const [activeId, setActiveId] = useState("");
  const [filter, setFilter] = useState<Filter>("approved");
  const [query, setQuery] = useState("");
  const [busy, setBusy] = useState(false);
  const [editorBusy, setEditorBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [dirty, setDirty] = useState(false);
  const [version, setVersion] = useState(0);
  // Cuộn tới công thức được liên kết đúng một lần, không cuộn lại mỗi lần render khi đang sửa.
  const scrolledToFocus = useRef(false);
  const scrollToFocus = useCallback((el: HTMLLIElement | null) => {
    if (!el || scrolledToFocus.current) return;
    scrolledToFocus.current = true;
    // Chỉ cuộn khung chứa danh sách; scrollIntoView cuộn cả trang và đẩy mất thanh đầu trang.
    let box = el.parentElement;
    while (box && !/(auto|scroll)/.test(getComputedStyle(box).overflowY)) box = box.parentElement;
    if (box) box.scrollTop += el.getBoundingClientRect().top - box.getBoundingClientRect().top;
  }, []);

  const reportDirty = useCallback(
    (value: boolean) => {
      setDirty(value);
      onDirtyChange?.(value);
    },
    [onDirtyChange],
  );
  useEffect(() => {
    if (!dirty) return;
    const warn = (event: BeforeUnloadEvent) => {
      event.preventDefault();
      event.returnValue = "";
    };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);
  const mayDiscard = () => !dirty || window.confirm("Có chỉnh sửa chưa lưu. Bỏ các chỉnh sửa này để tiếp tục?");

  const show = useCallback(
    (list: FormulaDraft[], keepFilter: boolean) => {
      const nextFilter = keepFilter ? filter : initialFilter(list, reviewing);
      setDrafts(list);
      setFilter(nextFilter);
      setActiveId((id) => (keepFilter && list.some((d) => d.id === id) ? id : (list.find((d) => nextFilter === "all" || d.status === nextFilter)?.id ?? "")));
    },
    [filter, reviewing],
  );

  useEffect(() => {
    let live = true;
    listFormulaDrafts(documentId)
      .then((data) => {
        if (!live) return;
        setUnits(data.units);
        show(data.drafts, false);
        if (!focusId) return;
        const focus = data.drafts.find((d) => d.id === focusId);
        if (focus) {
          setFilter(focus.status);
          setActiveId(focus.id);
        } else {
          setError("Không tìm thấy công thức được liên kết: có thể tài liệu đã được thay bản mới hoặc bị xoá.");
        }
      })
      .catch((e) => live && setError(e instanceof Error ? e.message : "Không tải được danh sách công thức."))
      .finally(() => live && setLoading(false));
    return () => {
      live = false;
    };
    // Chỉ tải lại khi đổi tài liệu; `show` đổi theo bộ lọc nhưng không cần gọi lại API.
    // focusId cố định suốt vòng đời panel (DocsTab dựng lại panel khi mở link khác).
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [documentId]);

  async function reload(generate: boolean, check = false) {
    if (editorBusy || !mayDiscard()) return;
    setBusy(true);
    setError("");
    setMessage("");
    try {
      if (check) {
        const result = await machineCheckDocument(documentId);
        setMessage(`Kiểm máy: ${result.passed}/${result.total} bản nháp đạt. Đạt kiểm máy chưa phải là được duyệt.`);
      }
      if (generate) {
        const result = await generateFormulaDrafts(documentId);
        setMessage(`Đã tạo ${result.created} bản nháp mới từ ${result.candidates} công thức. Bản nháp và quyết định đã có được giữ nguyên.`);
      }
      const data = await listFormulaDrafts(documentId);
      setUnits(data.units);
      show(data.drafts, true);
      reportDirty(false);
      setVersion((v) => v + 1);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Không tải được danh sách công thức.");
    } finally {
      setBusy(false);
    }
  }

  function select(id: string) {
    if (busy || editorBusy) return;
    if (id === activeId) {
      if (mayDiscard()) {
        reportDirty(false);
        setActiveId("");
      }
      return;
    }
    if (!mayDiscard()) return;
    reportDirty(false);
    setActiveId(id);
  }

  async function dismissMany(list: FormulaDraft[]) {
    setBusy(true);
    setError("");
    setMessage("");
    let done = 0;
    try {
      for (const d of list) {
        const value = await dismissFormulaDraft(d);
        done += 1;
        setDrafts((all) => all.map((x) => (x.id === value.id ? value : x)));
      }
      setMessage(`Đã bỏ qua ${done} công thức. Xem lại ở bộ lọc "Từ chối / bỏ qua"; mở từng công thức để khôi phục nếu cần.`);
    } catch (e) {
      setError(`Đã bỏ qua ${done} công thức, sau đó lỗi: ${e instanceof Error ? e.message : "không rõ"}`);
    } finally {
      setBusy(false);
    }
  }
  function dismissOne(d: FormulaDraft) {
    if (busy || editorBusy || (d.id === activeId && !mayDiscard())) return;
    if (!window.confirm(`Bỏ qua ${d.source.fid}? Công thức chuyển sang "Từ chối / bỏ qua"; có thể khôi phục lại sau.`)) return;
    if (d.id === activeId) reportDirty(false);
    void dismissMany([d]);
  }
  const symbolDrafts = drafts.filter((d) => d.status === "pending_review" && symbolOnly(d));
  function dismissSymbols() {
    if (!symbolDrafts.length || editorBusy || !mayDiscard()) return;
    if (!window.confirm(`Bỏ qua ${symbolDrafts.length} công thức chỉ là ký hiệu (không có dấu "=")? Có thể khôi phục từng công thức sau.`)) return;
    reportDirty(false);
    void dismissMany(symbolDrafts);
  }
  // Đơn vị đã dùng trong tài liệu (kể cả đơn vị tự nhập) cũng có trong danh sách chọn.
  const allUnits = [...new Set([...units, ...drafts.flatMap((d) => [d.proposal.unit, ...d.proposal.variables.map((v) => v.unit)])])].filter(Boolean).sort();

  const count = (status: Filter) => (status === "all" ? drafts.length : drafts.filter((d) => d.status === status).length);
  const needle = query.trim().toLowerCase();
  // Công thức đang mở luôn hiện, kể cả khi vừa duyệt xong và không còn khớp bộ lọc.
  const visible = drafts.filter(
    (d) =>
      d.id === activeId || ((filter === "all" || d.status === filter) && (!needle || `${d.source.fid} ${d.proposal.title}`.toLowerCase().includes(needle))),
  );

  return (
    <section aria-label="Công thức" className="p-4 sm:p-5 font-sans text-[15px] leading-relaxed text-on-surface bg-background [overflow-wrap:anywhere]">
      <div className="flex flex-wrap items-center gap-2 mb-3">
        <h2 className="text-[17px] font-bold mr-auto">Công thức ({count(reviewing ? "all" : "approved")})</h2>
        <input
          aria-label="Tìm công thức"
          type="search"
          placeholder="Tìm theo mã hoặc tên"
          className={`${field} !mt-0 !w-52`}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        {reviewing && (
          <select
            aria-label="Lọc trạng thái công thức"
            className={`${field} !mt-0 !w-auto`}
            value={filter}
            onChange={(e) => setFilter(e.target.value as Filter)}
          >
            {(Object.keys(labels) as Filter[]).map((key) => (
              <option key={key} value={key}>
                {labels[key as FormulaDraft["status"]]} ({count(key)})
              </option>
            ))}
            <option value="all">Tất cả ({drafts.length})</option>
          </select>
        )}
        <a
          href="#huong-dan/cong-thuc"
          className="text-[14.5px] text-brand underline"
          title="Hướng dẫn rà soát và phê duyệt công thức"
          // Bấm lại khi địa chỉ đã là #huong-dan/... thì trình duyệt không phát hashchange: tự phát.
          onClick={() => window.location.hash === "#huong-dan/cong-thuc" && window.dispatchEvent(new HashChangeEvent("hashchange"))}
        >
          Hướng dẫn
        </a>
        <details className="relative">
          <summary aria-label="Thao tác khác" className={`${button} list-none cursor-pointer`}>
            ⋯
          </summary>
          <div className="absolute right-0 z-10 mt-1 grid gap-1 min-w-52 rounded-[10px] border border-line bg-surface p-1 shadow">
            {can.edit && (
              <button className={`${button} justify-start border-transparent`} disabled={busy || editorBusy || loading || !isDocx} onClick={() => reload(true)}>
                {busy ? "Đang xử lý…" : "Tạo bản nháp từ DOCX"}
              </button>
            )}
            {can.edit && (
              <button className={`${button} justify-start border-transparent`} disabled={busy || editorBusy || loading} onClick={() => reload(false, true)}>
                Kiểm máy các bản nháp
              </button>
            )}
            <button className={`${button} justify-start border-transparent`} disabled={busy || editorBusy || loading} onClick={() => reload(false)}>
              Tải lại danh sách
            </button>
            {reviewing && (
              <button
                className={`${button} justify-start border-transparent`}
                disabled={busy || editorBusy || loading || !symbolDrafts.length}
                onClick={dismissSymbols}
              >
                Bỏ qua các công thức chỉ là ký hiệu ({symbolDrafts.length})
              </button>
            )}
          </div>
        </details>
      </div>

      {!isDocx && can.edit && <p className="text-secondary mb-2">Hiện chỉ tạo được bản nháp công thức từ DOCX.</p>}
      {error && <ErrorNote>{error}</ErrorNote>}
      {message && (
        <p role="status" className={`${notice} mb-3`} style={tone.approved}>
          {message}
        </p>
      )}
      {loading && <p role="status">Đang tải công thức…</p>}
      {!loading && !drafts.length && !error && (
        <p className="py-6 text-secondary">
          Chưa có bản nháp công thức.{can.edit && " Tài liệu DOCX mới được tạo bản nháp khi xử lý; với tài liệu đã có, chọn ⋯ → Tạo bản nháp từ DOCX."}
        </p>
      )}
      {!loading && drafts.length > 0 && !visible.length && <p className="py-6 text-secondary">Không có công thức nào khớp.</p>}

      <ul aria-label="Danh sách công thức" className="divide-y divide-line rounded-[14px] border border-line bg-surface overflow-hidden">
        {visible.map((d, i) => {
          const open = d.id === activeId;
          const section = d.source.section || "";
          // Công thức liền nhau cùng mục được gom dưới một tiêu đề mục: dòng chỉ còn mã, công thức, tên, trạng thái.
          const newGroup = i === 0 || (visible[i - 1].source.section || "") !== section;
          const title = shortTitle(d.proposal.title, d.source.fid);
          const ownTitle = title !== section && title !== d.source.fid ? title : "";
          return (
            <li key={d.id} className={open ? "bg-surface-container-low" : undefined} ref={open && d.id === focusId ? scrollToFocus : undefined}>
              {newGroup && (
                <div className="flex items-baseline gap-2 border-b border-line bg-surface-container-low px-4 py-1.5 text-[13px] text-secondary">
                  <span className="truncate font-semibold" title={section}>
                    {section || "Không rõ mục"}
                  </span>
                  <span className="shrink-0">· {visible.filter((x) => (x.source.section || "") === section).length} công thức</span>
                </div>
              )}
              <div className="flex items-stretch hover:bg-primary-container">
                <button
                  className="grid min-w-0 flex-1 grid-cols-[3.25rem_minmax(0,1fr)_minmax(0,1fr)_9.5rem] items-center gap-x-4 px-4 py-3 text-left disabled:cursor-not-allowed"
                  aria-expanded={open}
                  disabled={busy || editorBusy}
                  onClick={() => select(d.id)}
                >
                  <strong className="text-brand">{d.source.fid}</strong>
                  {/* Cột công thức rộng cố định để các dòng thẳng hàng; công thức dài bị mờ dần ở mép phải. */}
                  <span className="formula-row overflow-hidden whitespace-nowrap py-1 text-[22px] [mask-image:linear-gradient(to_right,black_85%,transparent)]">
                    {d.proposal.latex || d.source.latex ? (
                      <FormulaMath latex={d.proposal.latex ?? d.source.latex} />
                    ) : (
                      <em className="text-secondary text-[14px]">chưa đọc được</em>
                    )}
                  </span>
                  <span className="grid min-w-0 gap-0.5">
                    {ownTitle && (
                      <span className="truncate font-medium" title={d.proposal.title}>
                        {ownTitle}
                      </span>
                    )}
                    <span className="flex min-w-0 items-center gap-2 text-[13px] text-secondary">
                      <span data-status className="inline-flex shrink-0 items-center gap-1.5" style={{ color: tone[d.status].color }}>
                        <span aria-hidden className="h-2 w-2 rounded-full" style={{ background: tone[d.status].color }} />
                        {dismissed(d) ? "Đã bỏ qua" : labels[d.status]}
                      </span>
                      {/* Mục đã hiện ở tiêu đề nhóm; giữ cho trình đọc màn hình và bộ kiểm thử. */}
                      {section && (
                        <span data-section className="sr-only">
                          {section}
                        </span>
                      )}
                    </span>
                  </span>
                  <span className="flex shrink-0 items-center justify-end gap-2">
                    {symbolOnly(d) && d.status === "pending_review" && (
                      <span
                        className="rounded-full border border-line px-2 text-[13px] text-secondary"
                        title='Không có dấu "=": thường chỉ là ký hiệu nhắc lại'
                      >
                        chỉ là ký hiệu
                      </span>
                    )}
                    {d.proposal.unit && (
                      <span className="rounded-full border border-line px-2 text-[13px] text-secondary" title="Đơn vị kết quả">
                        {d.proposal.unit}
                      </span>
                    )}
                    <span aria-hidden className="w-3 text-icon-muted">
                      {open ? "▾" : "▸"}
                    </span>
                  </span>
                </button>
                {reviewing && d.status === "pending_review" ? (
                  <button
                    className="my-auto mr-2 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-[16px] text-icon-muted hover:bg-error-container hover:text-error disabled:opacity-40"
                    title={`Bỏ qua ${d.source.fid} (không cần tính)`}
                    aria-label={`Bỏ qua ${d.source.fid}`}
                    disabled={busy || editorBusy}
                    onClick={() => dismissOne(d)}
                  >
                    ✕
                  </button>
                ) : (
                  reviewing && <span aria-hidden className="mr-2 w-8 shrink-0" />
                )}
              </div>
              {open && (
                <FormulaView
                  key={`${d.id}:${d.revision}:${version}`}
                  draft={d}
                  units={allUnits}
                  can={can}
                  reviewer={reviewer}
                  locked={busy}
                  onUpdated={(value) => setDrafts((list) => list.map((x) => (x.id === value.id ? value : x)))}
                  onDirtyChange={reportDirty}
                  onBusyChange={setEditorBusy}
                />
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
