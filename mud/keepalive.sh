#!/bin/bash
# 保活：每 3 分钟检查本地嵌入服务。MUD 连接不在这里管。
while true; do
  # 本地嵌入服务（LivingMemory 向量记忆依赖它）
  if ! curl -s -m 3 http://127.0.0.1:8765/health >/dev/null 2>&1; then
    (cd ${AQI_ROOT:-/opt/qqbot} && setsid env HF_ENDPOINT=https://hf-mirror.com ./emb/bin/python -m uvicorn mud.emb_server:app --host 127.0.0.1 --port 8765 >> /tmp/emb_server.log 2>&1 &)
    sleep 12
  fi
  # MUD 重连由 CLI 身体自己负责（MudCLI 有显式断线状态与不重放语义）。
  sleep 180
done
