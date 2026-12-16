#!/usr/bin/env bash
# Tạo .env từ .env.example với khóa/mật khẩu sinh ngẫu nhiên. Không ghi đè .env đã có.
#   scripts/handover/init_env.sh [--project-dir DIR] [--dev]
# --dev: giữ APP_ENV=development (mặc định đặt production, bắt buộc JWT/mật khẩu mạnh).
set -euo pipefail
PROJECT_DIR=.; APP_ENV_VALUE=production
while [ $# -gt 0 ]; do
  case "$1" in
    --project-dir) PROJECT_DIR=$2; shift 2;;
    --dev) APP_ENV_VALUE=development; shift;;
    *) echo "tham số lạ: $1" >&2; exit 2;;
  esac
done
cd "$PROJECT_DIR"
[ -f .env.example ] || { echo "Không thấy .env.example trong $PWD" >&2; exit 1; }
if [ -f .env ]; then echo ".env đã có, giữ nguyên."; exit 0; fi
rand() { python3 -c 'import secrets; print(secrets.token_urlsafe(48))'; }
umask 077
cp .env.example .env
set_var() { # set_var NAME VALUE: thay dòng "NAME=..." (hoặc "# NAME=...") bằng NAME=VALUE
  python3 - "$1" "$2" <<'PY'
import re, sys
name, value = sys.argv[1], sys.argv[2]
text = open(".env", encoding="utf-8").read()
pat = re.compile(rf"^#?\s*{re.escape(name)}=.*$", re.M)
line = f"{name}={value}"
text = pat.sub(lambda m: line, text, count=1) if pat.search(text) else text + f"\n{line}\n"
open(".env", "w", encoding="utf-8").write(text)
PY
}
set_var QDRANT_API_KEY "$(rand)"
set_var JWT_SECRET_KEY "$(rand)"
set_var POSTGRES_PASSWORD "$(rand | tr -d '=_-' | cut -c1-32)"
set_var APP_UID "$(id -u)"
set_var APP_GID "$(id -g)"
set_var APP_ENV "$APP_ENV_VALUE"
mkdir -p .formula-registry build/spike_a approval_copies registry_sources
echo "Đã tạo $PWD/.env (quyền 600, APP_ENV=$APP_ENV_VALUE). Không commit, không gửi file này."
