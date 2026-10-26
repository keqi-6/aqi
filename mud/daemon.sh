#!/bin/bash
while true; do
  if ! pgrep -f 'session[.]py' >/dev/null; then
    bash /opt/qqbot/mud/boot.sh >> /tmp/mud_cycle.log 2>&1
  fi
  STEPS=6 python3 /opt/qqbot/mud/agent2.py >> /tmp/mud_cycle.log 2>&1
  python3 /opt/qqbot/mud/reflect2.py >> /tmp/mud_cycle.log 2>&1
  echo "[$(date +%H:%M)] cycle done" >> /tmp/mud_cycle.log
  sleep 5400
done
