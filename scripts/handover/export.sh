#!/usr/bin/env bash
# Đóng gói mọi thứ cần để chạy mà KHÔNG nằm trong git, từ một hệ thống đang chạy.
#   scripts/handover/export.sh [--project-dir DIR] [--out DIR] [--no-qdrant]
# Ra: <out>/qtkd-handover-<thời điểm>.tar (+ .sha256). Mặc định --out ../qtkd-handover (ngoài repo).
# Gói KHÔNG chứa: .env, khóa/mật khẩu, tài khoản người dùng (app_user), nhật ký đăng nhập/hỏi đáp.
# Cần: stack đang chạy (postgres, qdrant), docker compose, python3, curl.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); . "$HERE/common.sh"
PROJECT_DIR=.; OUT=; WITH_QDRANT=1
while [ $# -gt 0 ]; do
  case "$1" in
    --project-dir) PROJECT_DIR=$2; shift 2;;
    --out) OUT=$2; shift 2;;
    --no-qdrant) WITH_QDRANT=0; shift;;
    *) die "tham số lạ: $1";;
  esac
done
parse_project_dir
OUT=${OUT:-$PROJECT_DIR/../qtkd-handover}
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
case "$OUT/" in "$PROJECT_DIR"/*) die "--out nằm trong repo; đặt ngoài $PROJECT_DIR để dữ liệu không vào git";; esac
umask 077
STAMP=$(date +%Y%m%d_%H%M%S); NAME=qtkd-handover-$STAMP
B=$OUT/$NAME; mkdir -p "$B"; trap 'rm -rf "$B"' ERR
PGU=$(env_get POSTGRES_USER qtkd_user); PGD=$(env_get POSTGRES_DB qtkd)

info "1/6 PostgreSQL (bỏ tài khoản và nhật ký)"
SCR=${PGD}_handover_scrub
pg_exec psql -U "$PGU" -d postgres -v ON_ERROR_STOP=1 -qc "DROP DATABASE IF EXISTS $SCR" -c "CREATE DATABASE $SCR"
pg_exec pg_dump -U "$PGU" -d "$PGD" -Fc --no-owner | pg_exec pg_restore -U "$PGU" -d "$SCR" --no-owner -x
# Cột khóa ngoại trỏ app_user: gán NULL (cột cho phép NULL) hoặc xóa bảng (NOT NULL); rồi xóa app_user, audit_log, chat_route_log.
pg_exec psql -U "$PGU" -d "$SCR" -v ON_ERROR_STOP=1 -q <<'SQL'
DO $$
DECLARE r record;
BEGIN
  FOR r IN
    SELECT c.conrelid::regclass AS tbl, a.attname AS col, a.attnotnull AS nn
    FROM pg_constraint c
    JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = ANY (c.conkey)
    WHERE c.contype = 'f' AND c.confrelid = 'app_user'::regclass
  LOOP
    IF r.nn THEN EXECUTE format('TRUNCATE %s CASCADE', r.tbl);
    ELSE EXECUTE format('UPDATE %s SET %I = NULL', r.tbl, r.col);
    END IF;
  END LOOP;
  TRUNCATE chat_route_log;
  DELETE FROM app_user;
END $$;
SQL
pg_exec pg_dump -U "$PGU" -d "$SCR" -Fc --no-owner > "$B/postgres.dump"
pg_exec psql -U "$PGU" -d postgres -qc "DROP DATABASE $SCR"
ALEMBIC=$(pg_exec psql -U "$PGU" -d "$PGD" -Atc "select version_num from alembic_version")

info "2/6 Sổ công thức (SQLite, bản sao nhất quán)"
REG=$(env_get FORMULA_REGISTRY_DIR ./.formula-registry); case "$REG" in /*) ;; *) REG=$PROJECT_DIR/$REG;; esac
[ -f "$REG/registry.sqlite3" ] || die "không thấy $REG/registry.sqlite3"
python3 - "$REG/registry.sqlite3" "$B/formula_registry.sqlite3" <<'PY'
import sqlite3, sys
src = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True); dst = sqlite3.connect(sys.argv[2])
src.backup(dst); print("  công thức:", dst.execute("select count(*) from formulas").fetchone()[0]); dst.close(); src.close()
PY

info "3/6 Tài liệu gốc + Markdown đã bóc (TC_DL, build/spike_a)"
tar -C "$PROJECT_DIR" -czf "$B/documents.tar.gz" TC_DL build/spike_a
for d in approval_copies registry_sources; do
  if [ -d "$PROJECT_DIR/$d" ] && [ -n "$(ls -A "$PROJECT_DIR/$d" 2>/dev/null)" ]; then
    tar -C "$PROJECT_DIR" -czf "$B/$d.tar.gz" "$d"
  fi
done

info "4/6 Mô hình phân loại câu hỏi (models/quyet-qtkd)"
if [ -f "$PROJECT_DIR/models/quyet-qtkd/config.json" ]; then
  tar -C "$PROJECT_DIR" -cf "$B/quyet-qtkd.tar" models/quyet-qtkd
else
  echo "  KHÔNG CÓ models/quyet-qtkd trên máy này: gói không chứa mô hình (huấn luyện lại, xem docs/BAN_GIAO.md)."
fi

info "5/6 Chỉ mục Qdrant"
if [ "$WITH_QDRANT" = 1 ]; then
  Q=$(qdrant_url); K=$(env_get QDRANT_API_KEY)
  COLL=$(curl -fsS -H "api-key: $K" "$Q/collections" | python3 -c 'import json,sys; print(" ".join(x["name"] for x in json.load(sys.stdin)["result"]["collections"]))')
  for c in $COLL; do
    snap=$(curl -fsS -X POST -H "api-key: $K" "$Q/collections/$c/snapshots" | python3 -c 'import json,sys; print(json.load(sys.stdin)["result"]["name"])')
    curl -fsS -H "api-key: $K" "$Q/collections/$c/snapshots/$snap" -o "$B/qdrant-$c.snapshot"
    curl -fsS -X DELETE -H "api-key: $K" "$Q/collections/$c/snapshots/$snap" >/dev/null
  done
else echo "  bỏ qua (--no-qdrant): phía nhận chạy make reindex."; fi

info "6/6 MANIFEST + SHA256SUMS"
python3 - "$B" "$ALEMBIC" "$PROJECT_DIR" <<'PY'
import json, os, subprocess, sys, datetime
b, alembic, proj = sys.argv[1:4]
def git(*a):
    try: return subprocess.check_output(["git", "-C", proj, *a], text=True).strip()
    except Exception: return None
json.dump({"created": datetime.datetime.now().isoformat(timespec="seconds"), "alembic_revision": alembic,
           "git_commit": git("rev-parse", "HEAD"), "git_branch": git("rev-parse", "--abbrev-ref", "HEAD"),
           "files": sorted(os.listdir(b)),
           "excluded": ["app_user", "audit_log", "chat_route_log", ".env", "ollama model", "hf cache"]},
          open(os.path.join(b, "MANIFEST.json"), "w"), indent=2, ensure_ascii=False)
PY
(cd "$B" && sha256sum $(ls | grep -v '^SHA256SUMS$') > SHA256SUMS)
tar -C "$OUT" -cf "$OUT/$NAME.tar" "$NAME"; rm -rf "$B"; trap - ERR
(cd "$OUT" && sha256sum "$NAME.tar" > "$NAME.tar.sha256")
info "Xong: $OUT/$NAME.tar ($(du -h "$OUT/$NAME.tar" | cut -f1))"
