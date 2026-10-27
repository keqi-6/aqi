#!/bin/bash
# 保活：每 3 分钟戳一下，掉线就重连
while true; do
  # 本地嵌入服务（LivingMemory 向量记忆依赖它）
  if ! curl -s -m 3 http://127.0.0.1:8765/health >/dev/null 2>&1; then
    (cd /opt/qqbot && setsid env HF_ENDPOINT=https://hf-mirror.com ./emb/bin/python -m uvicorn mud.emb_server:app --host 127.0.0.1 --port 8765 >> /tmp/emb_server.log 2>&1 &)
    sleep 12
  fi
  if pgrep -f 'session[.]py' >/dev/null; then
    echo "look" >> /tmp/mud_in.txt
  else
    bash /opt/qqbot/mud/boot.sh >> /tmp/keepalive.log 2>&1
  fi
  sleep 180
done
