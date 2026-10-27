"""探索：已知的地方解决不了问题时，向未知走。
- 记录每个房间去过几次
- 找到最近的"还有没走过出口"的房间
- 判断当前是否"卡住"（缺东西且附近没有补给）
"""
import sys, json, os, time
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

def next_frontier(state, map_data):
    """BFS：从当前房间走到最近一个"还有没走过出口"的房间，返回第一步方向。"""
    start = state.get("location") or ""
    if start and unexplored(map_data, start): return None  # 当前就有，不用走
    edges = map_data.get("edges") or {}
    adj = {}
    for k, dst in edges.items():
        a, d = k.split("|", 1); adj.setdefault(a, []).append((d, dst))
    seen, q = {start}, [(start, None)]
    while q:
        cur, first = q.pop(0)
        if cur != start and unexplored(map_data, cur):
            return first
        for d, dst in adj.get(cur, []):
            if dst in seen: continue
            seen.add(dst); q.append((dst, first or d))
    return None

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
    """已知解决不了：缺得厉害，或没有活干，且当前不在补给点。"""
    hp = state.get("hp_num") or {}
    drv = world.get("drives") or {}
    at_supply = world.get("supply_here") == (state.get("location") or "")
    if at_supply: return False
    low = (hp.get("water") or 999) < 120 or (hp.get("food") or 999) < 120
    tired = (drv.get("困") or 0) > 0.9
    no_task = not (world.get("quest") or {}).get("has_task")
    return bool(low or tired or no_task)
