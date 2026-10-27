"""自主性：没人安排的时候，她自己能想到做的事。
不是任务清单，是"眼前可做的事"——探路、问人、试命令、看看、歇会儿。
"""
import json, time
from aqi.core import runtime

INTENTS = "intents"

def intents():
    return runtime.load(INTENTS, [])

def add_intent(text, ttl_hours=48, source="self"):
    items = intents()
    if any(i.get("text") == text for i in items): return None
    items.append({"text": text[:80], "ts": time.time(), "ttl": ttl_hours * 3600, "source": source})
    runtime.save(INTENTS, items[-20:])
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
    # 2) 没走过的出口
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
    # 3) 在场的人
    for n in (state.get("npcs") or [])[:2]:
        out.append({"kind": "talk", "text": f"找 {n} 聊聊", "cmd": f"ask {n} about 江湖"})
    # 4) 没试过的命令
    try:
        from aqi.memory import actions
        t = actions.suggest()
        if t: out.append({"kind": "try", "text": f"试试 {t}", "cmd": f"help {t}"})
    except Exception:
        pass
    # 5) 歇会儿 / 看看
    out.append({"kind": "rest", "text": "歇一会儿，看看四周"})
    return out[:6]
