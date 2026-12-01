import type { ReactNode } from "react";

/** Đối tượng của một phần hướng dẫn (vai trò được làm việc đó). */
export type Audience = "all" | "technician" | "approver" | "admin";

const AUDIENCE_LABEL: Record<Audience, string> = {
  all: "Mọi người",
  technician: "Kỹ thuật viên",
  approver: "Người duyệt",
  admin: "Quản trị",
};

export function AudienceTags({ audience }: { audience: Audience[] }) {
  return (
    <span className="flex flex-wrap gap-1.5" aria-label="Dành cho">
      {audience.map((a) => (
        <span key={a} className="rounded-full border border-line bg-surface px-2.5 py-0.5 text-[13px] font-semibold text-secondary">
          {AUDIENCE_LABEL[a]}
        </span>
      ))}
    </span>
  );
}

/** Tiêu đề phần: tên, đối tượng, một câu giới thiệu. */
export function SectionHead({ title, audience, children }: { title: string; audience: Audience[]; children: ReactNode }) {
  return (
    <header className="mb-1 grid gap-2 xl:col-span-2">
      <h2 className="text-[24px] font-bold leading-tight text-on-surface">{title}</h2>
      <AudienceTags audience={audience} />
      <p className="max-w-[900px] text-[16px] leading-relaxed text-secondary">{children}</p>
    </header>
  );
}

/** Khối con có tiêu đề nhỏ. */
/** Khối nội dung dạng thẻ; màn hình rộng xếp 2 cột, `wide` chiếm cả hàng. */
export function Block({ title, children, id, wide }: { title: string; children: ReactNode; id?: string; wide?: boolean }) {
  return (
    <section id={id} className={`min-w-0 rounded-[14px] border border-line bg-surface p-5 shadow-sm ${wide ? "xl:col-span-2" : ""}`}>
      <h3 className="mb-2.5 text-[18px] font-bold text-on-surface">{title}</h3>
      <div className="grid gap-2.5 text-[15.5px] leading-relaxed text-secondary">{children}</div>
    </section>
  );
}

/** Danh sách bước đánh số. */
export function Steps({ children }: { children: ReactNode[] }) {
  return (
    <ol className="grid gap-2.5">
      {children.map((child, i) => (
        <li key={i} className="flex items-start gap-3">
          <span
            aria-hidden
            className="mt-0.5 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-primary-container text-[13.5px] font-bold text-brand-dark"
          >
            {i + 1}
          </span>
          <div className="min-w-0 flex-1">{child}</div>
        </li>
      ))}
    </ol>
  );
}

/** Danh sách gạch đầu dòng. */
export function Bullets({ children }: { children: ReactNode[] }) {
  return (
    <ul className="grid gap-1.5 pl-5 [list-style:disc] marker:text-brand">
      {children.map((child, i) => (
        <li key={i}>{child}</li>
      ))}
    </ul>
  );
}

/** Tên nút / mục trên giao diện, viết đúng như trên màn hình. */
export function Ui({ children }: { children: ReactNode }) {
  return <strong className="font-semibold text-brand-dark">{children}</strong>;
}

/** Câu hỏi mẫu gõ vào chat. */
export function Ask({ children }: { children: ReactNode }) {
  return <q className="rounded-md bg-surface-container-low px-1.5 py-0.5 text-on-surface [quotes:'“''”']">{children}</q>;
}

const NOTE_TONE = {
  tip: { border: "border-l-brand", bg: "bg-primary-container", label: "Mẹo" },
  warn: { border: "border-l-[#B45309]", bg: "bg-[#FFF7E6]", label: "Lưu ý" },
} as const;

export function Note({ kind = "tip", children }: { kind?: keyof typeof NOTE_TONE; children: ReactNode }) {
  const tone = NOTE_TONE[kind];
  return (
    <div className={`rounded-r-[10px] border-l-4 ${tone.border} ${tone.bg} px-4 py-2.5 text-[15px] leading-relaxed text-on-surface`}>
      <strong className="mr-1">{tone.label}:</strong>
      {children}
    </div>
  );
}

/** Khung minh hoạ giao diện thu nhỏ. */
export function Mock({ caption, children }: { caption: string; children: ReactNode }) {
  return (
    <figure className="my-1 grid gap-1.5">
      <div className="overflow-x-auto rounded-[12px] border border-line bg-surface p-3 shadow-sm">{children}</div>
      <figcaption className="text-[13.5px] text-icon-muted">{caption}</figcaption>
    </figure>
  );
}

/** Bảng hai cột hoặc nhiều cột đơn giản. */
export function Table({ head, rows }: { head: string[]; rows: ReactNode[][] }) {
  return (
    <div className="overflow-x-auto rounded-[12px] border border-line">
      <table className="w-full border-collapse text-left text-[15px]">
        <thead className="bg-surface-container-low text-on-surface">
          <tr>
            {head.map((h) => (
              <th key={h} className="px-3 py-2 font-semibold">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-line bg-surface">
          {rows.map((row, i) => (
            <tr key={i} className="align-top">
              {row.map((cell, j) => (
                <td key={j} className={`px-3 py-2 ${j === 0 ? "font-semibold text-on-surface whitespace-nowrap" : "text-secondary"}`}>
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
