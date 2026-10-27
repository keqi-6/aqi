#!/usr/bin/env bash
# 新设备初始化：目录、依赖、配置模板、自检
set -e
ROOT="${AQI_ROOT:-$(cd "$(dirname "$0")" && pwd)}"
export AQI_ROOT="$ROOT"
export AQI_MUD="$ROOT/mud"
export AQI_DATA="$ROOT/data"
echo "使用根目录: $ROOT"
mkdir -p "$AQI_DATA/backup" "$ROOT/logs"
if [ ! -f "$ROOT/mud_creds.json" ]; then
  cat > "$ROOT/mud_creds.json.example" <<'JSON'
{"english": "your_account", "chinese": "你的角色名", "password": "你的密码"}
JSON
  chmod 600 "$ROOT/mud_creds.json.example"
  echo "⚠ 请复制 mud_creds.json.example 为 mud_creds.json（不会被提交）"
fi
python3 -m pip install -q -r "$ROOT/requirements.txt" 2>/dev/null || echo "依赖安装跳过（可能无网络）"
echo "== 自检 =="
cd "$AQI_MUD"
AQI_EMBED_DISABLED=1 python3 tests/test_core.py
echo "== 外部组件检查 =="
for c in astrbot ffmpeg Xvfb; do command -v "$c" >/dev/null && echo "✅ $c" || echo "❌ 缺 $c"; done
echo "完成。运行服务：python3 mud/svc.py start"
