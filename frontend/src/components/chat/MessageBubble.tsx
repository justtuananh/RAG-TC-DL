import type { Message, Proc } from "../../types";
import type { Actions } from "../../store/useAppStore";
import Markdown from "../common/Markdown";
import { StepList } from "./ProcessSteps";
import { answerLabel } from "./answerLabel";
import { COLOR } from "../../theme";
import { IcBrand, IcCalculator, IcCheck, IcCopy, IcRefresh, IcThumbDown, IcThumbUp } from "../common/icons";

interface Props {
  message: Message;
  index: number;
  isLast: boolean;
  proc: boolean;
  steps?: Proc | null; // pha xử lý của câu trả lời ĐANG gen (đặt ở đầu bong bóng, trên phần chữ)
  actions: Actions;
  pinnedRef?: (el: HTMLElement | null) => void;
}

// Thay [n] (chữ) → nút chip bấm được (render qua rehype-raw, bắt click theo uỷ quyền).
function withCiteButtons(md: string): string {
  return md.replace(/\[(\d+)\]/g, '<button class="cite-chip" data-cite="$1">[$1]</button>');
}

export default function MessageBubble({ message, index, isLast, proc, steps, actions, pinnedRef }: Props) {
  if (message.role === "user") {
    return (
      <div ref={pinnedRef} className="animate-fadeUp" style={{ display: "flex", justifyContent: "flex-end" }}>
        <div
          style={{
            maxWidth: "80%",
            padding: "11px 15px",
            borderRadius: "16px 16px 5px 16px",
            background: COLOR.accent,
            color: COLOR.textOnDark,
            fontSize: "16px",
            lineHeight: 1.55,
            // giữ xuống dòng người dùng gõ (Shift + Enter), chuỗi dài không có khoảng trắng vẫn gãy dòng
            whiteSpace: "pre-wrap",
            overflowWrap: "anywhere",
            boxShadow: `0 2px 5px ${COLOR.brandShadowSoft}`,
          }}
        >
          {message.mode === "calc" && (
            <span
              title="Câu hỏi gửi ở chế độ Tính toán"
              style={{ display: "flex", alignItems: "center", gap: 5, marginBottom: 3, fontSize: "12px", fontWeight: 600, opacity: 0.85 }}
            >
              <IcCalculator size={13} />
              Tính toán
            </span>
          )}
          {message.text}
        </div>
      </div>
    );
  }

  const md = message.markdown ?? "";
  // Đang xử lý mà chưa có chữ → KHÔNG dựng bong bóng rỗng; <ProcessSteps> là chỉ báo
  // duy nhất. Khi đã có chữ, các pha chuyển vào ĐẦU bong bóng này (StepList) và giữ tới
  // "done", nên pha luôn đọc từ trên xuống: tìm nguồn → soạn → kiểm tra số liệu & trích dẫn.
  if (message.streaming && !md) return null;

  const isErr = !!message.error;
  const label = message.streaming || isErr ? null : answerLabel(message);
  const showRegen = isLast && !proc && !message.streaming;
  const plain = md.replace(/<[^>]+>/g, "");

  const onBubbleClick = (e: React.MouseEvent) => {
    const el = (e.target as HTMLElement).closest("[data-cite]");
    if (el) actions.openCite(el.getAttribute("data-cite") || "1");
  };

  return (
    <div ref={pinnedRef} className="animate-fadeUp" style={{ display: "flex", gap: 10, alignItems: "flex-start" }}>
      <div
        style={{
          flexShrink: 0,
          width: 32,
          height: 32,
          borderRadius: 9999,
          background: COLOR.accentSoft,
          border: `1px solid ${COLOR.border}`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          marginTop: 2,
        }}
      >
        <IcBrand size={17} style={{ color: COLOR.accent }} />
      </div>

      <div style={{ flex: 1, minWidth: 0, display: "flex", flexDirection: "column", gap: 9, alignItems: "flex-start" }}>
        {/* answer bubble */}
        <div
          onClick={onBubbleClick}
          style={{
            maxWidth: "100%",
            padding: "13px 16px",
            borderRadius: "16px 16px 16px 5px",
            background: isErr ? COLOR.dangerBg : COLOR.surfaceAlt,
            border: `1px solid ${isErr ? COLOR.dangerBorder : COLOR.border}`,
            color: isErr ? COLOR.danger : COLOR.textPrimary,
            fontSize: "16px",
            lineHeight: 1.65,
          }}
        >
          {steps && message.streaming && (
            <div style={{ paddingBottom: 11, marginBottom: 11, borderBottom: `1px solid ${COLOR.border}` }}>
              <StepList proc={steps} />
            </div>
          )}
          {message.summary && (
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 6,
                fontSize: "13px",
                color: COLOR.accent,
                background: COLOR.surfaceAlt,
                border: `1px solid ${COLOR.accentSoftBorder}`,
                padding: "4px 10px",
                borderRadius: 9999,
                marginBottom: 11,
                fontWeight: 600,
              }}
            >
              <IcCheck size={12} strokeWidth={2.5} />
              {message.summary}
            </div>
          )}

          {label && (
            <div
              className="inline-flex items-center border"
              style={{ ...label.tone, fontSize: "12.5px", fontWeight: 600, padding: "2px 9px", borderRadius: 9999, marginBottom: 9 }}
            >
              {label.text}
            </div>
          )}

          <Markdown className="md-answer">{withCiteButtons(md)}</Markdown>

          {/* Nguồn: chips */}
          {!message.streaming && message.citeChips && message.citeChips.length > 0 && (
            <div
              style={{ marginTop: 11, paddingTop: 10, borderTop: `1px solid ${COLOR.border}`, display: "flex", flexWrap: "wrap", gap: 6, alignItems: "center" }}
            >
              <span style={{ fontSize: "13px", color: COLOR.textMuted, fontWeight: 600 }}>Nguồn:</span>
              {message.citeChips.map((c) => (
                <button
                  key={c.index}
                  onClick={() => actions.openCite(c.index)}
                  title="Bấm để mở nguồn này"
                  className="inline-flex items-center gap-[5px] px-[10px] py-1 bg-white border border-line rounded-full font-sans text-[13px] font-semibold text-brand-dark cursor-pointer hover:bg-row-hover hover:border-brand"
                >
                  <span style={{ fontWeight: 700 }}>{c.n}</span> {c.code}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* action bar (chỉ khi đã xong) */}
        {!message.streaming && !isErr && md && (
          <div style={{ display: "flex", alignItems: "center", gap: 1, marginTop: 1 }}>
            <button
              onClick={() => actions.copyAnswer(plain)}
              aria-label="Sao chép câu trả lời"
              title="Sao chép câu trả lời"
              className="w-7 h-7 rounded-[7px] border-none bg-transparent flex items-center justify-center cursor-pointer text-icon-muted hover:bg-row-hover hover:text-secondary"
            >
              <IcCopy size={14} />
            </button>
            <button
              onClick={() => actions.feedback(index, "up")}
              aria-label="Câu trả lời hữu ích"
              aria-pressed={message.feedback === "up"}
              title={message.feedback === "up" ? "Đã đánh giá hữu ích — bấm lại để bỏ" : "Câu trả lời hữu ích"}
              className={`w-7 h-7 rounded-[7px] border-none flex items-center justify-center cursor-pointer transition-colors ${
                message.feedback === "up"
                  ? "bg-surface-container-low text-brand"
                  : "bg-transparent text-icon-muted hover:bg-surface-container-low hover:text-brand"
              }`}
            >
              <IcThumbUp size={14} style={message.feedback === "up" ? { fill: "currentColor", fillOpacity: 0.25 } : undefined} />
            </button>
            <button
              onClick={() => actions.feedback(index, "down")}
              aria-label="Câu trả lời chưa đúng"
              aria-pressed={message.feedback === "down"}
              title={message.feedback === "down" ? "Đã đánh giá chưa đúng — bấm lại để bỏ" : "Câu trả lời chưa đúng"}
              className={`w-7 h-7 rounded-[7px] border-none flex items-center justify-center cursor-pointer transition-colors ${
                message.feedback === "down" ? "bg-error-container text-error" : "bg-transparent text-icon-muted hover:bg-error-container hover:text-error"
              }`}
            >
              <IcThumbDown size={14} style={message.feedback === "down" ? { fill: "currentColor", fillOpacity: 0.25 } : undefined} />
            </button>
            {message.requestId && (
              <button
                onClick={() => actions.reportWrong(index)}
                disabled={message.reported}
                title={message.reported ? "Đã báo sai câu trả lời này" : "Gửi câu hỏi này cho quản trị rà soát"}
                className="h-7 px-2 rounded-[7px] border-none bg-transparent font-sans text-[13px] font-semibold cursor-pointer text-icon-muted hover:bg-error-container hover:text-error disabled:cursor-default disabled:opacity-60"
              >
                {message.reported ? "Đã báo sai" : "Báo sai"}
              </button>
            )}
            {showRegen && (
              <button
                onClick={() => actions.regenerate()}
                aria-label="Tạo lại câu trả lời"
                title="Tạo lại câu trả lời"
                className="w-7 h-7 rounded-[7px] border-none bg-transparent flex items-center justify-center cursor-pointer text-icon-muted hover:bg-row-hover hover:text-secondary"
              >
                <IcRefresh size={14} />
              </button>
            )}
          </div>
        )}

        {/* error retry */}
        {isErr && isLast && (
          <button
            onClick={() => actions.regenerate()}
            className="inline-flex items-center gap-2 px-[11px] py-[7px] border border-line bg-white rounded-[9px] font-sans text-[14.5px] text-secondary cursor-pointer hover:border-brand hover:bg-row-hover hover:text-brand-dark"
          >
            <IcRefresh size={14} style={{ color: COLOR.accent }} /> Thử lại
          </button>
        )}
      </div>
    </div>
  );
}
