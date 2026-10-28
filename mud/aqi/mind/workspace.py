"""多通道注意力：游戏 / QQ / 内心各自有焦点，全局只广播，不跨通道抢占。
- 每个通道内部仍有焦点、滞后与重复抑制
- broadcast 同时保留多个世界的内容（人能一边聊天一边走路）
- 旧的单 focus 文件会自动迁移
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "workspace"
TTL = 120
HYST = 0.15
CHANNELS = ("mud", "qq", "inner")

def _blank():
    return {"channels": {}, "broadcast": [], "updated": 0}

def _migrate(d):
    """旧格式 {focus:{kind...}} → 对应通道。"""
    if not d: return _blank()
    if "channels" in d:
        d.setdefault("broadcast", [])
        return d
    f = d.get("focus") or {}
    ch = "qq" if f.get("kind") == "qq" else "mud"
    out = _blank()
    if f:
        out["channels"][ch] = {"focus": {**f, "channel": ch}, "items": [f], "updated": time.time()}
    return out

def _load():
    return _migrate(runtime.load(KEY, {}))

def _prune(ch, now=None):
    now = now or time.time()
    items = []
    for it in (ch.get("items") or []):
        if now - float(it.get("since") or 0) <= float(it.get("ttl") or TTL):
            items.append(it)
    ch["items"] = items[-8:]
    f = ch.get("focus")
    if f and now - float(f.get("since") or 0) > float(f.get("ttl") or TTL):
        ch["focus"] = items[-1] if items else None
    return ch

def _score(it):
    return float(it.get("score") or 0) - 0.08 * int(it.get("repeat", 0))

def _channel(d, name):
    return d.setdefault("channels", {}).setdefault(name, {"focus": None, "items": [], "updated": 0})

def _offer(d, name, text, score=0.5, source="", ttl=TTL, why=""):
    now = time.time(); ch = _prune(_channel(d, name), now)
    text = str(text)[:80]
    # 重复抑制：同一句话反复出现，权重递减
    rep = sum(1 for it in (ch.get("items") or [])[-5:] if it.get("text") == text)
    it = {"channel": name, "kind": name, "text": text, "score": float(score),
          "source": source, "since": now, "ttl": ttl, "why": why, "repeat": rep}
    ch["items"].append(it); ch["items"] = ch["items"][-8:]
    cur = ch.get("focus")
    if not cur or _score(it) >= _score(cur) + HYST:
        ch["focus"] = it
    ch["updated"] = now
    d["broadcast"] = _broadcast(d, now)
    return it

def offer(kind, text, score=0.5, source="", ttl=TTL, why=""):
    """只投递到某个通道，不抢别的通道的焦点。"""
    name = kind if kind in CHANNELS else ("qq" if kind == "qq" else "mud")
    d = _load(); it = _offer(d, name, text, score, source, ttl, why)
    runtime.save(KEY, d)
    return it

def _broadcast(d, now=None):
    now = now or time.time()
    out = []
    for name in CHANNELS:
        ch = d.get("channels", {}).get(name) or {}
        f = _prune(ch, now).get("focus")
        if f and now - float(f.get("since") or 0) <= float(f.get("ttl") or TTL):
            out.append(f)
    out.sort(key=lambda x: -_score(x))
    return out

def broadcast():
    d = _load(); items = _broadcast(d)
    return items

def focus(name=None):
    if name:
        ch = _load().get("channels", {}).get(name) or {}
        return _prune(ch).get("focus") or {}
    b = broadcast()
    return b[0] if b else {}

def _mud_candidates(state, world, now, qq=None):
    from aqi.mind import attention, intentions, plan, info
    cands = []
    try:
        cands += [{"kind": "attention", "text": n, "score": s, "why": w}
                  for n, s, w in attention.candidates(state, world, qq or [], None,
                     intent=(intentions.current() or {}).get("goal"),
                     objectives=__import__("aqi.mind.objectives", fromlist=["pending"]).pending(),
                     hp_status=None)]
    except Exception:
        pass
    try:
        if plan.active(world):
            cands.append({"kind": "plan", "text": "按计划：" + str((world.get("plan") or {}).get("goal", ""))[:30],
                          "score": 1.1, "why": "已经承诺的路线"})
    except Exception:
        pass
    try:
        for k, v in info.gaps().items():
            if not v.get("known") and not v.get("closed"):
                cands.append({"kind": "info", "text": "补信息：" + str(v.get("question") or k)[:30],
                              "score": 0.7, "why": "不知道才要找"})
    except Exception:
        pass
    return cands

def tick(state, world, qq=None):
    """每个决策周期：只刷新本进程所属通道（默认 mud），并重算广播。"""
    now = time.time(); d = _load()
    cands = _mud_candidates(state, world, now, qq=qq)
    if not cands:
        cands = [{"kind": "idle", "text": "没什么非做不可的", "score": 0.1}]
    cands.sort(key=lambda x: -x.get("score", 0))
    ch = _channel(d, "mud")
    for c in cands[:5]:
        # 直接改通道内部，避免多次落盘
        _raw = ch.setdefault("items", [])
        _raw.append({"channel": "mud", "kind": "mud", "text": str(c.get("text", ""))[:80],
                     "score": float(c.get("score", 0)), "source": c.get("kind", ""),
                     "since": now, "ttl": TTL, "why": c.get("why", ""), "repeat": 0})
    ch["items"] = ch["items"][-8:]
    best = max(ch["items"], key=_score)
    cur = ch.get("focus")
    if not cur or _score(best) >= _score(cur) + HYST:
        ch["focus"] = best
    ch["updated"] = now
    d["broadcast"] = _broadcast(d, now)
    runtime.save(KEY, d)
    return {"channels": d.get("channels", {}), "broadcast": d["broadcast"], "focus": d["broadcast"][0] if d["broadcast"] else {}}

def release(name):
    d = _load(); ch = d.get("channels", {}).get(name)
    if ch:
        ch["focus"] = None
        d["broadcast"] = _broadcast(d)
        runtime.save(KEY, d)

def brief(name=None):
    if name:
        f = focus(name)
        return f"{f.get('text','')}（{f.get('why','') or f.get('source','')}）" if f else ""
    b = broadcast()
    if not b: return ""
    return "；".join(f"[{x.get('channel','')}] {x.get('text','')}" for x in b[:3])
