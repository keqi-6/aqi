#!/bin/bash
# 她的游戏循环：30 分钟一轮 5 步；每天游戏预算封顶 0.75 元（聊天另算）
cd /opt/qqbot/mud
n=0
while true; do
  if ! pgrep -f 'mud/session.py' >/dev/null; then
    bash /opt/qqbot/mud/boot.sh >> /tmp/mud_cycle.log 2>&1
  fi
  if DAILY_CAP_YUAN=0.75 python3 /opt/qqbot/mud/budget.py --check; then
    STEPS=5 LLM_BUDGET=40 python3 /opt/qqbot/mud/brain.py >> /tmp/mud_cycle.log 2>&1
    n=$((n+1))
    # 反思每两轮（约 1 小时）一次
    if [ $((n % 2)) -eq 0 ]; then
      python3 /opt/qqbot/mud/reflect3.py >> /tmp/mud_cycle.log 2>&1
    fi
  else
    echo "[$(date +%H:%M)] 今日游戏预算已用完，跳过" >> /tmp/mud_cycle.log
  fi
  D=$(date +%F)
  if [ "$(date +%H)" = "03" ] && [ "$(cat /tmp/consolidate.date 2>/dev/null)" != "$D" ]; then
    python3 /opt/qqbot/mud/consolidate.py >> /tmp/consolidate.log 2>&1 && echo "$D" > /tmp/consolidate.date
    python3 /opt/qqbot/mud/memory_os.py --commit >> /tmp/memory_os.log 2>&1
    mkdir -p /opt/qqbot/data/backup
    python3 -c "import sys;sys.path.insert(0,'/opt/qqbot/mud');from aqi.core import store as S;S.export_jsonl('/opt/qqbot/data/backup/store-'+__import__('time').strftime('%Y%m%d')+'.jsonl')"
    find /opt/qqbot/data/backup -name 'store-*.jsonl' -mtime +7 -delete
  fi
  python3 /opt/qqbot/mud/smoke.py >> /tmp/smoke.log 2>&1 || echo "[$(date +%H:%M)] 冒烟有红灯" >> /tmp/mud_cycle.log
  echo "[$(date +%H:%M)] cycle done" >> /tmp/mud_cycle.log
  sleep 1800
done
