#!/bin/bash
# 一键拉起整套（手机重启后用）：QQ → 嵌入服务 → AstrBot → MUD → 保活/主动说话/面板
set -u
export PATH="$HOME/.local/bin:$PATH"
export TZ=Asia/Shanghai

# 1) QQ + NapCat（内部会处理 Xvfb / 快速登录 / 密码回退）
if ! pgrep -x qq >/dev/null; then
  echo "[1/6] 启动 QQ"; bash ${AQI_ROOT:-/opt/qqbot}/start.sh >/dev/null 2>&1; sleep 50
else echo "[1/6] QQ 已在"; fi

# 2) 本地嵌入服务
if ! curl -s -m 3 http://127.0.0.1:8765/health >/dev/null 2>&1; then
  echo "[2/6] 启动嵌入服务"
  (cd ${AQI_ROOT:-/opt/qqbot} && setsid env HF_ENDPOINT=https://hf-mirror.com ./emb/bin/python -m uvicorn mud.emb_server:app --host 127.0.0.1 --port 8765 >> /tmp/emb_server.log 2>&1 &)
  sleep 15
else echo "[2/6] 嵌入服务已在"; fi

# 3) AstrBot
if ! pgrep -f 'astrbot run' >/dev/null; then
  echo "[3/6] 启动 AstrBot"
  (cd /opt/astrbot && setsid env TZ=Asia/Shanghai astrbot run >/tmp/astrbot.log 2>&1 &)
  sleep 35
else echo "[3/6] AstrBot 已在"; fi

# 4) MUD 会话
if ! pgrep -f 'session[.]py' >/dev/null; then
  echo "[4/6] 连接 MUD"; bash ${AQI_ROOT:-/opt/qqbot}/mud/boot.sh >/dev/null 2>&1
else echo "[4/6] MUD 已在"; fi

# 5) 保活 + 主动说话 + 守护
pgrep -f 'keepalive[.]sh' >/dev/null || (setsid bash ${AQI_ROOT:-/opt/qqbot}/mud/keepalive.sh >/dev/null 2>&1 &)
pgrep -f 'spont[.]sh' >/dev/null || (setsid bash ${AQI_ROOT:-/opt/qqbot}/mud/spont.sh >/dev/null 2>&1 &)
pgrep -f 'daemon[.]sh' >/dev/null || (setsid bash ${AQI_ROOT:-/opt/qqbot}/mud/daemon.sh >/dev/null 2>&1 &)
# inner tick：内心连续想法；svc.start 对已存在进程 no-op
python3 ${AQI_ROOT:-/opt/qqbot}/mud/svc.py start inner >>/tmp/inner_guard.log 2>&1
echo "[5/6] 保活/主动说话/守护/内心已就位"

# 6) 面板
pgrep -f 'panel[.]py' >/dev/null || (cd ${AQI_ROOT:-/opt/qqbot} && setsid python3 panel.py >/tmp/panel.log 2>&1 &)
echo "[6/6] 面板已就位"

sleep 2; python3 ${AQI_ROOT:-/opt/qqbot}/healthcheck.py | tail -9
