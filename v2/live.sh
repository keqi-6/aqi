#!/bin/bash
# 一轮“自主生活”：首次创建 session，之后 --session-id 续用。
set -euo pipefail
SID_FILE=/tmp/aqi_v2_session.id
LOG=/tmp/aqi_v2_live.jsonl
ARGS=(--json)
if [ -f "$SID_FILE" ]; then
  ARGS+=(--session-id "$(cat "$SID_FILE")")
fi
PROMPT="$(cat /opt/qqbot/v2/LIVE_PROMPT.md)

（现在是 $(date '+%Y-%m-%d %H:%M %Z')。这是你连续生活里的一轮；按上面的方式自己决定做什么。）"
OUT=$(/opt/qqbot/v2/run_dsh.sh "${ARGS[@]}" "$PROMPT")
printf '%s\n' "$OUT" >> "$LOG"
printf '%s\n' "$OUT" | python3 -c '
import json, sys
sid = ""
for line in sys.stdin:
    try:
        ev = json.loads(line)
    except Exception:
        continue
    if ev.get("type") == "session" and ev.get("sessionId"):
        sid = ev["sessionId"]
    if ev.get("type") == "final":
        print(ev.get("text") or "")
if sid:
    open("/tmp/aqi_v2_session.id", "w").write(sid)
' 
