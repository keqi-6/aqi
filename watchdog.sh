#!/bin/bash
while true; do
  python3 /opt/qqbot/healthcheck.py >> /tmp/health.log 2>&1
  if ! pgrep -f 'session[.]py' >/dev/null; then
    bash /opt/qqbot/mud/boot.sh >> /tmp/health.log 2>&1
  fi
  sleep 900
done
