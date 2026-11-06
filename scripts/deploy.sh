#!/usr/bin/env bash
# 新设备一键：克隆后进入仓库目录执行 bash scripts/deploy.sh [--start]
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
bash "$ROOT/scripts/bootstrap.sh"
if [ "${1:-}" = "--start" ]; then
  python3 "$ROOT/mud/svc.py" start || true
fi
echo "部署完成。未自动处理：DEEPSEEK_API_KEY、mud_creds.json、QQ/NapCat 登录。"
