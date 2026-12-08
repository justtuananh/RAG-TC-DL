// Lớp Tailwind dùng chung cho tab Quản trị.

export const button =
  "inline-flex items-center justify-center gap-1.5 h-9 border rounded-lg px-3 font-sans text-[14.5px] font-semibold whitespace-nowrap transition-colors cursor-pointer focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand disabled:opacity-40 disabled:cursor-not-allowed";
export const primaryButton = `${button} border-brand bg-brand text-on-primary hover:bg-brand-dark hover:border-brand-dark`;
export const ghostButton = `${button} border-line-strong bg-surface text-on-surface hover:bg-surface-container-low`;
export const dangerButton = `${button} border-danger-border bg-surface text-error hover:bg-error-container`;

export const input =
  "h-10 w-full min-w-0 rounded-lg border border-line-strong bg-surface px-3 font-sans text-[15px] text-on-surface placeholder:text-outline focus:border-brand focus:outline-none focus:ring-2 focus:ring-primary-container disabled:bg-surface-container-low";

export const label = "grid gap-1 text-[14px] font-semibold text-secondary";
