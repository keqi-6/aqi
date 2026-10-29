"""QQ 侧的记忆召回：排除"刚说的这句"，取更早的相关对话。
"""
import sys, time, re
sys.path.insert(0, "/opt/qqbot/mud")

def _norm(t):
    return re.sub(r"\s+", "", str(t or "").lower())[:80]

def recall_for(message, k=3, world="qq", allow_private=False):
    from aqi.memory import memories
    rows = memories.recall(message or "最近聊过什么", k=max(8, k * 3), world=world,
                           allow_private=allow_private)
    if world == "qq":
        try: rows += memories.recall(message or "最近聊过什么", k=max(6, k * 2),
                                     world="shared", allow_private=allow_private)
        except Exception: pass
    cur = _norm(message)
    out, seen = [], set()
    now = time.time()
    for r in rows:
        t = str(r.get("text") or "")
        if not t: continue
        if cur and (_norm(t) == cur or cur in _norm(t)): continue
        # 太新的（刚刚写入的当前消息）也跳过
        try:
            if now - float(r.get("created") or r.get("ts") or 0) < 5: continue
        except Exception:
            pass
        key = _norm(t)[:40]
        if key in seen: continue
        seen.add(key)
        _ts = float(r.get("created") or r.get("ts") or 0)
        if _ts > 0:
            _h = max(0, (now - _ts) / 3600.0)
            _age = "刚刚" if _h < 1 else (f"{int(_h)}小时前" if _h < 24 else f"{int(_h/24)}天前")
            out.append(f"[{_age}] " + t[:70])
        else:
            out.append(t[:80])
        if len(out) >= k: break
    return out
