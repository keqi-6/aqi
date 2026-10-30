"""看地图的时机：当前地点满足不了需求时，才找地点 + 规划路线。
路线用已知地图（BFS 只用于"去已知目的地"，不替她决定去哪）。
"""
import sys
import time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime
from aqi.core.paths import MUD
from aqi.world import map as worldmap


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
    """只认有证据的地点（fill 验证 / LLM 感知），不按房间名字猜。"""
    from aqi.mind import route
    if map_data is None:
        map_data = worldmap.load()
    rooms = map_data.get("rooms") or {}
    evidenced = set(learned().get(kind) or [])
    found = []
    for name in rooms:
        if name == start or name not in evidenced:
            continue
        seq = route.steps(start, name)
        if seq:
            _cf = 1.0
            try:
                from aqi.mind import belief as _b
                _cf = _b.info("room", name)["conf"] or 0.3
            except Exception:
                pass
            _m = {}
            try:
                from aqi.world import places as _pl
                _m = _pl.info(kind, name) or {}
            except Exception:
                _m = {}
            found.append({"room": name, "conf": _cf, "route": route.describe_steps(start, name),
                          "first": seq[0][0], "steps": [d for d, _ in seq],
                          "how": _m.get("how") or "", "what": _m.get("what") or "",
                          "needs_money": bool(_m.get("needs_money"))})
    return found[:3]

def _here_water_action(how):
    """当前就在水源：fill 型水源要落到 hulu，不能裸喝（可能先喝到酒）。"""
    how = str(how or "drink")
    if how != "fill":
        return "drink", "就在这儿喝"
    try:
        from aqi.body import containers as _ct
        level = str((_ct.peek("hulu") or {}).get("level") or "")
    except Exception:
        level = ""
    if level not in ("", "空"):
        return "drink hulu", "喝葫芦里的清水"
    return "fill hulu", "先灌满葫芦"


def advise(state, world):
    from aqi.mind import homeostasis as _h
    here = state.get("location") or ""
    need = _h.choose_need(state, world)
    if not need: return None
    if need == "water":
        try:
            from aqi.mind import info as _info
            if here and _info.known_water() == here:
                from aqi.world import places as _pl
                _m = _pl.info("water", here) or {}
                _how = _m.get("how") or "drink"
                _first, _route = _here_water_action(_how)
                return {"need": "water", "here": here, "unknown": False,
                        "options": [{"room": here, "here": True,
                                     "first": _first, "steps": [],
                                     "route": _route,
                                     "how": _how,
                                     "what": _m.get("what") or "",
                                     "needs_money": bool(_m.get("needs_money"))}]}
        except Exception:
            pass
    opts = places(need, here)
    try:
        # 先近后远；要花钱的排后面（她渴的时候先找免费水）
        opts.sort(key=lambda o: (bool(o.get("needs_money")),
                                 len(o.get("steps") or []),
                                 -(float(o.get("conf") or 0))))
    except Exception:
        pass
    return {"need": need, "here": here, "options": opts[:3], "unknown": not opts}

def _opt_text(o):
    s = f"{o['room']}（{o['route']}）"
    how = str(o.get("how") or "")
    what = o.get("what") or ""
    money = "（要花钱）" if o.get("needs_money") else ""
    if how == "fill":
        s += "，能装水"
    elif how in ("buy_drink", "buy_food", "buy", "buy_meal"):
        s += "，买" + (what or "东西") + money
    elif how == "drink":
        s += "，能直接喝"
    elif how == "pick":
        s += "，能捡" + what
    elif how in ("bed", "inn", "sleep"):
        s += "，有床可睡" + money
    return s


def describe(adv):
    if not adv: return ""
    name = {"sleep": "想睡", "water": "水不够", "food": "吃的不够", "shop": "想找活/买东西"}[adv["need"]]
    if adv.get("unknown"):
        return f"{name}；地图上没有已知的地方，得问人或往没走过的地方走"
    return f"{name}；" + "；".join(_opt_text(o) for o in adv["options"][:3])
