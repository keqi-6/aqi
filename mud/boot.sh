#!/bin/bash
if [ -n "${AQI_INSTANCE:-}" ]; then
  echo '新实例只使用独立 CLI 身体，不运行旧 session boot' >&2
  exit 2
fi
# CLI 模式：长连接由 Body(MudCLI) 自己建立，boot 不再启动 session.py
if [ "${AQI_MUD_CLI:-1}" = "1" ]; then
  echo "CLI 模式：跳过旧 session boot"
  exit 0
fi
exec 9>/tmp/mud_boot.lock
flock -n 9 || { echo "另一个 boot 正在进行"; exit 0; }
# 连接并登录 MUD；带冷却，避免频繁重连被服务器限流
LOCK=/tmp/mud_boot.ts
now=$(date +%s)
if [ -f "$LOCK" ]; then
  last=$(cat "$LOCK" 2>/dev/null || echo 0)
  if [ $((now - last)) -lt 300 ]; then
    echo "冷却中（$((300 - (now - last)))s 后再试）"
    exit 0
  fi
fi
echo "$now" > "$LOCK"
python3 ${AQI_ROOT:-/opt/qqbot}/mud/finish_login2.py
