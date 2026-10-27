#!/bin/bash
while true; do
  python3 ${AQI_ROOT:-/opt/qqbot}/healthcheck.py >> /tmp/health.log 2>&1
  # 不做自动重连：keepalive(3min) 与 daemon(30min) 已覆盖。
  # 三层一起 boot 曾在 brain 跑动时重启会话，把命令灌进登录流程导致连续密码错误。
  # 每天 04 点自动快照并推送
  if [ "$(date +%H)" = "04" ] && [ ! -f "/tmp/.snap_$(date +%F)" ]; then
    touch "/tmp/.snap_$(date +%F)"
    bash ${AQI_ROOT:-/opt/qqbot}/ops.sh snapshot "daily $(date +%F)" >> /tmp/health.log 2>&1
  fi
  sleep 900
done
