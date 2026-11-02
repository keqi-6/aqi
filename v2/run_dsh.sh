#!/bin/bash
# 用 DSH headless 驱动 v2 CLI；沙箱按本机环境显式设为 full-access。
set -euo pipefail
KEY=$(python3 - <<'PY'
import json
c=json.load(open('/opt/astrbot/data/cmd_config.json',encoding='utf-8-sig'))
src={x['id']:x for x in c['provider_sources']}['deepseek_source']
k=src['key'][0] if isinstance(src['key'],list) else src['key']
print(k)
PY
)
export DEEPSEEK_API_KEY="$KEY"
export DSH_PERMISSION_MODE=danger-full-access
exec dsh --profile headless "$@"
