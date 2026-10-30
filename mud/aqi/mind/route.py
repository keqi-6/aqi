"""在最短路图上给出方向：从当前房间到目标房间，第一条该走的方向。
只用她自己走过的路（map.json），不引入任何外部地图。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json
from collections import deque
from aqi.world import map as worldmap

def _graph():
    try: m = worldmap.load()
    except Exception: return {}, {}, {}, set()
    edges, costs, blocked, cand = {}, {}, set(m.get("blocked") or []), set()
    _blocked = blocked
    for k, v in (m.get("edges") or {}).items():
        if "|" not in k: continue
        if k in _blocked or k.split("|")[0] + "|" + k.split("|")[1] in _blocked: continue
        if not worldmap.edge_usable(m, k):
            continue
        a, d = k.split("|", 1)
        edges.setdefault(a, {})[d] = v
        meta = ((m.get("edge_meta") or {}).get(k) or {})
        src = meta.get("source")
        if meta.get("candidate"):
            cand.add(k)
        costs[k] = 0 if src == "observed" else (1 if src in ("reverse", "localmaps", "geometry") else 2)
    # 不自动补反向边：只走她真正记录过的路，避免凭空生成"尚武堂 south→西厢房"
    return edges, m.get("rooms", {}), costs, cand

def path(frm, to):
    edges, _, costs, cand = _graph()
    if not frm or not to or frm == to: return []
    import heapq
    q = [(0, 0, frm, [], 0)]; best = {(frm, 0): 0}
    while q:
        cost, n, cur, acc, used = heapq.heappop(q)
        if cost > best.get((cur, used), 10**9): continue
        if cur == to: return acc
        for d, nxt in (edges.get(cur) or {}).items():
            nk = f"{cur}|{d}"
            u2 = used + (1 if nk in cand else 0)
            if u2 > 1:
                continue
            nc = cost + costs.get(nk, 2)
            if nc >= best.get((nxt, u2), 10**9): continue
            best[(nxt, u2)] = nc
            heapq.heappush(q, (nc, n + 1, nxt, acc + [d], u2))
    return []

def steps(frm, to):
    """逐步：[(方向, 到达房间)]，比只给方向更不容易走错。"""
    edges, _, costs, cand = _graph()
    import heapq
    q = [(0, 0, frm, [], 0)]; best = {(frm, 0): 0}
    while q:
        cost, n, cur, acc, used = heapq.heappop(q)
        if cost > best.get((cur, used), 10**9): continue
        if cur == to: return acc
        for d, nxt in (edges.get(cur) or {}).items():
            nk = f"{cur}|{d}"
            u2 = used + (1 if nk in cand else 0)
            if u2 > 1:
                continue
            nc = cost + costs.get(nk, 2)
            if nc >= best.get((nxt, u2), 10**9): continue
            best[(nxt, u2)] = nc
            heapq.heappush(q, (nc, n + 1, nxt, acc + [(d, nxt)], u2))
    return []

def describe_steps(frm, to):
    seq = steps(frm, to)
    return "，再".join(f"往 {d} 到 {r}" for d, r in seq) if seq else ""

def toward_room(frm, want_items=("ye guo", "guo"), want_words=("溪", "河", "湖")):
    """找一个"地上有吃的"或"是水源"的房间，返回 (房间, 方向序列)。"""
    edges, rooms, _, _ = _graph()
    targets = []
    for name, info in rooms.items():
        items = [str(x).lower() for x in (info.get("items") or [])]
        desc = str(info.get("desc") or "")
        if any(w in i for i in items for w in want_items):
            targets.append(name)
        elif any(w in desc for w in want_words):
            targets.append(name)
    for t in targets:
        p = path(frm, t)
        if p: return t, p
    return None, []

def describe(frm, to=None, want_items=("ye guo", "guo")):
    if to:
        p = path(frm, to); return (to, p) if p else (None, [])
    return toward_room(frm, want_items)

if __name__ == "__main__":
    import sys
    frm = sys.argv[1] if len(sys.argv) > 1 else "酒铺"
    print(describe(frm))
