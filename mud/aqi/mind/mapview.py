"""她脑子里的地图：只包含自己走过/知道的房间，按当前位置展开。"""
import sys, json, os
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.mind import explore

MAP = explore.MAP

def load():
    return explore.load_map()

def brief(state):
    """常驻小地图：当前位置、出口、没走过的方向。"""
    m = load(); rooms = m.get("rooms") or {}; edges = m.get("edges") or {}
    here = state.get("location") or ""
    if not here: return ""
    outs = []
    for k, dst in edges.items():
        a, d = k.split("|", 1)
        if a == here and d: outs.append(f"{d}→{dst}")
    known = {k.split("|", 1)[1] for k in edges if k.startswith(here + "|")}
    unk = [d for d in ((rooms.get(here) or {}).get("exits") or []) if d not in known]
    t = f"你在{here}"
    if outs: t += "；走过：" + "、".join(dict.fromkeys(outs))
    if unk: t += "；没走过：" + "/".join(unk)
    return t

def text(state, max_rooms=8):
    m = load(); rooms = m.get("rooms") or {}; edges = m.get("edges") or {}
    here = state.get("location") or ""
    v = explore.visits()
    known = [r for r in rooms if v.get(r, 0) > 0 or r == here]
    if not known: return ""
    # 从当前位置做一圈广度展开（只用于展示顺序，不用于决策）
    adj = {}
    for k, dst in edges.items():
        a, d = k.split("|", 1); adj.setdefault(a, []).append((d, dst))
    order, q, seen = [], [here] if here in rooms else [known[0]], set()
    while q and len(order) < max_rooms:
        cur = q.pop(0)
        if cur in seen: continue
        seen.add(cur); order.append(cur)
        for _, dst in adj.get(cur, []):
            if dst not in seen: q.append(dst)
    for r in known:
        if len(order) >= max_rooms: break
        if r not in seen: order.append(r)
    lines = []
    for r in order:
        outs = []
        for k, dst in edges.items():
            a, d = k.split("|", 1)
            if a == r and d: outs.append(f"{d}→{dst}")
        unk = [d for d in ((rooms.get(r) or {}).get("exits") or []) if d not in {k.split('|',1)[1] for k in edges if k.startswith(r+'|')}]
        if unk: outs.append("没走过：" + "/".join(unk))
        outs = list(dict.fromkeys(outs))
        lines.append(f"{r}：" + ("、".join(outs) if outs else "（没记到什么出口）"))
    return "\n".join(lines)
