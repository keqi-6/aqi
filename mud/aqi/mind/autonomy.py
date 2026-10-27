"""自主性：没人安排的时候，她自己能想到做的事。
不是任务清单，是"眼前可做的事"——探路、问人、试命令、看看、歇会儿。
"""
import time
from aqi.core import runtime

INTENTS = "intents"

def _grams(t):
    t = str(t)
    return {t[i:i+2] for i in range(max(0, len(t) - 1))}

def _similar(a, b):
    a, b = str(a), str(b)
    if a[:4] == b[:4] or a[:5] == b[:5]: return True
    ga, gb = _grams(a), _grams(b)
    if not ga or not gb: return False
    return len(ga & gb) / len(ga | gb) >= 0.5

def intents():
    return runtime.load(INTENTS, [])

def _cos_dup(a, b):
    try:
        from aqi.core import store as S
        va, vb = S.embed(a, timeout=0.6), S.embed(b, timeout=0.6)
        if not va or not vb: return False
        dot = sum(x * y for x, y in zip(va, vb))
        na = sum(x * x for x in va) ** 0.5; nb = sum(y * y for y in vb) ** 0.5
        return dot / (na * nb + 1e-9) > 0.72
    except Exception:
        return False

def add_intent(text, ttl_hours=48, source="self"):
    items = intents()
    t = str(text).strip()
    # 近似去重：前缀相同或互相包含，就不再写一条
    for i in items:
        if _similar(i.get("text", ""), t) or _cos_dup(i.get("text", ""), t):
            return None
    items.append({"text": t[:80], "ts": time.time(), "ttl": ttl_hours * 3600, "source": source})
    runtime.save(INTENTS, items[-4:])
    return text

def expire_intents():
    now = time.time()
    items = [i for i in intents() if now - i.get("ts", 0) < i.get("ttl", 172800)]
    runtime.save(INTENTS, items)
    return items

def close_intent(text):
    items = [i for i in intents() if i.get("text", "")[:10] != str(text)[:10]]
    runtime.save(INTENTS, items)

def opportunities(state, world):
    """眼前可以做的事（没有必须做的事）。"""
    out = []
    loc = state.get("location") or ""
    # 1) 她自己的打算
    for i in expire_intents():
        out.append({"kind": "intent", "text": i["text"], "why": "你自己想做的"})
    # 2) 她答应过的事（聊天里说的）
    try:
        from aqi.mind import objectives
        for o in objectives.pending()[:2]:
            out.append({"kind": "promise", "text": "你之前说过的：" + o["text"][:40], "why": "你答应过"})
    except Exception:
        pass
    # 3) 群里刚在聊的
    try:
        import bus
        chats = [m for m in bus.recent(1800, "qq") if m.get("kind") == "in"][-2:]
        for m in chats:
            out.append({"kind": "chat", "text": "群里刚说：" + str(m.get("text"))[:40], "why": "你听到了"})
    except Exception:
        pass
    # 4) 没走过的出口
    try:
        from aqi.mind import worldmap
        m = worldmap.load()
        room = (m.get("rooms") or {}).get(loc) or {}
        exits = room.get("exits") or state.get("exits") or []
        edges = m.get("edges") or {}
        for d in exits:
            if f"{loc}|{d}" not in edges:
                out.append({"kind": "explore", "text": f"往 {d} 看看没去过", "cmd": d})
    except Exception:
        pass
    # 5) 在场的人
    for n in (state.get("npcs") or [])[:2]:
        out.append({"kind": "talk", "text": f"找 {n} 聊聊", "cmd": f"ask {n} about 江湖"})
    # 6) 没试过的命令
    try:
        from aqi.memory import actions
        t = actions.suggest()
        if t: out.append({"kind": "try", "text": f"试试 {t}", "cmd": f"help {t}"})
    except Exception:
        pass
    # 7) 歇会儿 / 看看
    out.append({"kind": "rest", "text": "歇一会儿，看看四周"})
    return out[:6]
