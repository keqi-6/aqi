#!/bin/bash
# 重启保活；模式只匹配真正在跑的那个进程，不匹配本脚本路径
pkill -f 'bash ${AQI_ROOT:-/opt/qqbot}/mud/keepalive\.sh' 2>/dev/null
sleep 1
setsid bash ${AQI_ROOT:-/opt/qqbot}/mud/keepalive.sh >/dev/null 2>&1 &
sleep 1
echo "keepalive restarted"
