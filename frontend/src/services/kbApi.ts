import { AuthError, authFetch } from "./auth";

// Bảng tri thức đã duyệt (api/routes/kb.py).

export type KbStatus = "draft" | "review" | "approved" | "returned";

export interface KbProcedure {
  procedure: string;
  file_stem: string;
  counts: Record<KbStatus, number>;
  stale: boolean;
}

export interface KbFact {
  fact_id: string;
  procedure: string;
  param: string;
  condition_text: string;
  value_text: string;
  answer_tpl: string;
  source_ref: string;
  quote: string;
  status: KbStatus;
  version: number;
  review_note: string;
  edited_by: string | null;
  reviewed_by: string | null;
  group: string | null;
  lookup: Record<string, string | number>[];
  problems: string[];
  excerpt: string;
}

export interface KbAlias {
  id: number;
  phrase: string;
  kind: "procedure" | "fact" | "group";
  target: string;
  status: KbStatus;
}

export interface KbReport {
  id: number;
  note: string;
  reporter: string;
  created_at: string;
  question: string;
  route: string;
  facts: { id: string }[];
}

export type KbFactChanges = Partial<Pick<KbFact, "answer_tpl" | "source_ref" | "quote" | "review_note">>;

async function request<T>(url: string, init: RequestInit = {}): Promise<T> {
  const response = await authFetch(url, init);
  const data = await response.json().catch(() => null);
  if (response.status === 401) throw new AuthError("Vui lòng đăng nhập để thực hiện thao tác này.", 401);
  if (!response.ok) {
    throw new Error(typeof data?.detail === "string" ? data.detail : `Yêu cầu thất bại (HTTP ${response.status}).`);
  }
  return data as T;
}

const json = (method: string, body: unknown): RequestInit => ({ method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
const byProcedure = (procedure: string) => `?procedure=${encodeURIComponent(procedure)}`;

export const getProcedures = () => request<{ procedures: KbProcedure[]; enabled: boolean }>("/api/kb/procedures");
export const getFacts = async (procedure: string) => (await request<{ facts: KbFact[] }>(`/api/kb/facts${byProcedure(procedure)}`)).facts;
export const getAliases = async (procedure: string) => (await request<{ aliases: KbAlias[] }>(`/api/kb/aliases${byProcedure(procedure)}`)).aliases;
export const getReports = async () => (await request<{ reports: KbReport[] }>("/api/kb/reports")).reports;

export const editFact = (factId: string, changes: KbFactChanges) => request<KbFact>(`/api/kb/facts/${encodeURIComponent(factId)}`, json("PATCH", changes));
export const decideFact = (factId: string, action: "approve" | "return", version: number, note: string) =>
  request<KbFact>(`/api/kb/facts/${encodeURIComponent(factId)}/${action}`, json("POST", { version, note }));

export const addAlias = (procedure: string, phrase: string, target: string) => request<KbAlias>("/api/kb/aliases", json("POST", { procedure, phrase, target }));
export const decideAliases = (action: "approve" | "return", ids: number[]) => request<unknown>(`/api/kb/aliases/${action}`, json("POST", { ids }));

export function importKb(file: File, fileStem: string) {
  const form = new FormData();
  form.append("file", file);
  form.append("file_stem", fileStem);
  return request<{ added: number; changed: number; unchanged: number; removed: number }>("/api/kb/import", { method: "POST", body: form });
}

export const reportAnswer = (requestId: string, note: string) => request<unknown>("/api/kb/report", json("POST", { request_id: requestId, note }));
