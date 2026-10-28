"""自主性：没人安排的时候，她自己能想到做的事。
不是任务清单，是"眼前可做的事"——探路、问人、试命令、看看、歇会儿。
"""
import time
from aqi.core import runtime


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
    from aqi.mind import intentions as _I
    return [{"text": i["goal"], "ts": i["last"], "done": i["status"] == "done"}
            for i in _I.all() if i.get("status") == "active"]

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
    from aqi.mind import intentions as _I
    return _I.add(text, why=source)


def expire_intents():
    """意图的唯一真相源是 intentions；这里只做视图，不再落第二份。"""
    return intents()

def close_intent(text):
    from aqi.mind import intentions as _I
    for i in _I.all():
        if i.get("goal", "")[:10] == str(text)[:10] and i.get("status") == "active":
            _I.complete(i["id"]); break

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
    # 3) 注意力选中的 QQ 事件：只有点名/承诺才成为机会，闲聊不驱动动作
    for m in (world.get("heard_qq") or []):
        if not isinstance(m, dict) or m.get("visibility") == "private":
            continue
        if not (m.get("addressed") or m.get("commitment")):
            continue
        out.append({"kind": "chat", "text": "有人提到你：" + str(m.get("text"))[:40],
                    "why": "你听到了"})
        break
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
