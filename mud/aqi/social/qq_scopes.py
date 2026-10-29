"""QQ 会话注册表：新群/新私聊第一次到达就 active，不依赖群号清单。"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "qq_scopes"


def ensure(key, kind="", title="", group_id="", peer_id=""):
    key = str(key or "").strip()
    if not key.startswith(("qq:group:", "qq:private:")):
        raise ValueError("qq scope key must be qq:group:<id> or qq:private:<peer>")
    d = runtime.load(KEY, {}) or {}
    now = time.time()
    s = d.get(key)
    if not s:
        s = {"key": key, "kind": str(kind or ("private" if key.startswith("qq:private:") else "group")),
             "state": "active", "first_seen": now, "last_seen": now,
             "title": str(title or ""), "group_id": str(group_id or ""),
             "peer_id": str(peer_id or ""), "source": "inbound",
             "policy": {"mode": "normal"}}
        d[key] = s
    else:
        expected = str(kind or ("private" if key.startswith("qq:private:") else "group"))
        if expected:
            s["kind"] = expected
        s["last_seen"] = now
        if title:
            s["title"] = str(title)
        if group_id:
            s["group_id"] = str(group_id)
        if peer_id:
            s["peer_id"] = str(peer_id)
        s["state"] = "active"
    runtime.save(KEY, d)
    return s



def ensure_for_event(group_id="", private=False, peer_id="", title=""):
    """图片/空文本事件也能先注册 scope；不依赖 message_str。"""
    gid = str(group_id or "").strip()
    peer = str(peer_id or "").strip()
    if private:
        key = "qq:private:" + (peer or "unknown")
    else:
        key = "qq:group:" + (gid or "unknown")
    return ensure(key, kind=("private" if private else "group"), title=title,
                  group_id=(gid if not private else ""),
                  peer_id=(peer if private else ""))


def get(key):
    return (runtime.load(KEY, {}) or {}).get(str(key or ""))


def active(key):
    s = get(key) or {}
    return s.get("state") == "active"
