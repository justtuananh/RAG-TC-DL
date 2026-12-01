import { IcChevronDown, IcChevronUp } from "../../common/icons";
import { FAQS } from "../faqs";
import { SectionHead } from "../parts";

export default function HoiDapThuongGap({ open, onToggle }: { open: number; onToggle: (i: number) => void }) {
  return (
    <>
      <SectionHead title="Câu hỏi thường gặp" audience={["all"]}>
        Các tình huống hay gặp và cách xử lý.
      </SectionHead>
      <div className="grid items-start gap-3 xl:col-span-2 xl:grid-cols-2">
        {FAQS.map((f, i) => {
          const isOpen = open === i;
          return (
            <div key={f.q} className="overflow-hidden rounded-[12px] border border-line bg-surface">
              <button aria-expanded={isOpen} onClick={() => onToggle(i)} className="flex w-full items-center justify-between gap-3 px-4 py-3.5 text-left">
                <span className="text-[16px] font-semibold text-on-surface">{f.q}</span>
                {isOpen ? <IcChevronUp size={17} className="shrink-0 text-brand" /> : <IcChevronDown size={17} className="shrink-0 text-icon-muted" />}
              </button>
              {isOpen && <div className="px-4 pb-4 text-[15.5px] leading-relaxed text-secondary">{f.a}</div>}
            </div>
          );
        })}
      </div>
    </>
  );
}
