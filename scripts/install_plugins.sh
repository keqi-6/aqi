#!/bin/bash
# 安装/更新 AstrBot 侧第三方插件（群聊接话时机交给 AngelHeart）
set -u
cd /opt/astrbot/data/plugins || exit 1
if [ ! -d astrbot_plugin_angel_heart ]; then
  git clone --depth 1 https://github.com/kawayiYokami/astrbot_plugin_angel_heart.git
fi
echo "插件就位；首次加载时 AstrBot 会自动安装 requirements.txt 依赖"
echo "配置：/opt/astrbot/data/config/astrbot_plugin_angel_heart_config.json（秘书模型 analyzer_model）"
echo "注意：不要同时开 linxi 的概率唤醒和本插件，会重复回复"
