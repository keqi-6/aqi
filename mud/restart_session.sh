#!/bin/bash
# 安全重启会话：用括号技巧避免 pgrep 匹配到自己
pkill -f 'mud/sessio[n]\.py' 2>/dev/null
rm -f /tmp/mud_boot.ts
sleep 14
bash ${AQI_ROOT:-/opt/qqbot}/mud/boot.sh
