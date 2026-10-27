"""在最短路图上给出方向：从当前房间到目标房间，第一条该走的方向。
只用她自己走过的路（map.json），不引入任何外部地图。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json
from collections import deque

def _graph():
    try: m = json.load(open(MUD + "/map.json", encoding="utf-8"))
    except Exception: return {}, {}
    edges, blocked = {}, set(m.get("blocked") or [])
    _blocked = blocked
    for k, v in (m.get("edges") or {}).items():
        if "|" not in k: continue
        if k in _blocked or k.split("|")[0] + "|" + k.split("|")[1] in _blocked: continue
        a, d = k.split("|", 1)
        edges.setdefault(a, {})[d] = v
    # 补反向边：MUD 里来回通常是对称的，单向记录也能走回去
    REV = {"north": "south", "south": "north", "east": "west", "west": "east",
           "up": "down", "down": "up", "n": "s", "s": "n", "e": "w", "w": "e"}
    for a, ds in list(edges.items()):
        for d, b in list(ds.items()):
            r = REV.get(d)
            if r and r not in edges.get(b, {}):
                edges.setdefault(b, {})[r] = a
    return edges, m.get("rooms", {})

def path(frm, to):
    edges, _ = _graph()
    if not frm or not to or frm == to: return []
    q = deque([(frm, [])]); seen = {frm}
    while q:
        cur, acc = q.popleft()
        for d, nxt in (edges.get(cur) or {}).items():
            if nxt in seen: continue
            step = acc + [d]
            if nxt == to: return step
            seen.add(nxt); q.append((nxt, step))
    return []

def steps(frm, to):
    """逐步：[(方向, 到达房间)]，比只给方向更不容易走错。"""
    edges, _ = _graph()
    from collections import deque
    q = deque([(frm, [])]); seen = {frm}
    while q:
        cur, acc = q.popleft()
        for d, nxt in (edges.get(cur) or {}).items():
            if nxt in seen: continue
            seq = acc + [(d, nxt)]
            if nxt == to: return seq
            seen.add(nxt); q.append((nxt, seq))
    return []

def describe_steps(frm, to):
    seq = steps(frm, to)
    return "，再".join(f"往 {d} 到 {r}" for d, r in seq) if seq else ""

def toward_room(frm, want_items=("ye guo", "guo"), want_words=("溪", "河", "湖")):
    """找一个"地上有吃的"或"是水源"的房间，返回 (房间, 方向序列)。"""
    edges, rooms = _graph()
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
