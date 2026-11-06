#!/bin/bash
# NapCat 一键启动（Xvfb + Linux QQ + NapCat 注入）
ROOT="${AQI_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
[ -f "$ROOT/napcat.env" ] && set -a && . "$ROOT/napcat.env" && set +a
pgrep -x Xvfb >/dev/null || (setsid Xvfb :99 -screen 0 1080x1920x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &)
sleep 1
if pgrep -x qq >/dev/null; then echo "已在运行 (PID $(pgrep -x qq | head -1))"; exit 0; fi
cd /opt/QQ
DISPLAY=:99 setsid ./qq --no-sandbox --disable-dev-shm-usage --disable-gpu -q 1802017209 >/tmp/napcat.log 2>&1 &
sleep 8
echo "已启动。二维码: /opt/QQ/resources/app/app_launcher/napcat/cache/qrcode.png"
echo "WebUI: http://127.0.0.1:6099/webui?token=$(jq -r .token /opt/QQ/resources/app/app_launcher/napcat/config/webui.json)"
