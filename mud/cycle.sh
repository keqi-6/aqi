#!/bin/bash
# 一轮：她在江湖里走 8 步 → 反思成近况 → 注入人格层
cd /opt/qqbot/mud
STEPS=${STEPS:-8} python3 agent2.py >> /tmp/mud_cycle.log 2>&1
python3 reflect.py >> /tmp/mud_cycle.log 2>&1
echo "[$(date +%H:%M)] cycle done" >> /tmp/mud_cycle.log
