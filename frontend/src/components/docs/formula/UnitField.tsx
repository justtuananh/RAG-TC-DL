import { useState } from "react";
import { COLOR } from "../../../theme";
import { field } from "./shared";

const OTHER = "__khac__";

/**
 * Chọn đơn vị từ danh sách, hoặc "Khác…" để tự nhập khi danh sách thiếu (vòng/phút, N.m, Ω...).
 * Đơn vị tự nhập không quy đổi được: khi tính, số liệu phải nhập đúng đơn vị đó.
 */
export default function UnitField({
  value,
  units,
  onChange,
  label,
  empty = false,
}: {
  value: string;
  units: string[];
  onChange: (unit: string) => void;
  label: string;
  empty?: boolean;
}) {
  const custom = value !== "" && !units.includes(value);
  const [typing, setTyping] = useState(custom);
  const style = empty ? { borderColor: COLOR.warningBorder, background: COLOR.warningBg } : undefined;

  if (typing || custom)
    return (
      <span className="flex items-center gap-1">
        <input
          aria-label={label}
          className={field}
          style={style}
          value={value}
          maxLength={20}
          placeholder="Nhập đơn vị"
          title="Đơn vị tự nhập không quy đổi được: số liệu phải nhập đúng đơn vị này."
          onChange={(e) => onChange(e.target.value.replace(/\s/g, ""))}
        />
        <button
          type="button"
          className="mt-1 shrink-0 text-[13px] text-secondary underline"
          title="Chọn từ danh sách đơn vị"
          onClick={() => {
            setTyping(false);
            if (custom) onChange("");
          }}
        >
          Danh sách
        </button>
      </span>
    );
  return (
    <select
      aria-label={label}
      className={field}
      style={style}
      value={value}
      onChange={(e) => {
        if (e.target.value === OTHER) setTyping(true);
        else onChange(e.target.value);
      }}
    >
      <option value="">{empty ? "Cần chọn đơn vị" : "Chọn đơn vị"}</option>
      {units.map((u) => (
        <option key={u}>{u}</option>
      ))}
      <option value={OTHER}>Khác (tự nhập)…</option>
    </select>
  );
}
