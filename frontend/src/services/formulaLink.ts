/** Link "#cong-thuc/<mã tài liệu>/<mã công thức>" mà chat gửi cho quản trị để mở công thức chờ duyệt. */
export interface FormulaLinkTarget {
  documentId: string;
  formulaId: string;
}

export function formulaLinkTarget(hash: string): FormulaLinkTarget | null {
  const match = /^#cong-thuc\/([^/]+)\/([^/]+)$/.exec(hash);
  if (!match) return null;
  try {
    return { documentId: decodeURIComponent(match[1]), formulaId: decodeURIComponent(match[2]) };
  } catch {
    return null; // mã hoá URL hỏng
  }
}
