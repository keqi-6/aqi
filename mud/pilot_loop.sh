#!/bin/bash
# 每 120 秒试一次；只在群里有新消息、且没超预算时才真正跑
# P3-E：默认退役。顾问输出当前无消费者，不独立形成第二套认知。
if [ "${AQI_ENABLE_PILOT:-0}" != "1" ]; then
  echo "pilot disabled (set AQI_ENABLE_PILOT=1 for manual advisory)" >&2
  exit 0
fi
while true; do
  python3 ${AQI_ROOT:-/opt/qqbot}/mud/pilot_run.py >/dev/null 2>&1
  sleep 120
done
