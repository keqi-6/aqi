#!/usr/bin/env bash
# 新设备初始化：目录、依赖、配置模板、自检
set -e
ROOT="${AQI_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
export AQI_ROOT="$ROOT"
export AQI_MUD="$ROOT/mud"
if [ "${1:-}" = "--instance" ]; then
  [ "$#" -eq 2 ] || { echo '用法: bootstrap.sh --instance /绝对路径' >&2; exit 2; }
  export AQI_INSTANCE="$2"
  exec python3 "$AQI_MUD/aqi/core/paths.py" --init-instance
fi
if [ -n "${AQI_INSTANCE:-}" ]; then
  echo '新角色初始化请使用 --instance；拒绝运行旧 QQ bootstrap' >&2
  exit 2
fi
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

# AstrBot 配置（只在缺失时复制，避免覆盖线上配置）
ASTRBOT="${ASTRBOT_DIR:-/opt/astrbot}"
if [ -d "$ASTRBOT" ]; then
  mkdir -p "$ASTRBOT/data/config"
  for f in "$ROOT"/configs/astrbot/*.json; do
    [ -e "$f" ] || continue
    base=$(basename "$f")
    [ "$base" = "cmd_config.template.json" ] && continue
    [ -f "$ASTRBOT/data/config/$base" ] || { cp "$f" "$ASTRBOT/data/config/$base"; echo "配置: $base"; }
  done
  if [ ! -f "$ASTRBOT/data/cmd_config.json" ] && [ -f "$ROOT/configs/astrbot/cmd_config.template.json" ]; then
    if [ -n "${DEEPSEEK_API_KEY:-}" ]; then
      sed "s/__DEEPSEEK_API_KEY__/$DEEPSEEK_API_KEY/" "$ROOT/configs/astrbot/cmd_config.template.json" > "$ASTRBOT/data/cmd_config.json"
      echo "已生成 cmd_config.json"
    else
      echo "⚠ 缺 DEEPSEEK_API_KEY，未生成 cmd_config.json"
    fi
  fi
  # 我们的插件
  mkdir -p "$ASTRBOT/data/plugins"
  for d in "$ROOT"/plugins/*/; do
    name=$(basename "$d")
    [ -d "$ASTRBOT/data/plugins/$name" ] || cp -r "$d" "$ASTRBOT/data/plugins/$name"
  done
fi

# 第三方插件（缺失才克隆）
declare -A EXT=(
 [linxi]=https://github.com/MagicalYuYu/astrbot_plugin_smart_wakeup
 [astrbot_plugin_angel_heart]=https://github.com/kawayiYokami/astrbot_plugin_angel_heart
 [astrbot_plugin_emoji_like]=https://github.com/Zhalslar/astrbot_plugin_emoji_like
 [astrbot_plugin_meme_manager]=https://github.com/anka-afk/astrbot_plugin_meme_manager
 [astrbot_plugin_pokepro]=https://github.com/Zhalslar/astrbot_plugin_pokepro
 [astrbot_plugin_qqprofile]=https://github.com/Zhalslar/astrbot_plugin_qqprofile
 [sender_tag]=https://github.com/RandyLuaW/astrbot_plugin_sender_tag
)
if [ -d "$ASTRBOT/data/plugins" ]; then
  for name in "${!EXT[@]}"; do
    if [ ! -d "$ASTRBOT/data/plugins/$name" ]; then
      git clone -q --depth 1 "${EXT[$name]}" "$ASTRBOT/data/plugins/$name" 2>/dev/null \
        && echo "插件: $name" || echo "⚠ 插件克隆失败: $name"
    fi
  done
fi
[ -f "$ROOT/patches/apply_linxi_fixes.py" ] && python3 "$ROOT/patches/apply_linxi_fixes.py" 2>/dev/null || true

echo "== 外部组件检查 =="
for c in astrbot Xvfb ffmpeg; do command -v "$c" >/dev/null && echo "✅ $c" || echo "❌ 缺 $c"; done
echo "需要手动：DEEPSEEK_API_KEY（环境变量）、mud_creds.json、QQ/NapCat 登录"
echo "== 自检 =="
cd "$AQI_MUD"
AQI_EMBED_DISABLED=1 python3 tests/test_core.py
# 第三方插件（缺失才克隆）
declare -A EXT=(
 [linxi]=https://github.com/MagicalYuYu/astrbot_plugin_smart_wakeup
 [astrbot_plugin_angel_heart]=https://github.com/kawayiYokami/astrbot_plugin_angel_heart
 [astrbot_plugin_emoji_like]=https://github.com/Zhalslar/astrbot_plugin_emoji_like
 [astrbot_plugin_meme_manager]=https://github.com/anka-afk/astrbot_plugin_meme_manager
 [astrbot_plugin_pokepro]=https://github.com/Zhalslar/astrbot_plugin_pokepro
 [astrbot_plugin_qqprofile]=https://github.com/Zhalslar/astrbot_plugin_qqprofile
 [sender_tag]=https://github.com/RandyLuaW/astrbot_plugin_sender_tag
)
if [ -d "$ASTRBOT/data/plugins" ]; then
  for name in "${!EXT[@]}"; do
    if [ ! -d "$ASTRBOT/data/plugins/$name" ]; then
      git clone -q --depth 1 "${EXT[$name]}" "$ASTRBOT/data/plugins/$name" 2>/dev/null \
        && echo "插件: $name" || echo "⚠ 插件克隆失败: $name"
    fi
  done
fi
[ -f "$ROOT/patches/apply_linxi_fixes.py" ] && python3 "$ROOT/patches/apply_linxi_fixes.py" 2>/dev/null || true

echo "== 外部组件检查 =="
for c in astrbot ffmpeg Xvfb; do command -v "$c" >/dev/null && echo "✅ $c" || echo "❌ 缺 $c"; done
echo "完成。运行服务：python3 mud/svc.py start"
