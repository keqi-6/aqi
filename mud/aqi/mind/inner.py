"""内心 tick：不调模型，把"时间感/惦记/状态变化"写成连续的想法。
让两次决策之间不再是空白。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "inner"

def load():
    return runtime.load(KEY, {"thoughts": [], "focus": "", "last": 0, "last_action": 0})

def recent(n=3):
    return [t["text"] for t in load().get("thoughts", [])[-n:]]

def _push(d, text, min_gap=180):
    now = time.time()
    if not text: return
    for t in reversed(d.get("thoughts", [])[-5:]):
        if t.get("text") == text and now - t.get("ts", 0) < min_gap: return
    d.setdefault("thoughts", []).append({"ts": now, "text": text})
    d["thoughts"] = d["thoughts"][-30:]

def _ratio(st, k):
    hp = st.get("hp_num") or {}
    v, m = hp.get(k), hp.get("max_" + k)
    return (v / m) if (v is not None and m) else None

def tick(state=None, world=None):
    d = load(); now = time.time()
    state = state or {}; world = world or {}
    if not state: return d
    loc = state.get("location") or ""
    drv = world.get("drives") or {}
    last = float(d.get("last_action") or 0)

    # 时间感：在原地待久了
    if last and now - last > 300:
        mins = int((now - last) // 60)
        _push(d, f"在{loc}待了 {mins} 分钟，还没动", 600)
    # 状态变化：水/食物在掉
    w = _ratio(state, "water")
    if w is not None and w < 0.35:
        _push(d, f"水快见底了（剩 {w:.0%}），得想办法", 600)
    f = _ratio(state, "food")
    if f is not None and f < 0.35:
        _push(d, f"肚子也空了（剩 {f:.0%}）", 600)
    # 困
    if (drv.get("困") or 0) > 0.9:
        _push(d, "困得有点撑不住，想找张床", 900)
    # 惦记的事
    try:
        from aqi.mind import intentions as _I
        it = _I.current()
        if it:
            d["focus"] = it["goal"]
            _push(d, f"还惦记着：{it['goal']}" + (f"，下一步 {it['next']}" if it.get("next") else ""), 600)
            if time.time() - it.get("last", 0) > 1800 and it.get("next"):
                _push(d, f"那件事（{it['goal']}）还没做完，得回去接着办", 1200)
    except Exception:
        pass
    # 群里的话
    try:
        import bus
        msgs = [m for m in bus.recent(120, "qq") if m.get("kind") == "in"
                and m.get("visibility") != "private"]
        if msgs:
            _push(d, "群里说：" + str(msgs[-1].get("text"))[:40], 120)
    except Exception:
        pass
    # 没有活干
    if not (world.get("quest") or {}).get("has_task"):
        _push(d, "还没接活，得找人问问", 1800)

    d["last"] = now
    runtime.save(KEY, d)
    return d

def mark_action():
    d = load(); d["last_action"] = time.time(); runtime.save(KEY, d)

if __name__ == "__main__":
    print(recent(3))
