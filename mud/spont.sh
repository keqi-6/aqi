#!/bin/bash
# 主动说话：每 20 分钟检查一次，她自己决定张口与否
while true; do
  cd ${AQI_ROOT:-/opt/qqbot}/mud && timeout 120 python3 spontaneous.py >> /tmp/spont.log 2>&1
  sleep 1200
done
