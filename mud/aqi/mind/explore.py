"""探索：已知的地方解决不了问题时，向未知走。
- 记录每个房间去过几次
- 找到最近的"还有没走过出口"的房间
- 判断当前是否"卡住"（缺东西且附近没有补给）
"""
import sys, json, os
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime
from aqi.core.num import num

VISITS = "room_visits"
from aqi.core.paths import rt
MAP = rt("map.json")

def load_map():
    try: return json.load(open(MAP, encoding="utf-8"))
    except Exception: return {"rooms": {}, "edges": {}}

def visits():
    return runtime.load(VISITS, {})

def visit(loc):
    if not loc: return
    d = visits(); d[loc] = d.get(loc, 0) + 1
    if len(d) > 500: d = dict(list(d.items())[-500:])
    runtime.save(VISITS, d)

def unexplored(map_data, loc):
    room = (map_data.get("rooms") or {}).get(loc) or {}
    exits = room.get("exits") or []
    edges = map_data.get("edges") or {}
    known = {k.split("|", 1)[1] for k in edges if k.startswith(loc + "|")}
    return [d for d in exits if d not in known]

def novel_direction(state, map_data):
    """没有未探索出口时：去最少去的相邻房间（新鲜感）。"""
    loc = state.get("location") or ""
    edges = map_data.get("edges") or {}
    v = visits()
    opts = []
    for k, dst in edges.items():
        a, d = k.split("|", 1)
        if a == loc: opts.append((v.get(dst, 0), d, dst))
    opts.sort()
    return opts[0][1] if opts else None

def known_places(kind):
    # 地点记忆的唯一真源是 store（places 门面）；旧的 place_learned.json 已停写
    try:
        from aqi.world import places
        return places.load().get(kind) or []
    except Exception:
        return []

def _reachable(loc, places):
    """已知地点里，至少有一个从当前房间能规划出路线（不是“名字存在”）。"""
    if not loc or not places:
        return False
    try:
        from aqi.mind import route
        return any(route.steps(loc, p) for p in places)
    except Exception:
        return False


def search_needs(state, world):
    """哪件事"已知的地方解决不了"：只列具体缺的东西。"""
    hp = state.get("hp_num") or {}
    drv = world.get("drives") or {}
    loc = state.get("location") or ""
    out = []
    if num(hp, "water") < 150 and world.get("water_here") != loc and not known_places("water"):
        out.append("水")
    if num(hp, "food") < 150 and world.get("food_here") != loc and not known_places("food"):
        out.append("吃的")
    bed = any(k in loc for k in ("客栈", "厢房", "客房", "旅店"))
    _sleep = known_places("sleep")
    # 已知床但不可达（R4/gate/断路）时仍要探索；“名字存在”不等于能去。
    if (drv.get("困") or 0) > 0.85 and not bed and not _reachable(loc, _sleep):
        out.append("床")
    return out

def stuck(state, world):
    return bool(search_needs(state, world))
