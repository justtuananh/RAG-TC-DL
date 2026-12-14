#!/bin/sh
# Đổi LLM theo đúng thứ tự nạp lúc khởi động (Ollama, reranker, embedding, api) rồi dựng lại API đo.
# sh swap.sh <model> <thư mục tạm>
set -eu
model=$1; S=$2
dc() { OLLAMA_MODEL=$model sh /mnt/sdc/build-362d7928/dc.sh "$@"; }
healthy() {
  until [ "$(docker inspect -f '{{.State.Health.Status}}' $1)" = healthy ]; do sleep 2; done
}
docker rm -f qtkd-eval-api >/dev/null 2>&1 || true
dc stop api reranker embedding
for c in ollama reranker embedding api; do
  dc up -d --no-deps --no-build --force-recreate $c
  healthy qtkd-$c
done
umask 077
docker inspect qtkd-api --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -vE '^(JWT_SECRET_KEY=|$)' > $S/api.env
echo "JWT_SECRET_KEY=$(openssl rand -hex 32)" >> $S/api.env
M=$(docker inspect qtkd-api --format '{{range .Mounts}}-v {{.Source}}:{{.Destination}} {{end}}')
docker run -d --name qtkd-eval-api --network rag-tc-dl_default --env-file $S/api.env $M -p 127.0.0.1:8098:8080 qtkd-app:local uvicorn api.main:app --host 0.0.0.0 --port 8080 >/dev/null
rm $S/api.env
until curl -sf localhost:8098/api/health; do sleep 2; done; echo
docker exec qtkd-eval-api python -c "from auth.security import create_access_token as t; print(t(5,'test_viewer','viewer'))" > $S/tok
docker exec qtkd-ollama ollama ps
nvidia-smi --query-gpu=memory.used --format=csv,noheader
for c in reranker embedding; do docker logs qtkd-$c 2>&1 | grep -E 'chạy (trên|CPU)' | tail -1; done
