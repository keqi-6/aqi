#!/bin/bash
pkill -f 'keepaliv[e]\.sh' 2>/dev/null
sleep 1
setsid bash ${AQI_ROOT:-/opt/qqbot}/mud/keepalive.sh >/dev/null 2>&1 &
sleep 1
echo "keepalive restarted"
