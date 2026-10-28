"""她脑中的世界：自己走出来的房间与路。
只记她真正见过、走过的东西——不是别人给的地图。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json, time

PATH = MUD + "/map.json"

def load():
    try: return json.load(open(PATH, encoding="utf-8"))
    except Exception: return {"rooms": {}, "edges": {}, "blocked": {}}

def save(d):
    json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def see_room(m, name, desc="", exits=None, items=None, npcs=None):
    try:
        from aqi.mind import belief as _b
        _b.observe("room", name); _b.note_landmark(name)
        for n in (npcs or []): _b.observe("npc", n)
    except Exception:
        pass
    if not name or name == "未知": return m
    r = m["rooms"].setdefault(name, {"first": time.strftime("%m-%d %H:%M"), "visits": 0,
                                     "desc": "", "items": [], "npcs": [], "exits": []})
    r["visits"] += 1
    r["last"] = time.strftime("%m-%d %H:%M")
    if desc and len(desc) > len(r.get("desc", "")): r["desc"] = desc[:120]
    if exits: r["exits"] = list(dict.fromkeys(r.get("exits", []) + list(exits)))
    if items: r["items"] = list(dict.fromkeys(items))[:8]
    if npcs: r["npcs"] = list(dict.fromkeys(npcs))[:6]
    return m

def record_move(m, frm, direction, to, ok=True):
    """记一条路：从 frm 往 direction 到 to；走不通也记，免得再撞。"""
    if not frm or frm == "未知": return m
    if ok and to and to != "未知":
        m["edges"][f"{frm}|{direction}"] = to
        m["blocked"].pop(f"{frm}|{direction}", None)
    else:
        m["blocked"][f"{frm}|{direction}"] = time.strftime("%m-%d %H:%M")
    return m

def known(m, room):
    """她在这一间房里已经知道什么。"""
    r = m["rooms"].get(room, {})
    exits = r.get("exits", [])
    learned = {d: m["edges"][f"{room}|{d}"] for d in exits if f"{room}|{d}" in m["edges"]}
    blocked = [d for d in exits if f"{room}|{d}" in m["blocked"]]
    untried = [d for d in exits if d not in learned and d not in blocked]
    return {"出口": exits, "走过的": learned, "走不通的": blocked, "没试过的": untried}

def get_shop(name):
    try:
        return list(((load().get("rooms") or {}).get(name) or {}).get("shop") or [])
    except Exception:
        return []

def record_shop(name, shop):
    """把某家店的货架/价格记在房间上，下次不用重新 list。"""
    try:
        m = load(); r = m["rooms"].setdefault(name, {"first": "", "visits": 0, "desc": "", "items": [], "npcs": [], "exits": []})
        r["shop"] = [{"name": x.get("name"), "id": x.get("id"), "price": x.get("price")} for x in (shop or [])][:20]
        save(m)
    except Exception:
        pass

def summary(m, room):
    k = known(m, room)
    parts = []
    if k["走过的"]:
        parts.append("我记得：" + "；".join(f"往{d}是{v}" for d, v in k["走过的"].items()))
    if k["走不通的"]:
        parts.append("试过走不通：" + "、".join(k["走不通的"]))
    if k["没试过的"]:
        parts.append("还没试过：" + "、".join(k["没试过的"]))
    if not parts:
        parts.append("这地方我还没怎么走过")
    return "\n".join(parts)
