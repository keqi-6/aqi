"""感知总线：QQ 与 MUD 的事件汇入同一条流（对齐 projectBEA 的 one bus）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json, os, time, threading, uuid

BUS = MUD + "/bus.jsonl"
_lock = threading.Lock()

def qq_tags(group_id="", private=False, addressed=False):
    """QQ 事件的协议标签：群/私聊、可见性、是否点名；不从文本猜。"""
    out = {"channel": "qq:private" if private else "qq:group",
           "visibility": "private" if private else "public",
           "addressed": bool(addressed)}
    if group_id:
        out["group_id"] = str(group_id)
    return out


def qq_out_tags(group_id="", private=False):
    """出站事件的标签：target 与入站同一套命名，便于路由。"""
    out = qq_tags(group_id, private=private, addressed=False)
    out["target"] = "qq:private" if private else "qq:group"
    return out


def private_refs(seconds=86400):
    """窗口内私聊事件的 id 集合；用于拒绝 private→public 引用。"""
    return {r.get("id") for r in recent(seconds)
            if r.get("id") and r.get("visibility") == "private"}


def push(source, kind, text, who="", **fields):
    """所有经历的统一入口。fields 可带 type/refs/salience/confidence/world 等结构化信息。"""
    rec = {"id": fields.pop("id", None) or uuid.uuid4().hex,
           "ts": time.time(), "t": time.strftime("%m-%d %H:%M"), "source": source,
           "kind": kind, "who": who, "text": str(text)[:300]}
    rec.update({k: v for k, v in fields.items() if v is not None})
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
