#!/bin/bash
if [ -n "${AQI_INSTANCE:-}" ]; then
  echo '新实例不运行旧批处理 daemon；等待独立预算与生活调度接入' >&2
  exit 2
fi
export TZ=Asia/Shanghai
# 她的游戏循环：空闲 10 分钟/轮、高峰 20 分钟/轮；游戏预算另算
cd ${AQI_ROOT:-/opt/qqbot}/mud
n=0
HEARTBEAT=/tmp/aqi_mud_cycle.heartbeat
STATE=/tmp/aqi_mud_cycle.state
START=/tmp/aqi_daemon_start
date +%s > "$HEARTBEAT"
date +%s > "$START"
# 节奏：空闲时段 10 分钟一轮，高峰时段 20 分钟一轮（高峰单价翻倍）
next_sleep() {
  P=$(python3 -c "import sys;sys.path.insert(0,'${AQI_ROOT:-/opt/qqbot}/mud');import budget;print(1 if budget.is_peak() else 0)" 2>/dev/null || echo 0)
  if [ "$P" = "1" ]; then echo 1200; else echo 600; fi
}
while true; do
  if [ "${AQI_MUD_CLI:-1}" != "1" ] && ! pgrep -f 'mud/session.py' >/dev/null; then
    bash ${AQI_ROOT:-/opt/qqbot}/mud/boot.sh >> /tmp/mud_cycle.log 2>&1
  fi
  if python3 ${AQI_ROOT:-/opt/qqbot}/mud/budget.py --check-game; then
    # 高峰单价翻倍：每轮少走一步，省一点
    P=$(python3 -c "import sys;sys.path.insert(0,'${AQI_ROOT:-/opt/qqbot}/mud');import budget;print(1 if budget.is_peak() else 0)" 2>/dev/null || echo 0)
    if [ "$P" = "1" ]; then STEPS=3; else STEPS=4; fi
    # 只走 cli_brain：单身体/lease/service preflight，禁止自建 MudCLI
    LLM_BUDGET=40 python3 ${AQI_ROOT:-/opt/qqbot}/mud/aqi2/cli_brain.py --steps $STEPS >> /tmp/mud_cycle.log 2>&1
    RC=$?
    n=$((n+1))
    if [ "$RC" -eq 0 ]; then
      printf '{"ts":%s,"ok":true,"reason":"ok"}\n' "$(date +%s)" > "$STATE"
    else
      printf '{"ts":%s,"ok":false,"reason":"rc=%s"}\n' "$(date +%s)" "$RC" > "$STATE"
      echo "[$(date +%H:%M)] cycle failed rc=$RC" >> /tmp/mud_cycle.log
      # 身体不可用：最多每 30 分钟尝试拉起一次（flock 防双身体；不灌登录命令）
      if [ "$RC" -eq 4 ]; then
        NOW=$(date +%s); LAST=$(cat /tmp/aqi_cli_restart.ts 2>/dev/null || echo 0)
        if [ $((NOW - LAST)) -ge 1800 ]; then
          echo "$NOW" > /tmp/aqi_cli_restart.ts
          echo "[$(date +%H:%M)] 尝试重启 CLI 身体（30 分钟冷却）" >> /tmp/mud_cycle.log
          python3 ${AQI_ROOT:-/opt/qqbot}/mud/svc.py start cli >> /tmp/mud_cycle.log 2>&1
        fi
      fi
    fi
    # 反思每两轮（约 1 小时）一次
    if [ $((n % 2)) -eq 0 ]; then
      python3 ${AQI_ROOT:-/opt/qqbot}/mud/reflect3.py >> /tmp/mud_cycle.log 2>&1
    fi
  else
    echo "[$(date +%H:%M)] 今日游戏预算已用完，跳过" >> /tmp/mud_cycle.log
    printf '{"ts":%s,"ok":false,"reason":"budget"}\n' "$(date +%s)" > "$STATE"
  fi
  D=$(date +%F)
  if [ "$(date +%H)" -ge 3 ] && [ "$(cat /tmp/consolidate.date 2>/dev/null)" != "$D" ]; then
    python3 ${AQI_ROOT:-/opt/qqbot}/mud/consolidate.py >> /tmp/consolidate.log 2>&1 && echo "$D" > /tmp/consolidate.date
    # M17：夜间只读审计（冲突/缺证据/数字串/重复），不改任何记忆状态
    python3 ${AQI_ROOT:-/opt/qqbot}/mud/aqi/memory/hygiene.py audit > /tmp/hygiene_audit.json 2>>/tmp/hygiene_audit.log
    python3 ${AQI_ROOT:-/opt/qqbot}/mud/memory_os.py --commit >> /tmp/memory_os.log 2>&1
    mkdir -p ${AQI_ROOT:-/opt/qqbot}/data/backup
    python3 -c "import sys;sys.path.insert(0,'${AQI_ROOT:-/opt/qqbot}/mud');from aqi.core import store as S;S.export_jsonl('${AQI_ROOT:-/opt/qqbot}/data/backup/store-'+__import__('time').strftime('%Y%m%d')+'.jsonl')"
    python3 ${AQI_ROOT:-/opt/qqbot}/mud/snapshot.py >> /tmp/snapshot.log 2>&1
    find ${AQI_ROOT:-/opt/qqbot}/data/backup -name 'store-*.jsonl' -mtime +7 -delete
  fi
  python3 ${AQI_ROOT:-/opt/qqbot}/mud/smoke.py >> /tmp/smoke.log 2>&1 || echo "[$(date +%H:%M)] 冒烟有红灯" >> /tmp/mud_cycle.log
  echo "[$(date +%H:%M)] cycle done" >> /tmp/mud_cycle.log
  date +%s > "$HEARTBEAT"
  # 事件唤醒：最多等 next_sleep，但外界事件（QQ 消息 / 游戏内 tell）可提前叫醒
  LAST=$(cat "$HEARTBEAT" 2>/dev/null || echo 0)
  END=$(( $(date +%s) + $(next_sleep) ))
  while [ "$(date +%s)" -lt "$END" ]; do
    if python3 ${AQI_ROOT:-/opt/qqbot}/mud/wake.py --consume --last "$LAST"; then
      echo "[$(date +%H:%M)] 被事件唤醒" >> /tmp/mud_cycle.log
      break
    fi
    sleep 20
  done
done
