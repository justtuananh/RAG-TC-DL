#!/bin/sh
# Lấy mẫu VRAM + tải mỗi giây: epoch,MiB,GPU%,load1,<tên tiến trình GPU:MiB ...>
while :; do
  echo "$(date +%s),$(nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits | tr -d ' '),$(cut -d' ' -f1 /proc/loadavg),$(nvidia-smi --query-compute-apps=used_memory --format=csv,noheader,nounits | tr '\n' ' ')"
  sleep 1
done
