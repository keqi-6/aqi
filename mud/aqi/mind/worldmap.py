"""兼容层：地图核心在 aqi.world.map；这里保留语义解析与 belief 副作用。"""
import re
from aqi.world.map import (
    PATH, load, save, record_move, known, get_shop, record_shop, summary,
    parse_localmap, _merge_localmap, _ROOM_END, _SKIP, _labels, _between,
)
from aqi.world import map as _core

def see_room(m, name, desc="", exits=None, items=None, npcs=None):
    try:
        from aqi.mind import belief as _b
        _b.observe("room", name); _b.note_landmark(name)
        for n in (npcs or []): _b.observe("npc", n)
    except Exception:
        pass
    return _core.see_room(m, name, desc, exits, items, npcs)

def learn_localmap(raw, semantic=True):
    """合并 localmaps：优先理解层，失败退几何；只补未知/不冲突的边。"""
    if semantic:
        try:
            from aqi.mind import understand
            u = understand.parse("localmap", raw, {}, {})
            if u and (u.get("rooms") or u.get("edges")):
                rooms = {re.sub(r"\d+$", "", str(n)).strip(): {"first": "localmap", "visits": 0, "desc": "", "items": [], "npcs": [],
                             "exits": [], "source": "localmaps", "conf": 0.55} for n in u.get("rooms") or [] if str(n).strip()}
                edges = {}
                OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
                for e in (u.get("edges") or []):
                    a = re.sub(r"\d+$", "", str(e["from"])).strip()
                    b = re.sub(r"\d+$", "", str(e["to"])).strip()
                    d = e["dir"]
                    rooms.setdefault(a, {"first": "localmap", "visits": 0, "desc": "", "items": [], "npcs": [], "exits": [], "source": "localmaps", "conf": 0.55})
                    rooms.setdefault(b, {"first": "localmap", "visits": 0, "desc": "", "items": [], "npcs": [], "exits": [], "source": "localmaps", "conf": 0.55})
                    edges.setdefault(f"{a}|{d}", b)
                    edges.setdefault(f"{b}|{OPP[d]}", a)
                return _merge_localmap({"rooms": rooms, "edges": edges}, source="llm",
                                       load_fn=load, save_fn=save)
        except Exception:
            pass
    return _core.learn_localmap(raw)

if __name__ == "__main__":
    import sys, json
    if len(sys.argv) >= 2 and sys.argv[1] == "localmap":
        raw = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else sys.stdin.read()
        print(json.dumps(learn_localmap(raw), ensure_ascii=False))
    elif len(sys.argv) >= 2 and sys.argv[1] == "parse-localmap":
        raw = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else sys.stdin.read()
        print(json.dumps(parse_localmap(raw), ensure_ascii=False, indent=1))
    else:
        print("用法: worldmap.py localmap <file|-> | parse-localmap <file|->")
