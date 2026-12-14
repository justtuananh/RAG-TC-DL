#!/bin/sh
# sh measure.sh <nhãn> <thư mục tạm>: lấy mẫu VRAM, hỏi hết cases.jsonl, lưu log Ollama/API.
cd "$(dirname "$0")"
sh sample.sh > vram_$1.csv & P=$!
python3 run.py http://127.0.0.1:8098 $2/tok $1.jsonl > $2/run_$1.log 2>&1
kill $P
docker logs qtkd-ollama > $2/ollama_$1.log 2>&1
docker logs qtkd-eval-api > $2/api_$1.log 2>&1
docker exec qtkd-ollama ollama ps > ps_$1.txt
tail -2 $2/run_$1.log
echo "rows=$(wc -l < $1.jsonl) errors=$(grep -c '"error"' $1.jsonl)"
