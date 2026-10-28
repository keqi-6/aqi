"""原子行为层：配方不存具体房间/方向，只存通用步骤。
- locate  找地点（看地图/记忆）
- go      行路（BFS 路线）
- acquire 获取（捡/买）
- consume 消费（吃/喝）
- scan    看一眼
- fill    装水
- rest    睡
- ask     问人
具体房间、方向、物品在执行时才落地。
"""
import sys
sys.path.insert(0, "/opt/qqbot/mud")

DIRS = {"north","south","east","west","northeast","northwest","southeast","southwest",
        "up","down","enter","out","n","s","e","w","ne","nw","se","sw"}

FOOD_HINT = ("guo", "jitui", "rou", "bao", "mian", "fan", "dan", "bing", "cai", "tang", "yu")
WATER_HINT = ("水", "溪", "河", "湖", "井", "泉", "桥")

def abstract(cmds):
    """把一条具体命令串压成通用步骤；连续方向合并为 go。"""
    out, buf = [], []
    def flush():
        if buf:
            out.append({"op": "go"})
            buf.clear()
    for c in (cmds or []):
        c = str(c).strip()
        if not c: continue
        w = c.split()[0].lower()
        if w in DIRS:
            buf.append(c); continue
        flush()
        if w == "get": out.append({"op": "acquire", "item": c.split(maxsplit=1)[1] if len(c.split()) > 1 else ""})
        elif w in ("eat", "drink"): out.append({"op": "consume", "item": c.split(maxsplit=1)[1] if len(c.split()) > 1 else "", "how": w})
        elif w == "fill": out.append({"op": "fill"})
        elif w in ("look", "localmaps", "lm", "i", "hp"): out.append({"op": "scan"})
        elif w == "sleep": out.append({"op": "rest"})
        elif w == "ask": out.append({"op": "ask"})
        elif w == "buy": out.append({"op": "acquire", "item": c.split(maxsplit=1)[1] if len(c.split()) > 1 else ""})
        else: out.append({"op": "cmd", "cmd": c})
    flush()
    # 合并连续 scan/go 之类
    compact = []
    for o in out:
        if compact and compact[-1].get("op") == o.get("op") and o["op"] == "go":
            continue
        compact.append(o)
    return compact

def _food_item(map_data):
    for name, r in (map_data.get("rooms") or {}).items():
        for it in (r.get("items") or []):
            if any(h in str(it).lower() for h in FOOD_HINT): return name, it
    return None, None

def _food_room(map_data, start):
    from aqi.mind import route
    best = None
    for name, r in (map_data.get("rooms") or {}).items():
        if not any(any(h in str(it).lower() for h in FOOD_HINT) for it in (r.get("items") or [])): continue
        seq = route.steps(start, name)
        if seq and (best is None or len(seq) < best[0]): best = (len(seq), name, seq)
    return best

def instantiate(steps, state, world, goal=""):
    """把通用步骤落到当前地图/背包；落不了就不硬编。"""
    import json
    from aqi.core.paths import MUD
    from aqi.mind import navigation as nav
    start = state.get("location") or ""
    try: map_data = json.load(open(MUD + "/map.json", encoding="utf-8"))
    except Exception: map_data = {}
    out, target, item = [], None, None
    for s in steps or []:
        op = s.get("op")
        if op == "scan": out.append("look")
        elif op in ("go", "acquire", "consume"):
            if target is None:
                room, it = _food_item(map_data) if ("吃" in goal or "饿" in goal or ("food" in goal)) else (None, None)
                fr = _food_room(map_data, start)
                if fr: target, seq = fr[1], fr[2]
                else: seq = []
                if fr:
                    for rn, r in (map_data.get("rooms") or {}).items():
                        if rn == target:
                            item = next((x for x in (r.get("items") or []) if any(h in str(x).lower() for h in FOOD_HINT)), None)
                if op == "go" and seq:
                    for x in seq: out.append(x[0] if isinstance(x, (list, tuple)) else x)
                elif op == "acquire" and item:
                    out.append(f"get {item}")
                elif op == "consume" and item:
                    out.append(f"eat {item}")
            else:
                if op == "go":
                    from aqi.mind import route
                    seq = route.steps(start, target)
                    for x in seq: out.append(x[0] if isinstance(x, (list, tuple)) else x)
                elif op == "acquire" and item:
                    out.append(f"get {item}")
                elif op == "consume" and item:
                    out.append(f"eat {item}")
        elif op == "fill": out.append("fill hulu")
        elif op == "rest": out.append("sleep")
        elif op == "ask" and (state.get("npcs") or []):
            out.append(f"ask {(state.get('npcs') or [None])[0]} about 水")
        elif op == "cmd": out.append(s.get("cmd"))
    return out[:8]
