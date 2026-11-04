#!/usr/bin/env bash
# 只读健康检查：不写 status.json、不发 QQ、不重启任何东西。
set -uo pipefail

fail=0
for p in 6099 8765 6185; do
  if (echo >"/dev/tcp/127.0.0.1/$p") 2>/dev/null; then
    :
  else
    echo "port $p down"
    fail=1
  fi
done

pgrep -f 'aqi2/cli_service[.]py' >/dev/null || { echo "cli_service down"; fail=1; }

exit "$fail"
