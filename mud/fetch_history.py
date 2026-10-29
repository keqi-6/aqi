"""拉取指定群今天之前的聊天记录（按 message_seq 向前翻页）。"""
import json, os, sys, time, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

GID = int(os.environ.get("AQI_QQ_GROUP") or 0)
if not GID:
    sys.exit("AQI_QQ_GROUP is required")
URL = "http://127.0.0.1:3000/get_group_msg_history"
TZ = ZoneInfo("Asia/Shanghai")

def call(seq=None, count=100):
    payload = {"group_id": GID, "count": count}
    if seq is not None: payload["message_seq"] = seq
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=20))
    return (d.get("data") or {}).get("messages") or []

def fetch_days(days=1):
    start = datetime.now(TZ).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    seen, out, seq = set(), [], None
    for _ in range(40):
        batch = call(seq)
        if not batch: break
        older = 0
        for m in batch:
            mid = m.get("message_id")
            if mid in seen: continue
            seen.add(mid)
            if m.get("time", 0) >= start:
                out.append(m)
            older += 1
        if min(m.get("time", 0) for m in batch) < start: break
        seq = min(m.get("message_seq") for m in batch)
        if not seq: break
        time.sleep(0.4)
    out.sort(key=lambda m: m.get("time", 0))
    return out

if __name__ == "__main__":
    msgs = fetch_days(1)
    with open("/tmp/qq_today.jsonl", "w", encoding="utf-8") as f:
        for m in msgs:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print("今天消息条数:", len(msgs))
