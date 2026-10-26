#!/bin/bash
while true; do
  python3 /opt/qqbot/healthcheck.py >> /tmp/health.log 2>&1
  # 自动重连暂时关闭：调试期间由人工 boot，避免与 brain 抢会话
  # if ! pgrep -f 'session[.]py' >/dev/null; then
  #   bash /opt/qqbot/mud/boot.sh >> /tmp/health.log 2>&1
  # fi
  # 每天 04 点自动快照并推送
  if [ "$(date +%H)" = "04" ] && [ ! -f "/tmp/.snap_$(date +%F)" ]; then
    touch "/tmp/.snap_$(date +%F)"
    bash /opt/qqbot/ops.sh snapshot "daily $(date +%F)" >> /tmp/health.log 2>&1
  fi
  sleep 900
done
