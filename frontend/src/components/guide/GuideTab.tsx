import { useEffect, useRef, useState, type ReactNode } from "react";
import type { AppState } from "../../types";
import type { Actions } from "../../store/useAppStore";
import { IcArrowRight, IcChevronLeft } from "../common/icons";
import { GUIDE_HASH, PARTS } from "./guideParts";
import BatDau from "./sections/BatDau";
import HoiDap from "./sections/HoiDap";
import TinhToan from "./sections/TinhToan";
import TaiLieu from "./sections/TaiLieu";
import CongThuc from "./sections/CongThuc";
import HoiDapThuongGap from "./sections/HoiDapThuongGap";

function partFromHash(): string {
  try {
    const hash = window.location.hash;
    if (hash.startsWith(GUIDE_HASH)) {
      const id = decodeURIComponent(hash.slice(GUIDE_HASH.length));
      if (PARTS.some((p) => p.id === id)) return id;
    }
  } catch {
    /* môi trường không có location */
  }
  return PARTS[0].id;
}

export default function GuideTab({ state, actions }: { state: AppState; actions: Actions }) {
  const [current, setCurrent] = useState(partFromHash);
  const mainRef = useRef<HTMLElement>(null);
  const navRef = useRef<HTMLElement>(null);
  const index = Math.max(
    0,
    PARTS.findIndex((p) => p.id === current),
  );
  const part = PARTS[index];

  // Màn hình hẹp: mục lục là thanh cuộn ngang, đưa phần đang chọn vào tầm nhìn.
  useEffect(() => {
    // Chỉ cuộn ngang chính thanh mục lục (scrollIntoView kéo cả các khung cha theo, làm trang bị xê dịch).
    const list = navRef.current?.querySelector("ol");
    const item = list?.querySelector<HTMLElement>('[aria-current="page"]');
    if (!list || !item || list.scrollWidth <= list.clientWidth) return;
    const left = item.offsetLeft - list.offsetLeft;
    if (left < list.scrollLeft || left + item.offsetWidth > list.scrollLeft + list.clientWidth) {
      list.scrollTo?.({ left: left - 16, behavior: "smooth" });
    }
  }, [current]);

  useEffect(() => {
    const onHash = () => setCurrent(partFromHash());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  function open(id: string) {
    setCurrent(id);
    try {
      window.history.replaceState(null, "", GUIDE_HASH + id);
    } catch {
      /* bỏ qua */
    }
    mainRef.current?.scrollTo?.({ top: 0 });
  }

  let body: ReactNode;
  switch (part.id) {
    case "hoi-dap":
      body = <HoiDap examples={state.examples} actions={actions} />;
      break;
    case "tinh-toan":
      body = <TinhToan />;
      break;
    case "tai-lieu":
      body = <TaiLieu actions={actions} />;
      break;
    case "cong-thuc":
      body = <CongThuc />;
      break;
    case "cau-hoi":
      body = <HoiDapThuongGap open={state.faqOpen} onToggle={actions.toggleFaq} />;
      break;
    default:
      body = <BatDau />;
  }
  const prev = PARTS[index - 1];
  const next = PARTS[index + 1];

  return (
    <main ref={mainRef} className="min-h-0 flex-1 overflow-y-auto bg-background">
      <div className="mx-auto max-w-[1680px] px-4 pb-14 pt-6 sm:px-6">
        <h1 className="mb-1 text-[26px] font-bold text-on-surface">Hướng dẫn sử dụng</h1>
        <p className="mb-5 text-[16px] text-secondary">Chọn phần cần xem. Mỗi phần ghi rõ dành cho vai trò nào.</p>

        <div className="grid grid-cols-[minmax(0,1fr)] gap-6 md:grid-cols-[270px_minmax(0,1fr)]">
          <nav ref={navRef} aria-label="Các phần hướng dẫn" className="min-w-0 md:sticky md:top-0 md:self-start">
            <ol className="flex gap-2 overflow-x-auto pb-1 md:grid md:gap-1 md:overflow-visible md:pb-0">
              {PARTS.map((p, i) => {
                const active = p.id === part.id;
                return (
                  <li key={p.id} className="shrink-0">
                    <button
                      aria-current={active ? "page" : undefined}
                      onClick={() => open(p.id)}
                      className={`flex w-full items-start gap-2.5 rounded-[11px] border px-3 py-2.5 text-left transition-colors ${
                        active ? "border-brand bg-primary-container text-brand-dark" : "border-transparent text-on-surface hover:bg-surface-container-low"
                      }`}
                    >
                      <span className={`mt-1 ${active ? "text-brand" : "text-icon-muted"}`}>{p.icon}</span>
                      <span className="grid gap-0.5">
                        <span className="whitespace-nowrap text-[15.5px] font-semibold md:whitespace-normal">
                          {i + 1}. {p.title}
                        </span>
                        <span className="hidden text-[13.5px] text-secondary md:block">{p.desc}</span>
                      </span>
                    </button>
                  </li>
                );
              })}
            </ol>
          </nav>

          <article aria-label={part.title} className="min-w-0">
            <div className="grid grid-cols-[minmax(0,1fr)] gap-4 xl:grid-cols-2">{body}</div>
            <footer className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-line pt-4">
              {prev ? (
                <button onClick={() => open(prev.id)} className="inline-flex items-center gap-1.5 text-[15px] font-semibold text-brand hover:underline">
                  <IcChevronLeft size={16} /> {prev.title}
                </button>
              ) : (
                <span />
              )}
              {next && (
                <button onClick={() => open(next.id)} className="inline-flex items-center gap-1.5 text-[15px] font-semibold text-brand hover:underline">
                  Tiếp: {next.title} <IcArrowRight size={16} />
                </button>
              )}
            </footer>
          </article>
        </div>
      </div>
    </main>
  );
}
