"""感知总线：QQ 与 MUD 的事件汇入同一条流（对齐 projectBEA 的 one bus）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import fcntl, json, os, time, threading, uuid

from aqi.core.paths import rt
BUS = rt("bus.jsonl")
_lock = threading.Lock()

def conversation_key(group_id="", private=False, peer_id=""):
    """具体会话实例；缺 group/peer 时标 unknown，不冒充具体会话。"""
    if private:
        return "qq:private:" + (str(peer_id or "") or "unknown")
    return "qq:group:" + (str(group_id or "") or "unknown")


def qq_tags(group_id="", private=False, addressed=False, peer_id=""):
    """QQ 事件的协议标签：频道类型 + 具体会话 key；不从文本猜。"""
    out = {"channel": "qq:private" if private else "qq:group",
           "channel_type": "qq:private" if private else "qq:group",
           "surface": "qq:private" if private else "qq:group",
           "conversation_key": conversation_key(group_id, private, peer_id),
           "visibility": "private" if private else "public",
           "addressed": bool(addressed)}
    if group_id:
        out["group_id"] = str(group_id)
    out["peer_id"] = str(peer_id or "")
    if peer_id:
        out["author_identity"] = "qq:" + str(peer_id)
    return out


def qq_out_tags(group_id="", private=False, peer_id=""):
    """出站事件的标签：target 与入站同一套命名，便于路由。"""
    out = qq_tags(group_id, private=private, addressed=False, peer_id=peer_id)
    out["target"] = "qq:private" if private else "qq:group"
    # 出站时 peer_id 是收件人，不是作者；作者是阿栖。
    out.pop("author_identity", None)
    if peer_id:
        out["addressee_identity"] = "qq:" + str(peer_id)
    return out


def private_refs(seconds=86400):
    """窗口内私聊事件的 id 集合；用于拒绝 private→public 引用。"""
    return {r.get("id") for r in recent(seconds)
            if r.get("id") and r.get("visibility") == "private"}


def _sync_notification(stream):
    """重复行也须补同步：可读并不能证明上次fsync已经成功。"""
    stream.flush()
    os.fsync(stream.fileno())
    directory = os.open(os.path.dirname(BUS) or ".", os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def push(source, kind, text, who="", once=False, **fields):
    """所有经历的统一入口。fields 可带 type/refs/salience/confidence/world 等结构化信息。"""
    if once and not fields.get("id"):
        raise ValueError("durable notification requires an explicit id")
    rec = {"id": fields.pop("id", None) or uuid.uuid4().hex,
           "ts": time.time(), "t": time.strftime("%m-%d %H:%M"), "source": source,
           "kind": kind, "who": who, "text": str(text)[:300]}
    rec.update({k: v for k, v in fields.items() if v is not None})
    with _lock:
        with open(BUS, "a+", encoding="utf-8") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            if once:
                f.seek(0)
                for line in f:
                    previous = json.loads(line)  # 截断/损坏时闭锁，不能猜测是否已发送。
                    if previous.get("id") == rec["id"]:
                        stable = lambda row: {k: v for k, v in row.items() if k not in ("ts", "t")}
                        if stable(previous) != stable(rec):
                            raise ValueError("conflicting notification identity")
                        _sync_notification(f)
                        return previous
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if once:
                _sync_notification(f)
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
