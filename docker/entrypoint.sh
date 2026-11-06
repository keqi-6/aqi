#!/usr/bin/env bash
# 全栈容器入口：单实例锁 → 首次 bootstrap → QQ/NapCat → 应用服务 → 守护。
# 代码不在这里；仓库由 compose 挂到 $AQI_ROOT，运行态也跟着仓库走（一个宿主一个她）。
set -euo pipefail

ROOT="${AQI_ROOT:-/opt/qqbot}"
MUD="${AQI_MUD:-$ROOT/mud}"
DATA="${AQI_DATA:-$ROOT/data}"
mkdir -p "$DATA" /opt/astrbot/data

log() { echo "[aqi] $*"; }

# 同一份 checkout 只允许一个实例。flock 在所有平台不一定支持：
# rc=1 表示锁被占用（另一个实例在跑）；rc>1 表示文件系统不支持，降级为警告，
# 此时由 container_name 与宿主端口占用兜底。
exec 9>"$ROOT/.aqi-instance.lock"
rc=0
flock -n 9 || rc=$?
if [ "$rc" -eq 1 ]; then
  log "另一个实例正持有 $ROOT/.aqi-instance.lock，拒绝启动（一个宿主只有一个她）"
  exit 1
elif [ "$rc" -gt 1 ]; then
  log "警告：当前文件系统不支持 flock，单实例改由容器名/端口保证"
fi

if [ ! -f /opt/astrbot/data/.aqi-bootstrapped ]; then
  log "首次初始化：bootstrap（配置模板/插件克隆/补丁/自检）"
  # bootstrap.sh 会 export AQI_DATA=$ROOT/data 并跑测试；在临时副本里跑，
  # 避免测试碰到宿主仓库里的真实记忆（AGENTS：测试不得写生产）。
  BOOT="$(mktemp -d)"
  rsync -a \
    --exclude=.git --exclude=.env --exclude=data --exclude=emb --exclude=NapCat \
    --exclude='*.deb' --exclude='*.zip' --exclude='__pycache__' \
    --include='mud/project.json' --exclude='mud/*.json' --exclude='mud/*.jsonl' \
    "$ROOT"/ "$BOOT"/
  AQI_ROOT="$BOOT" bash "$BOOT/scripts/bootstrap.sh" || log "bootstrap 未全部成功，继续启动；详见上方输出"
  rm -rf "$BOOT"
  if [ -f /opt/astrbot/data/cmd_config.json ]; then
    touch /opt/astrbot/data/.aqi-bootstrapped
  else
    log "未生成 cmd_config.json（DEEPSEEK_API_KEY 为空？），下次启动会重试 bootstrap"
  fi
fi

# 仓库插件同步到 AstrBot 宿主：复制而不是 symlink（改前备份、改后 md5 是宿主侧规则）
mkdir -p /opt/astrbot/data/plugins
for d in "$ROOT"/plugins/*/; do
  [ -d "$d" ] || continue
  name="$(basename "$d")"
  [ -d "/opt/astrbot/data/plugins/$name" ] || cp -r "$d" "/opt/astrbot/data/plugins/$name"
done

# 本地嵌入服务 venv：svc.py 默认用 $ROOT/emb/bin/python，首次在容器里建
if [ ! -x "$ROOT/emb/bin/python" ]; then
  log "创建 emb venv"
  uv venv "$ROOT/emb" --python 3.12 >/dev/null
  uv pip install --python "$ROOT/emb/bin/python" -r "$ROOT/requirements.txt" >/dev/null
fi

log "启动 QQ/NapCat（首次在 6099 WebUI 扫码登录）"
bash /app/entrypoint.sh &
NAP=%!

# 先等 WebUI，不等登录；登录是人的动作
for _ in $(seq 1 60); do
  (echo >/dev/tcp/127.0.0.1/6099) 2>/dev/null && break
  sleep 2
done

log "启动 emb / AstrBot"
cd "$ROOT"
"$ROOT/emb/bin/python" -m uvicorn mud.emb_server:app --host 127.0.0.1 --port 8765 >>/tmp/emb.log 2>&1 &
EMB=$!
( cd /opt/astrbot && exec astrbot run ) >>/tmp/astrbot.log 2>&1 &
AST=$!

log "启动身体与循环"
python3 "$MUD/aqi2/cli_service.py" >>/tmp/cli_service.log 2>&1 &
CLI=$!
for _ in $(seq 1 30); do [ -S /tmp/aqi2_cli.sock ] && break; sleep 1; done

bash "$MUD/daemon.sh" >>/tmp/daemon.log 2>&1 &
DAEMON=$!
python3 "$MUD/inner_tick.py" >>/tmp/inner.log 2>&1 &
INNER=$!
bash "$MUD/spont.sh" >>/tmp/spont.log 2>&1 &
SPONT=$!

shutdown() {
  log "收到退出信号，停止子进程"
  kill -TERM "$NAP" "$EMB" "$AST" "$CLI" "$DAEMON" "$INNER" "$SPONT" 2>/dev/null || true
  wait || true
}
trap shutdown TERM INT

# 关键进程死掉就整体退出，交给 restart 策略；容器里不做半吊子自愈
while kill -0 "$CLI" 2>/dev/null \
   && kill -0 "$AST" 2>/dev/null \
   && kill -0 "$NAP" 2>/dev/null; do
  sleep 15
done
log "关键进程退出，容器退出等待重启"
exit 1
