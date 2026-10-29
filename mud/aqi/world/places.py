"""已知地点：place_learned 的唯一读写入口。
world.water_here/food_here 只是“此刻在这里确认过”的快捷标记，不另存一份地点表。
"""
from aqi.core import runtime

KEY = "place_learned"
META_KEY = "place_meta"
KINDS = ("water", "food", "sleep", "shop", "npc", "quest")

def load():
    d = runtime.load(KEY, {})
    for k in KINDS:
        d.setdefault(k, [])
    return d

def save(d):
    runtime.save(KEY, d)

def learn(kind, room, source="observed", conf=0.7, evidence="", extra=None):
    if not kind or not room:
        return False
    d = load()
    arr = d.setdefault(kind, [])
    room = str(room)
    if room not in arr:
        arr.append(room)
        arr[:] = arr[-20:]
        save(d)
    try:
        meta = runtime.load(META_KEY, {})
        k = f"{kind}:{room}"
        old = meta.get(k) or {}
        meta[k] = {"source": source or old.get("source") or "observed",
                   "conf": max(float(old.get("conf") or 0), float(conf or 0.7)),
                   "evidence": evidence or old.get("evidence") or "",
                   "ts": __import__("time").time()}
        for _ek, _ev in (extra or {}).items():
            if _ev is not None:
                meta[k][_ek] = _ev
        runtime.save(META_KEY, meta)
    except Exception:
        pass
    return True

def forget(kind, room):
    d = load()
    arr = d.get(kind) or []
    if room in arr:
        d[kind] = [x for x in arr if x != room]
        save(d)
        try:
            meta = runtime.load(META_KEY, {})
            meta.pop(f"{kind}:{room}", None)
            runtime.save(META_KEY, meta)
        except Exception:
            pass
        return True
    return False

_RANK = {"confirmed": 3, "suspect": 2, "observed": 1}


def known(kind, last=True):
    """返回证据最强的房间：fill 验证 > LLM 感知 > 未分级的旧记录。

    不再取“列表最后一项”——那等于谁最后写谁算数。
    """
    arr = list(load().get(kind) or [])
    if not arr:
        return ""
    if not last:
        return arr
    meta = runtime.load(META_KEY, {})

    def _key(r):
        m = meta.get(f"{kind}:{r}") or {}
        return (_RANK.get(m.get("source"), 0), float(m.get("ts") or 0))

    return max(arr, key=_key)

def mark_denied(kind, room, why=""):
    """协议明确失败（如“这里没有地方可以装水”）：记住“这里不是”。"""
    try:
        import time as _t
        meta = runtime.load(META_KEY, {})
        k = f"{kind}:{room}"
        old = meta.get(k) or {}
        meta[k] = {"source": "denied", "conf": 0.0, "status": "denied",
                   "evidence": why or old.get("evidence") or "", "ts": _t.time()}
        runtime.save(META_KEY, meta)
        return True
    except Exception:
        return False


def denied(kind, room, ttl=7 * 86400):
    try:
        import time as _t
        m = runtime.load(META_KEY, {}).get(f"{kind}:{room}") or {}
        if m.get("status") != "denied":
            return False
        return _t.time() - float(m.get("ts") or 0) <= ttl
    except Exception:
        return False


def set_here(world, kind, room):
    if not kind:
        return
    world[f"{kind}_here"] = room

def clear_here(world, kind):
    world[f"{kind}_here"] = None

def here(world, kind, room):
    return (world or {}).get(f"{kind}_here") == room


def info(kind, room):
    try:
        return runtime.load(META_KEY, {}).get(f"{kind}:{room}") or {}
    except Exception:
        return {}
