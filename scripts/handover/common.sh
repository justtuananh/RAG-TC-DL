# Hàm dùng chung của các script bàn giao (source, không chạy trực tiếp).
# Mọi script nhận --project-dir DIR (mặc định thư mục hiện tại): nơi có docker-compose.yml, .env và dữ liệu.

die() { echo "LỖI: $*" >&2; exit 1; }
info() { echo "==> $*"; }

# Đọc một biến từ .env mà không `source` (giá trị có thể chứa ký tự đặc biệt).
env_get() { # env_get NAME [default]
  local v
  v=$(grep -E "^$1=" "$PROJECT_DIR/.env" 2>/dev/null | tail -n1 | cut -d= -f2-)
  echo "${v:-${2:-}}"
}

dc() { docker compose --project-directory "$PROJECT_DIR" "$@"; }

# Chạy psql/pg_dump/pg_restore trong container postgres (không cần cài client trên host).
pg_exec() { dc exec -T postgres "$@"; }

qdrant_url() { echo "http://127.0.0.1:$(env_get QDRANT_PORT 6333)"; }

parse_project_dir() {
  PROJECT_DIR="${PROJECT_DIR:-.}"
  PROJECT_DIR=$(cd "$PROJECT_DIR" && pwd) || die "không có thư mục $PROJECT_DIR"
  [ -f "$PROJECT_DIR/docker-compose.yml" ] || die "$PROJECT_DIR không có docker-compose.yml"
  [ -f "$PROJECT_DIR/.env" ] || die "$PROJECT_DIR/.env chưa có: chạy scripts/handover/init_env.sh"
}
