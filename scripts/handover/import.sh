#!/usr/bin/env bash
# Nạp gói do export.sh tạo vào bản cài mới (phía đối tác).
#   scripts/handover/import.sh GOI.tar [--project-dir DIR] [--no-qdrant] [--force]
# Điều kiện: đã init_env.sh, `docker compose up -d postgres qdrant`; api nên dừng (script tự dừng api/frontend).
# Không tạo tài khoản: sau đó chạy create_admin.py. --force: ghi đè sổ công thức/chỉ mục đã có (bản cũ được lưu .bak-<giờ>).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); . "$HERE/common.sh"
PROJECT_DIR=.; PKG=; WITH_QDRANT=1; FORCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --project-dir) PROJECT_DIR=$2; shift 2;;
    --no-qdrant) WITH_QDRANT=0; shift;;
    --force) FORCE=1; shift;;
    -*) die "tham số lạ: $1";;
    *) PKG=$1; shift;;
  esac
done
[ -f "$PKG" ] || die "cần đường dẫn gói .tar"
PKG=$(cd "$(dirname "$PKG")" && pwd)/$(basename "$PKG")
parse_project_dir
umask 077
[ -f "$PKG.sha256" ] && { info "Kiểm SHA-256 của gói"; (cd "$(dirname "$PKG")" && sha256sum -c "$(basename "$PKG").sha256") >/dev/null || die "SHA-256 gói sai"; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
tar -C "$T" -xf "$PKG"; B=$(ls -d "$T"/qtkd-handover-*); [ -d "$B" ] || die "gói không đúng định dạng"
(cd "$B" && sha256sum -c SHA256SUMS >/dev/null) || die "SHA256SUMS trong gói sai"
STAMP=$(date +%H%M%S)
PGU=$(env_get POSTGRES_USER qtkd_user); PGD=$(env_get POSTGRES_DB qtkd)

info "1/6 PostgreSQL"
dc stop api frontend >/dev/null 2>&1 || true
pg_exec pg_isready -U "$PGU" >/dev/null || die "postgres chưa chạy: docker compose up -d postgres"
HAVE=$(pg_exec psql -U "$PGU" -d "$PGD" -Atc "select count(*) from information_schema.tables where table_schema='public' and table_name='document'")
if [ "$HAVE" != 0 ] && [ "$(pg_exec psql -U "$PGU" -d "$PGD" -Atc 'select count(*) from document')" != 0 ] && [ "$FORCE" != 1 ]; then
  die "CSDL đã có tài liệu; dùng --force nếu muốn ghi đè"
fi
pg_exec pg_restore -U "$PGU" -d "$PGD" --clean --if-exists --no-owner -x < "$B/postgres.dump" 2>&1 | grep -v "does not exist, skipping" || true
info "   chạy migration lên bản mới nhất"
dc run --rm --no-deps api python -m scripts.migrate upgrade head

info "2/6 Sổ công thức"
REG=$(env_get FORMULA_REGISTRY_DIR ./.formula-registry); case "$REG" in /*) ;; *) REG=$PROJECT_DIR/$REG;; esac
mkdir -p "$REG"
if [ -s "$REG/registry.sqlite3" ]; then
  [ "$FORCE" = 1 ] || die "$REG/registry.sqlite3 đã có; dùng --force"
  cp "$REG/registry.sqlite3" "$REG/registry.sqlite3.bak-$STAMP"
fi
cp "$B/formula_registry.sqlite3" "$REG/registry.sqlite3"

info "3/6 Tài liệu gốc và Markdown"
tar -C "$PROJECT_DIR" -xzf "$B/documents.tar.gz"
for d in approval_copies registry_sources; do [ -f "$B/$d.tar.gz" ] && tar -C "$PROJECT_DIR" -xzf "$B/$d.tar.gz"; done

info "4/6 Mô hình phân loại câu hỏi"
if [ -f "$B/quyet-qtkd.tar" ]; then tar -C "$PROJECT_DIR" -xf "$B/quyet-qtkd.tar"; else echo "   gói không có mô hình: chat chạy không phân loại, hoặc huấn luyện lại (docs/BAN_GIAO.md)."; fi

info "5/6 Chỉ mục Qdrant"
SNAP=$(ls "$B"/qdrant-*.snapshot 2>/dev/null | head -n1 || true)
if [ "$WITH_QDRANT" = 1 ] && [ -n "$SNAP" ]; then
  Q=$(qdrant_url); K=$(env_get QDRANT_API_KEY); C=$(basename "$SNAP" .snapshot); C=${C#qdrant-}
  if curl -fsS -H "api-key: $K" "$Q/collections/$C" >/dev/null 2>&1; then
    [ "$FORCE" = 1 ] || die "collection $C đã có; dùng --force hoặc --no-qdrant"
    curl -fsS -X DELETE -H "api-key: $K" "$Q/collections/$C" >/dev/null
  fi
  curl -fsS -X POST -H "api-key: $K" -F "snapshot=@$SNAP" "$Q/collections/$C/snapshots/upload?priority=snapshot&wait=true" >/dev/null
  echo "   đã nạp collection $C"
else echo "   bỏ qua: sau khi các dịch vụ lên chạy 'make reindex'."; fi

info "6/6 Xong"
cat <<'MSG'
Tiếp theo: docker compose up -d --build   (nếu chưa), rồi tạo tài khoản quản trị:
  docker compose exec api python scripts/create_admin.py
Kiểm tra: scripts/handover/smoke.sh
MSG
