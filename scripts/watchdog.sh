#!/bin/bash
if [ -n "${AQI_INSTANCE:-}" ]; then
  echo '新实例不使用旧全局 watchdog' >&2
  exit 2
fi
ROOT="${AQI_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# 运维 watchdog：每 5 分钟体检一次；CLI 连续不可用且无 brain 时才做有界恢复
while true; do
  python3 $ROOT/scripts/healthcheck.py >> /tmp/health.log 2>&1
  python3 $ROOT/mud/aqi/core/watchdog.py >> /tmp/watchdog.log 2>&1
  # 内心 tick：每 5 分钟确认一次；svc.start 对已存在进程 no-op
  python3 $ROOT/mud/svc.py start inner >> /tmp/inner_guard.log 2>&1
  # 每天 04 点自动快照并推送
  if [ "$(date +%H)" = "04" ] && [ ! -f "/tmp/.snap_$(date +%F)" ]; then
    touch "/tmp/.snap_$(date +%F)"
    bash $ROOT/scripts/ops.sh snapshot "daily $(date +%F)" >> /tmp/health.log 2>&1
  fi
  sleep 300
done
