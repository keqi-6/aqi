#!/bin/bash
# 每 120 秒试一次；只在群里有新消息、且没超预算时才真正跑
while true; do
  python3 ${AQI_ROOT:-/opt/qqbot}/mud/pilot_run.py >/dev/null 2>&1
  sleep 120
done
