"""感知总线：QQ 与 MUD 的事件汇入同一条流（对齐 projectBEA 的 one bus）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json, os, time, threading

BUS = MUD + "/bus.jsonl"
_lock = threading.Lock()

def push(source, kind, text, who=""):
    rec = {"ts": time.time(), "t": time.strftime("%m-%d %H:%M"), "source": source,
           "kind": kind, "who": who, "text": str(text)[:300]}
    with _lock:
        with open(BUS, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec

def recent(seconds=3600, source=None, n=20):
    if not os.path.exists(BUS): return []
    now = time.time(); out = []
    for line in open(BUS, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if now - r["ts"] > seconds: continue
        if source and r["source"] != source: continue
        out.append(r)
    return out[-n:]

def unread_qq(seconds=1800):
    return [r for r in recent(seconds, "qq") if r["kind"] == "in"]
