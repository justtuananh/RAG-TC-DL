#!/usr/bin/env bash
# Kiểm tra bản cài chạy được. Mức 1-3 không cần đăng nhập; mức 4-6 cần tài khoản.
#   scripts/handover/smoke.sh [--project-dir DIR] [--user U] [--chat]
#   Mật khẩu: biến SMOKE_PASSWORD (không đặt thì hỏi). --chat: thêm một câu hỏi qua LLM (cần model Ollama).
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); . "$HERE/common.sh"
PROJECT_DIR=.; USER_NAME=; CHAT=0
while [ $# -gt 0 ]; do
  case "$1" in
    --project-dir) PROJECT_DIR=$2; shift 2;;
    --user) USER_NAME=$2; shift 2;;
    --chat) CHAT=1; shift;;
    *) die "tham số lạ: $1";;
  esac
done
parse_project_dir
FAIL=0; ok() { echo "  OK   $*"; }; bad() { echo "  FAIL $*"; FAIL=1; }
get() { curl -fsS -m 10 "$@" 2>/dev/null; }
P_API=$(env_get API_PORT 8080); P_FE=$(env_get FRONTEND_PORT 3000); P_EMB=$(env_get EMBED_PORT 8010)
P_RR=$(env_get RERANK_PORT 8011); P_OL=$(env_get OLLAMA_PORT 11434); Q=$(qdrant_url); K=$(env_get QDRANT_API_KEY)

info "1. Dịch vụ sống"
get "http://127.0.0.1:$P_API/api/health" >/dev/null && ok "api" || bad "api :$P_API"
get "http://127.0.0.1:$P_FE/" >/dev/null && ok "frontend" || bad "frontend :$P_FE"
get "http://127.0.0.1:$P_EMB/health" >/dev/null && ok "embedding" || bad "embedding :$P_EMB"
get "http://127.0.0.1:$P_RR/health" >/dev/null && ok "reranker" || bad "reranker :$P_RR"
get "$Q/healthz" >/dev/null && ok "qdrant" || bad "qdrant"
get "http://127.0.0.1:$P_OL/api/tags" >/dev/null && ok "ollama" || bad "ollama :$P_OL (LLM chưa chạy?)"

info "2. Dữ liệu"
N=$(get -H "api-key: $K" "$Q/collections/qtkd_rag" | python3 -c 'import json,sys; print(json.load(sys.stdin)["result"]["points_count"])' 2>/dev/null)
[ "${N:-0}" -gt 0 ] && ok "Qdrant qtkd_rag: $N điểm" || bad "Qdrant trống: chạy make reindex hoặc nạp gói"
PGU=$(env_get POSTGRES_USER qtkd_user); PGD=$(env_get POSTGRES_DB qtkd)
D=$(pg_exec psql -U "$PGU" -d "$PGD" -Atc "select count(*) from document" 2>/dev/null)
[ "${D:-0}" -gt 0 ] && ok "PostgreSQL: $D tài liệu" || bad "bảng document trống (make db-upgrade, nạp gói hoặc make migrate-documents)"
R=$(python3 - "$(env_get FORMULA_REGISTRY_DIR ./.formula-registry)" "$PROJECT_DIR" <<'PY' 2>/dev/null
import os, sqlite3, sys
d = sys.argv[1] if sys.argv[1].startswith("/") else os.path.join(sys.argv[2], sys.argv[1])
print(sqlite3.connect(os.path.join(d, "registry.sqlite3")).execute("select count(*) from formulas").fetchone()[0])
PY
)
[ "${R:-0}" -gt 0 ] && ok "Sổ công thức: $R bản ghi" || bad "sổ công thức trống"

info "3. Truy hồi (không LLM): hybrid + rerank"
OUT=$(dc exec -T api python -c "
from retrieval.retriever import retrieve
hits = retrieve('phạm vi áp dụng van an toàn')
print('hits=%d' % len(hits))
for h in hits[:3]: print((h.get('payload') or {}).get('file_stem'), '|', (h.get('payload') or {}).get('section_path'))
" 2>&1 | tail -n 6)
echo "$OUT" | grep -qE "^hits=[1-9]" && ok "truy hồi: $(echo "$OUT" | grep -E '^hits=') ; đầu: $(echo "$OUT" | grep -E '\|' | head -n1)" || { bad "truy hồi không ra kết quả"; echo "$OUT"; }

info "4. Đăng nhập"
if [ -z "$USER_NAME" ]; then FAIL=$FAIL; echo "  bỏ qua mức 4-6 (thêm --user)"; [ $FAIL = 0 ] && exit 0 || exit 1; fi
PW=${SMOKE_PASSWORD:-}; [ -n "$PW" ] || { read -rsp "Mật khẩu $USER_NAME: " PW; echo; }
TOK=$(python3 - "$P_API" "$USER_NAME" "$PW" <<'PY' 2>/dev/null
import json, sys, urllib.request
r = urllib.request.Request(f"http://127.0.0.1:{sys.argv[1]}/api/auth/login", json.dumps({"username": sys.argv[2], "password": sys.argv[3]}).encode(), {"Content-Type": "application/json"})
print(json.load(urllib.request.urlopen(r, timeout=10))["access_token"])
PY
)
[ -n "$TOK" ] && ok "đăng nhập" || { bad "đăng nhập"; exit 1; }
NDOC=$(get -H "Authorization: Bearer $TOK" "http://127.0.0.1:$P_API/api/documents" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d if isinstance(d,list) else d.get("items",d.get("documents",[]))))' 2>/dev/null)
[ "${NDOC:-0}" -gt 0 ] && ok "/api/documents: $NDOC tài liệu" || bad "/api/documents trống"

chat_check() { # chat_check "câu hỏi" -> in "sources=N answer_chars=M"
  python3 - "$P_API" "$TOK" "$1" <<'PY' 2>&1
import json, sys, urllib.request
r = urllib.request.Request(f"http://127.0.0.1:{sys.argv[1]}/api/chat/stream", json.dumps({"message": sys.argv[3]}).encode(),
    {"Content-Type": "application/json", "Authorization": "Bearer " + sys.argv[2]})
done = None
for raw in urllib.request.urlopen(r, timeout=300):
    line = raw.decode().rstrip("\n")
    if not line.startswith("data:"): continue
    ev = json.loads(line[5:])
    if ev.get("type") == "done": done = ev
    elif ev.get("type") == "error": print("ERROR", line); sys.exit(1)
print("sources=%d answer_chars=%d" % (len((done or {}).get("sources", [])), len((done or {}).get("answer", ""))))
PY
}
info "5. Hỏi đáp trích nguyên văn (không qua LLM)"
RES=$(chat_check "Phương tiện kiểm định của QTKĐ 1.061 gồm những gì?")
echo "$RES" | grep -qE "sources=[1-9]" && ok "chat: $RES" || bad "chat: $RES"
if [ "$CHAT" = 1 ]; then
  info "6. Hỏi đáp qua LLM"
  RES=$(chat_check "Khi nào phải kiểm định lại van an toàn sau sửa chữa lớn?")
  echo "$RES" | grep -qE "sources=[1-9]" && ok "chat LLM: $RES" || bad "chat LLM: $RES"
fi
[ $FAIL = 0 ] && echo "TẤT CẢ OK" || { echo "CÓ LỖI"; exit 1; }
