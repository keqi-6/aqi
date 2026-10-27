#!/bin/bash
# 保活：每 3 分钟戳一下，掉线就重连
while true; do
  if pgrep -f 'session[.]py' >/dev/null; then
    echo "look" >> /tmp/mud_in.txt
  else
    bash /opt/qqbot/mud/boot.sh >> /tmp/keepalive.log 2>&1
  fi
  sleep 180
done
