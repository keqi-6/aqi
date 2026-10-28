#!/bin/bash
# 保活：每 3 分钟戳一下，掉线就重连
while true; do
  # 本地嵌入服务（LivingMemory 向量记忆依赖它）
  if ! curl -s -m 3 http://127.0.0.1:8765/health >/dev/null 2>&1; then
    (cd ${AQI_ROOT:-/opt/qqbot} && setsid env HF_ENDPOINT=https://hf-mirror.com ./emb/bin/python -m uvicorn mud.emb_server:app --host 127.0.0.1 --port 8765 >> /tmp/emb_server.log 2>&1 &)
    sleep 12
  fi
  if [ "${AQI_MUD_CLI:-1}" = "1" ]; then
    sleep 180; continue
  fi
  # 只有在游戏里才戳；登录界面绝不灌命令（会毁掉登录流程）
  if pgrep -f 'mud/sessio[n]\.py' >/dev/null && grep -qa "这里明显的方向" <(tail -c 800 /tmp/mud_session.log 2>/dev/null); then
    echo "look" >> /tmp/mud_in.txt
  elif pgrep -f 'mud/sessio[n]\.py' >/dev/null; then
    sleep 180; continue
  else
    bash ${AQI_ROOT:-/opt/qqbot}/mud/boot.sh >> /tmp/keepalive.log 2>&1
  fi
  sleep 180
done
