#!/bin/bash
# 把仓库里的插件同步到 AstrBot（改完记得先 commit）
set -e
for d in ${AQI_ROOT:-/opt/qqbot}/plugins/*/; do
  name=$(basename "$d")
  rm -rf "/opt/astrbot/data/plugins/$name"
  cp -r "$d" "/opt/astrbot/data/plugins/$name"
  echo "synced $name"
done
