"""探索：已知的地方解决不了问题时，向未知走。
- 记录每个房间去过几次
- 找到最近的"还有没走过出口"的房间
- 判断当前是否"卡住"（缺东西且附近没有补给）
"""
import sys, json, os
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

VISITS = "room_visits"
MAP = os.path.join(os.environ.get("AQI_MUD", "/opt/qqbot/mud"), "map.json")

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

def stuck(state, world):
    """已知解决不了：按缺少的东西分别判断，不能被另一个补给点掩盖。"""
    hp = state.get("hp_num") or {}
    drv = world.get("drives") or {}
    loc = state.get("location") or ""
    water_ok = world.get("water_here") == loc
    food_ok = world.get("food_here") == loc
    bed_ok = any(k in loc for k in ("客栈", "厢房", "客房", "旅店"))
    water_low = (hp.get("water") or 999) < 150 and not water_ok
    food_low = (hp.get("food") or 999) < 150 and not food_ok
    tired = (drv.get("困") or 0) > 0.85 and not bed_ok
    no_task = not (world.get("quest") or {}).get("has_task")
    return bool(water_low or food_low or tired or no_task)
