#!/bin/bash
# 把仓库里的插件同步到 AstrBot（改完记得先 commit）
set -e
ROOT="${AQI_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
for d in "$ROOT"/plugins/*/; do
  name=$(basename "$d")
  rm -rf "/opt/astrbot/data/plugins/$name"
  cp -r "$d" "/opt/astrbot/data/plugins/$name"
  echo "synced $name"
done
