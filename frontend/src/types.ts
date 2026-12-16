// ── Kiểu dữ liệu dùng chung — port 1:1 từ mockup `design/kiemdinh.html` ──

export type Tab = "chat" | "docs" | "guide" | "admin";

export interface CiteChip {
  n: string; // "[1]"
  index: string; // "1"
  code: string; // file_stem
}

/** Chế độ trả lời gửi lên /api/chat/stream: "calc" = nút Tính toán, chỉ đi qua bộ tính. */
export type ChatMode = "auto" | "calc";

export interface Message {
  role: "user" | "bot";
  text?: string; // user
  mode?: ChatMode; // user: chế độ lúc gửi (nhãn trên bong bóng, tạo lại câu trả lời cùng chế độ)
  // ── chế độ LIVE (backend thật) ──
  markdown?: string; // câu trả lời markdown (đã fixLatex)
  summary?: string; // dòng tóm tắt tổng hợp
  citeChips?: CiteChip[]; // chip "Nguồn:" suy từ sources
  streaming?: boolean;
  error?: boolean;
  sources?: BackendSource[]; // nguồn của câu trả lời này (để lưu/khôi phục hội thoại)
  feedback?: "up" | "down"; // đánh giá của người dùng cho câu trả lời này (bấm lại để bỏ)
  route?: string; // nhánh máy chủ đã đi (nhãn câu trả lời)
  family?: string;
  approved?: boolean; // bảng tri thức: false = dòng nháp
  requestId?: string; // mã câu hỏi trong nhật ký, dùng cho «Báo sai»
  reported?: boolean;
  /** Phiếu tính còn chờ số liệu (`done.phieu_cho`); gửi lại ở lượt sau, máy chủ kiểm lại. */
  phieu?: PhieuCho | null;
  /** Câu trả lời tính bằng công thức chưa người duyệt (đã kiểm máy). */
  unreviewed?: boolean;
}

export type PhieuCho = Record<string, unknown>;

/** Nguồn trả về từ api/services/chat_stream.py (_build_sources_payload) */
export interface BackendSource {
  index: number;
  file_stem: string;
  section_path: string;
  kind: string;
  snippet: string;
  rerank_score: number;
  parent_text: string;
  child_text: string;
  /** Đoạn trích có đủ công thức mà đoạn con nói tới; thiếu ở hội thoại lưu trước khi có trường này. */
  quote?: string;
}

/** Bảng trong "trang tài liệu" */
export interface TableData {
  head: string[];
  rows: string[][];
  highlightRow?: number;
}

/** Khối nội dung của một trang tài liệu (serif) */
export interface DocBlock {
  h?: string;
  sub?: string;
  p?: string;
  note?: string;
  formula?: string;
  highlight?: boolean;
  table?: TableData;
}

export interface Source {
  id: string;
  code: string;
  file: string;
  path: string;
  page: number;
  pages: number;
  rel: number;
  blocks: DocBlock[];
}

export type ConvGroup = "today" | "yesterday" | "week" | "older";

/** Hội thoại đã lưu (localStorage) — gồm toàn bộ tin nhắn + nguồn để khôi phục. */
export interface Conversation {
  id: string;
  title: string;
  snippet: string;
  pinned: boolean;
  createdAt: string; // ISO
  updatedAt: string; // ISO
  messages: Message[];
  liveSources: BackendSource[];
  activeCite: string;
  calcMode?: boolean; // nút Tính toán của hội thoại này (thiếu ở hội thoại cũ = tắt)
}

export type DocExt = "PDF" | "DOCX" | "DOC" | "XLSX" | "XLS"; // khớp `ext` backend trả (.doc/.xls cũ vẫn là tài liệu nguồn)
export type DocStatus = "ready" | "processing" | "pending" | "error" | "superseded";

export interface DocItem {
  id: string;
  name: string;
  ext: DocExt;
  size: string;
  pages: number | "—";
  date: string;
  status: DocStatus;
  progress?: number;
  error?: string;
}

export interface LlmConfig {
  baseUrl: string;
  apiKey: string;
  model: string;
  temperature: string;
}

export type LlmStatus = "active" | "checking" | "error" | "none";

export interface LlmTestResult {
  ok: boolean;
  msg: string;
  sample?: string;
}

export interface ViewingDoc {
  name: string;
  code: string;
  pages: number | null;
  blocks: DocBlock[];
  markdown?: string; // chế độ live: hiển thị parent_text markdown thay cho blocks
  fileUrl?: string; // tệp gốc thô (tải xuống, PDF) - ưu tiên hiển thị thay cho markdown khi có
  previewUrl?: string; // bản xem trên trình duyệt: .doc/.xls cũ đã chuyển sang .docx/.xlsx
  // ── metadata thật cho panel "Thông tin tệp" — chỉ điền khi có dữ liệu ──
  ext?: DocExt;
  size?: string;
  date?: string;
  status?: DocStatus;
  sectionPath?: string; // có khi mở từ trích dẫn nguồn (openSourceDoc)
  kind?: string; // loại nội dung (đoạn văn/bảng/công thức…), có khi mở từ trích dẫn nguồn
  focusFormula?: string; // id công thức mở sẵn ở tab "Công thức và phê duyệt" (link trong chat)
}

// ── Xác thực / phân quyền (Sprint 1) ──
// Vai trò khớp enum UserRole ở backend (db/models.py).
export type UserRole = "viewer" | "admin";

export interface AuthUser {
  id: number;
  username: string;
  full_name: string | null;
  role: UserRole;
}

/** Trạng thái phiên đăng nhập phía client (token nằm ở localStorage, xem services/auth.ts). */
export interface AuthState {
  user: AuthUser | null;
  enabled: boolean; // true: bắt buộc đăng nhập (màn hình đăng nhập toàn trang); false: máy chủ tắt đăng nhập
  loginBusy: boolean;
  loginError: string | null;
  loginNotice: string | null; // thông báo trên màn hình đăng nhập (ví dụ phiên đã hết hạn)
  restoreDone: boolean; // đã thử khôi phục phiên từ localStorage xong chưa
}

export type ToastKind = "success" | "error";

/** Nội dung toast đang hiện; `kind` quyết định icon (✓ thành công / cảnh báo lỗi). */
export interface ToastState {
  message: string;
  kind: ToastKind;
}

export interface Proc {
  // Pha xử lý, chỉ tăng: 0 tìm & lọc nguồn → 1 soạn câu trả lời → 2 kiểm tra số liệu & trích dẫn.
  step: number;
  passages?: number; // số đoạn nguồn backend trả về (sự kiện "sources")
  docs?: number; // số tài liệu khác nhau trong các đoạn đó
}

export interface FaqItem {
  q: string;
  a: string;
}

export interface AppState {
  tab: Tab;
  input: string;
  proc: Proc | null;
  activeCite: string;
  pulse: number;
  pinIndex: number;
  sourceW: number;
  sourceOpen: boolean; // thanh nguồn bên phải: ẩn mặc định, chỉ mở khi người dùng bấm [n] hoặc chip nguồn
  activeConvId: string | null;
  messages: Message[];
  histSearch: string;
  renamingConv: string | null;
  renamingDoc: string | null;
  faqOpen: number;
  toast: ToastState | null;
  docSearch: string;
  docStatusFilter: DocStatus | "all";
  docPageSize: number;
  docPage: number;
  viewingDoc: ViewingDoc | null;
  confirmDelete: Conversation | null;
  llmConfigOpen: boolean;
  llmStatus: LlmStatus;
  llmTesting: boolean;
  llmTestResult: LlmTestResult | null;
  llm: LlmConfig;
  conversations: Conversation[];
  documents: DocItem[];
  // ── Xác thực (Sprint 1) ──
  auth: AuthState;
  // ── LIVE ──
  examples: string[]; // câu hỏi mẫu từ /api/examples (fallback SAMPLES)
  liveSources: BackendSource[]; // nguồn của câu trả lời hiện tại
  streaming: boolean; // đang nhận câu trả lời từ backend
  calcMode: boolean; // nút Tính toán của hội thoại đang mở
}
