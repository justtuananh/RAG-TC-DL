import { useEffect, useRef } from "react";
import type { AppState } from "../../types";
import type { Actions } from "../../store/useAppStore";
import { COLOR, SHADOW } from "../../theme";
import { IcBrand, IcCalculator, IcMessage, IcSend } from "../common/icons";
import ExportMenu from "./ExportMenu";
import MessageBubble from "./MessageBubble";
import ProcessSteps from "./ProcessSteps";

function offsetTopIn(el: HTMLElement, container: HTMLElement) {
  let y = 0;
  let n: HTMLElement | null = el;
  while (n && n !== container) {
    y += n.offsetTop || 0;
    n = n.offsetParent as HTMLElement | null;
  }
  return y;
}

const COMPOSER_MIN_PX = 46;
const COMPOSER_MAX_PX = 130;

/** Ô nhập cao theo nội dung, trong khoảng [46, 130] px. */
function autoGrow(el: HTMLTextAreaElement) {
  el.style.height = `${COMPOSER_MIN_PX}px`;
  // scrollHeight không gồm viền mà ô dùng border-box: thiếu viền thì nội dung tràn 2px và hiện thanh cuộn.
  const border = el.offsetHeight - el.clientHeight;
  const needed = el.scrollHeight + border;
  el.style.height = `${Math.min(needed, COMPOSER_MAX_PX)}px`;
  el.style.overflowY = needed > COMPOSER_MAX_PX ? "auto" : "hidden";
}

export default function ChatColumn({ state, actions }: { state: AppState; actions: Actions }) {
  const scrollRef = useRef<HTMLDivElement>(null);
  const pinRef = useRef<HTMLElement | null>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  // Ô nhập co giãn theo nội dung cả khi nội dung đổi từ store (gửi xong xoá trắng, câu hỏi mẫu).
  useEffect(() => {
    if (inputRef.current) autoGrow(inputRef.current);
  }, [state.input]);

  // Ghim câu hỏi lên đầu khung khi pinIndex đổi (đọc từ trên xuống)
  useEffect(() => {
    const c = scrollRef.current;
    const el = pinRef.current;
    if (c && el) c.scrollTo({ top: Math.max(0, offsetTopIn(el, c) - 14), behavior: "smooth" });
  }, [state.pinIndex, state.messages.length]);

  const firstUser = state.messages.find((m) => m.role === "user");
  const chatTitle = firstUser ? firstUser.text : "Hội thoại mới";
  const lastIdx = state.messages.length - 1;
  const canExport = state.messages.some((m) => m.role === "bot" && !!m.markdown && !m.streaming && !m.error);
  const canSend = !!state.input.trim() && !state.proc;

  return (
    <section style={{ flex: 1, minWidth: 0, display: "flex", flexDirection: "column", background: COLOR.surface }}>
      {/* header */}
      <div style={{ flexShrink: 0, height: 46, display: "flex", alignItems: "center", gap: 9, padding: "0 18px", borderBottom: `1px solid ${COLOR.border}` }}>
        <IcMessage size={15} style={{ color: COLOR.accent }} />
        <span style={{ fontWeight: 600, fontSize: "15.5px", color: COLOR.textSecondary, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
          {chatTitle}
        </span>
        {canExport && <ExportMenu onExport={(f) => void actions.exportChat(f)} />}
      </div>

      {/* scroll area */}
      <div
        ref={scrollRef}
        role="log"
        aria-live="polite"
        aria-label="Cuộc trò chuyện"
        style={{ flex: 1, overflowY: "auto", padding: "18px 22px 24px", display: "flex", flexDirection: "column", gap: 15, position: "relative" }}
      >
        {state.messages.length === 0 ? (
          <div style={{ margin: "auto", maxWidth: 430, textAlign: "center", padding: "24px 0" }}>
            <div
              style={{
                width: 56,
                height: 56,
                borderRadius: 9999,
                background: COLOR.accentSoft,
                border: `1px solid ${COLOR.border}`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                margin: "0 auto 15px",
              }}
            >
              <IcBrand size={28} style={{ color: COLOR.accent }} />
            </div>
            <div style={{ fontSize: "19.5px", fontWeight: 700, color: COLOR.textPrimary, marginBottom: 18 }}>Xin chào! Mình có thể giúp gì cho bạn?</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {state.examples.map((q, i) => (
                <button
                  key={i}
                  onClick={() => actions.askSample(q)}
                  className="text-left px-[15px] py-3 border border-line bg-surface-container-low rounded-[11px] font-sans text-[15.5px] text-secondary cursor-pointer leading-[1.5] hover:border-brand hover:bg-row-hover hover:text-brand-dark"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          state.messages.map((m, i) => (
            <MessageBubble
              key={i}
              message={m}
              index={i}
              isLast={i === lastIdx}
              proc={!!state.proc}
              steps={i === lastIdx && m.role === "bot" && m.streaming && m.markdown ? state.proc : null}
              actions={actions}
              pinnedRef={i === state.pinIndex ? (el) => (pinRef.current = el) : undefined}
            />
          ))
        )}

        {/* chưa có chữ nào → khung xử lý riêng; có chữ rồi thì các pha nằm ở đầu bong bóng trả lời */}
        {state.proc && !(state.messages[lastIdx]?.role === "bot" && state.messages[lastIdx]?.markdown) && <ProcessSteps proc={state.proc} />}
      </div>

      {/* composer */}
      <div style={{ flexShrink: 0, borderTop: `1px solid ${COLOR.border}`, padding: "12px 18px 14px" }}>
        <div style={{ display: "flex", gap: 9, alignItems: "flex-end" }}>
          <button
            type="button"
            onClick={() => actions.toggleCalcMode()}
            aria-pressed={state.calcMode}
            title={state.calcMode ? "Tắt chế độ Tính toán" : "Bật chế độ Tính toán: câu hỏi chỉ được tính bằng công thức đã duyệt"}
            style={{
              flexShrink: 0,
              height: 46,
              padding: "0 13px",
              borderRadius: 11,
              display: "flex",
              alignItems: "center",
              gap: 7,
              cursor: "pointer",
              whiteSpace: "nowrap",
              fontSize: "14px",
              fontWeight: 600,
              border: `1px solid ${state.calcMode ? COLOR.accent : COLOR.border}`,
              background: state.calcMode ? COLOR.accentSoft : COLOR.surface,
              color: state.calcMode ? COLOR.accent : COLOR.textSecondary,
            }}
          >
            <IcCalculator size={17} />
            Tính toán
          </button>
          <textarea
            ref={inputRef}
            value={state.input}
            onChange={(e) => actions.setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                actions.send();
              }
            }}
            rows={1}
            placeholder={state.calcMode ? "Nhập số liệu và đại lượng cần tính, ví dụ: δmax = 0,2; δmin = 0,1. Tính γ" : "Nhập câu hỏi của bạn…"}
            className="flex-1 resize-none overflow-y-hidden border border-line rounded-[11px] px-[15px] py-[10px] text-[16px] font-sans leading-[24px] h-[46px] min-h-[46px] max-h-[130px] outline-none text-on-surface focus:border-brand focus:shadow-focus"
          />
          <button
            onClick={() => actions.send()}
            title="Gửi câu hỏi"
            style={{
              flexShrink: 0,
              width: 46,
              height: 46,
              border: "none",
              borderRadius: 11,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              cursor: "pointer",
              color: COLOR.textOnDark,
              boxShadow: SHADOW.sm,
              background: canSend ? COLOR.accent : COLOR.border,
            }}
          >
            <IcSend size={19} />
          </button>
        </div>
        <p style={{ margin: "7px 0 0", textAlign: "center", fontSize: "13px", color: state.calcMode ? COLOR.accent : COLOR.textMuted }}>
          {state.calcMode ? "Chế độ Tính toán: chỉ tính bằng công thức đã duyệt, không tra cứu tài liệu · " : ""}Nhấn Enter để gửi · Shift + Enter để xuống dòng
        </p>
      </div>
    </section>
  );
}
