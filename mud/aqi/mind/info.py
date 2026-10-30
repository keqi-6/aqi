"""信息缺口：不知道床在哪，不是直接去睡，而是先补信息。
状态：缺口、已问过谁/什么、已探过哪、置信。
动作：查记忆 → 问没问过的人 → 探索未知 → 看 jq → 看看四周。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime
from aqi.core.paths import MUD
import json
from aqi.world import map as worldmap

KEY = "info_gaps"

def _map():
    try: return worldmap.load()
    except Exception: return {}

def gaps():
    return runtime.load(KEY, {})

def save(d):
    runtime.save(KEY, d)

def want(key, goal="", question=""):
    d = gaps()
    g = d.setdefault(key, {"goal": goal, "question": question, "known": "", "ts": time.time(),
                           "asked": [], "explored": [], "jq": 0})
    if goal: g["goal"] = goal
    if question: g["question"] = question
    save(d); return g

def close(key, known=""):
    d = gaps()
    if key in d:
        d[key]["known"] = known; d[key]["closed"] = True; d[key]["ts"] = time.time()
        save(d)
    return known

def reset(key):
    d = gaps()
    if key in d:
        d[key]["known"] = ""
        d[key]["closed"] = False
        d[key]["ts"] = time.time()
        save(d)
        return True
    return False

def known(key):
    return (gaps().get(key) or {}).get("known") or ""

def bed_here(state):
    """当前房间能不能睡：只认感知/经历过的 sleep 地点，不按名字里的“床/客栈”猜。"""
    loc = str((state or {}).get("location") or "")
    if not loc:
        return False
    try:
        from aqi.world import places
        return loc in (places.known("sleep", last=False) or [])
    except Exception:
        return False

def known_water():
    from aqi.world import places
    return places.known("water")

def water_places():
    """水的地点事实（带 what/how/source/evidence）；给投影用，不再只回房间名。"""
    try:
        from aqi.world import places
        return places.entries("water")
    except Exception:
        return []

def known_food():
    from aqi.world import places
    return places.known("food")

def known_bed():
    k = known("bed_location")
    if k: return k
    try:
        from aqi.world import places
        arr = places.known("sleep", last=False) or []
        if arr: return arr[-1]
    except Exception:
        pass
    return ""

def learn_place(key, kind, place):
    if not place: return
    from aqi.world import places
    places.learn(kind, place, source=("npc" if str(key).startswith("npc:") else "observed"))
    close(key, place)

def learn_bed(place):
    if not place: return
    try:
        from aqi.mind import navigation as nav
        nav.learn("sleep", place)
    except Exception:
        pass
    close("bed_location", place)
    try:
        from aqi.mind import intentions as I
        for it in I.all():
            if it.get("status") == "active" and ("睡" in it.get("goal", "") or "床" in it.get("goal", "")):
                I.complete(it["id"], "知道去哪睡了")
    except Exception:
        pass

def choose(key, state, world, npcs=None, topics=None, need="sleep", why_ask="打听在哪"):
    """通用补信息：先问没问过的人，再按气味探索，再看 jq，最后 look。"""
    npcs = list(npcs if npcs is not None else (state.get("npcs") or []))
    g = gaps().get(key) or {}
    if g.get("known") or g.get("closed"): return []
    topics = topics or ("在哪里",)
    try:
        from aqi.social import npc_ask
        for n in npcs[:2]:
            for topic in topics:
                if topic in (npc_ask.tried(str(n)) or []): continue
                want(key, g.get("goal") or key, g.get("question") or key)
                g2 = gaps().get(key) or {}
                g2.setdefault("asked", []).append(f"{n}:{topic}")
                save(gaps())
                return [{"kind": "ask", "cmd": f"ask {n} about {topic}", "why": f"问{n}{why_ask}", "need": need, "info": key}]
    except Exception:
        pass
    fr = world.get("frontier") or []
    if fr:
        try:
            from aqi.mind import belief as _b
            sc = _b.scent(state, world)
            _d = sc[0]["dir"] if sc else fr[0]
            _why = "往气味更强的方向找" if sc and sc[0]["scent"] > 0.3 else "没信息，往没走过的地方找"
        except Exception:
            _d, _why = fr[0], "没信息，往没走过的地方找"
        if int(world.get("stay_count") or 0) >= 6:
            _why = "在一个地方待太久了，换个方向"
        return [{"kind": "move", "cmd": _d, "why": _why, "need": need, "info": key}]
    if time.time() - float(world.get("jq_ts") or 0) > 600:
        return [{"kind": "jq", "cmd": "jq", "why": "问不到，看看任务有没有线索", "need": need, "info": key}]
    return [{"kind": "look", "cmd": "look", "why": "再确认一下周围", "need": need, "info": key}]
