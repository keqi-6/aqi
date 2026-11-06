#!/bin/bash
ROOT="${AQI_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
SRC=/opt/QQ/resources/app/app_launcher/napcat/cache/qrcode.png
LAST=0
END=$((SECONDS+3600))
while [ $SECONDS -lt $END ]; do
  if ls -d /root/.config/QQ/nt_qq_* >/dev/null 2>&1; then
    echo "$(date -u +%H:%M:%S) 已登录，停止导出" >> /tmp/qr_watch.log; break
  fi
  M=$(stat -c %Y "$SRC" 2>/dev/null)
  if [ -n "$M" ] && [ "$M" != "$LAST" ]; then
    LAST=$M
    if python3 $ROOT/scripts/bigqr.py >/dev/null 2>&1; then
      TS=$(date +%H%M%S)
      DST="/tmp/qq-login-$TS.png"
      cp $ROOT/qr/big.png "$DST"
      R=$(curl -s -m 10 -H @/root/.dsh/.bridge_headers "http://127.0.0.1:3090/app/export?path=$DST")
      echo "$(date -u +%H:%M:%S) -> $TS $R" >> /tmp/qr_watch.log
    fi
  fi
  sleep 3
done
