"""看地图的时机：当前地点满足不了需求时，才找地点 + 规划路线。
路线用已知地图（BFS 只用于"去已知目的地"，不替她决定去哪）。
"""
import sys
import time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime
from aqi.core.paths import MUD
from aqi.world import map as worldmap

TAGS = {
    "sleep": ("客栈", "厢房", "客房", "旅店"),
    "shop": ("铺", "店", "行", "楼"),
    "water": ("溪", "河", "湖", "桥", "井", "泉", "谷"),
    "food": ("林", "树", "果", "山", "谷"),
    "shop": ("铺", "店", "行", "楼", "馆"),
    "quest": ("门派", "掌门", "武馆", "告示", "招募"),
}

def learned():
    from aqi.world import places
    return places.load()

def learn(kind, room):
    from aqi.world import places
    return places.learn(kind, room)

def find_item(item, start, map_data=None):
    """记忆里哪间房地上有过这个物品，返回第一步路线。"""
    from aqi.mind import route
    if map_data is None:
        import json
        try: map_data = worldmap.load()
        except Exception: map_data = {}
    item = str(item or "").strip().lower()
    rooms = map_data.get("rooms") or {}
    # 先看脚下
    if any(item == str(x).strip().lower() for x in ((rooms.get(start) or {}).get("items") or [])):
        return {"room": start, "first": "", "here": True, "steps": []}
    best = None
    for name, r in rooms.items():
        if not any(item == str(x).strip().lower() for x in (r.get("items") or [])): continue
        seq = route.steps(start, name)
        if not seq: continue
        if best is None or len(seq) < best[0]:
            _f = seq[0]
            best = (len(seq), {"room": name, "first": (_f[0] if isinstance(_f, (list, tuple)) else _f),
                               "steps": [(x[0] if isinstance(x, (list, tuple)) else x) for x in seq],
                               "route": route.describe_steps(start, name)})
    return best[1] if best else None

def norm_name(x):
    return "".join(str(x or "").lower().split())

def find_npc(npc, start, map_data=None, world=None, fresh_only=False):
    """去记忆里上次见到这个 NPC 的房间；fresh_only 只认近期 observed。"""
    from aqi.mind import route
    if map_data is None:
        try: map_data = worldmap.load()
        except Exception: map_data = {}
    npc = str(npc or "").strip().lower()
    if fresh_only:
        e = ((world or {}).get("npc_seen") or {}).get(npc) or {}
        try:
            fresh = e.get("room") and time.time() - float(e.get("ts") or 0) <= 1800
        except Exception:
            fresh = False
        if not fresh:
            return None
        name = e["room"]
        seq = route.steps(start, name)
        if seq:
            _f = seq[0]
            return {"room": name, "first": (_f[0] if isinstance(_f, (list, tuple)) else _f),
                    "steps": [(x[0] if isinstance(x, (list, tuple)) else x) for x in seq],
                    "route": route.describe_steps(start, name), "fresh": True}
        return None
    for name, r in (map_data.get("rooms") or {}).items():
        if any(norm_name(npc) == norm_name(x) for x in (r.get("npcs") or [])):
            seq = route.steps(start, name)
            if seq:
                _f = seq[0]
                return {"room": name, "first": (_f[0] if isinstance(_f, (list, tuple)) else _f),
                        "steps": [(x[0] if isinstance(x, (list, tuple)) else x) for x in seq],
                        "route": route.describe_steps(start, name)}
    return None


def places(kind, start, map_data=None):
    from aqi.mind import route
    if map_data is None:
        import json, os
        map_data = worldmap.load()
    rooms = map_data.get("rooms") or {}
    want = TAGS.get(kind, ())
    found = []
    for name in rooms:
        if name == start: continue
        if any(w in name for w in want) or name in learned().get(kind, []):
            seq = route.steps(start, name)
            if seq:
                _cf = 1.0
                try:
                    from aqi.mind import belief as _b
                    _cf = _b.info("room", name)["conf"] or 0.3
                except Exception:
                    pass
                found.append({"room": name, "conf": _cf, "route": route.describe_steps(start, name),
                              "first": seq[0][0], "steps": [d for d, _ in seq]})
    return found[:3]

def advise(state, world):
    from aqi.mind import homeostasis as _h
    here = state.get("location") or ""
    need = _h.choose_need(state, world)
    if not need: return None
    if need == "water":
        try:
            from aqi.mind import info as _info
            if here and _info.known_water() == here:
                return {"need": "water", "here": here, "unknown": False,
                        "options": [{"room": here, "here": True, "first": "drink",
                                     "steps": [], "route": "就在这儿喝"}]}
        except Exception:
            pass
    opts = places(need, here)
    return {"need": need, "here": here, "options": opts, "unknown": not opts}

def describe(adv):
    if not adv: return ""
    name = {"sleep": "想睡", "water": "水不够", "food": "吃的不够", "shop": "想找活/买东西"}[adv["need"]]
    if adv["unknown"]:
        return f"{name}；地图上没有已知的地方，得问人或往没走过的地方走"
    return f"{name}；" + "；".join(f"{o['room']}（{o['route']}）" for o in adv["options"][:2])
