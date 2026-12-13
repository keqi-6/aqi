#!/usr/bin/env bash
# 只读健康检查：不写 status.json、不发 QQ、不重启任何东西。
# 只把“核心”判死：NapCat WebUI、cli_service；emb/AstrBot 可能因首次下载模型
# 或初始化而晚就绪，只提示不判死，避免 start_period 内反复 unhealthy。
set -uo pipefail

fail=0

if ! (echo >"/dev/tcp/127.0.0.1/6099") 2>/dev/null; then
  echo "napcat webui 6099 down"
  fail=1
fi

pgrep -f 'aqi2/cli_service[.]py' >/dev/null || { echo "cli_service down"; fail=1; }

for p in 8765 6185; do
  (echo >"/dev/tcp/127.0.0.1/$p") 2>/dev/null || echo "warn: port $p not ready"
done

exit "$fail"
