import type { ReactNode } from "react";
import { notice, tone } from "./shared";

export default function ErrorNote({ children }: { children: ReactNode }) {
  return (
    <p role="alert" className={`${notice} whitespace-pre-wrap`} style={tone.rejected}>
      {children}
    </p>
  );
}
