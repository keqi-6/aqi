"""原子行为层：配方只存通用步骤，具体地点/方向/物品在执行时才落地。
步骤：locate（定位）→ plan（规划）→ go（行路）→ acquire（获取）→ consume（消费）
另有 scan / fill / rest / ask。
"""
import sys
from aqi.world import map as worldmap
sys.path.insert(0, "/opt/qqbot/mud")

DIRS = {"north","south","east","west","northeast","northwest","southeast","southwest",
        "up","down","enter","out","n","s","e","w","ne","nw","se","sw"}
FOOD_HINT = ("guo", "jitui", "rou", "bao", "mian", "fan", "dan", "bing", "cai", "tang", "yu")

def abstract(cmds):
    """具体命令串 → 通用步骤；方向段变成 locate→plan→go。"""
    out, in_dir = [], False
    for c in (cmds or []):
        c = str(c).strip()
        if not c: continue
        w = c.split()[0].lower()
        if w in DIRS:
            if not in_dir:
                out += [{"op": "locate"}, {"op": "plan"}, {"op": "go"}]
                in_dir = True
            continue
        in_dir = False
        if w == "get": out.append({"op": "acquire", "item": c.split(maxsplit=1)[1]})
        elif w in ("eat", "drink"): out.append({"op": "consume", "item": c.split(maxsplit=1)[1], "how": w})
        elif w == "fill": out.append({"op": "fill"})
        elif w in ("look", "localmaps", "lm", "i", "hp"): out.append({"op": "scan"})
        elif w == "sleep": out.append({"op": "rest"})
        elif w == "ask": out.append({"op": "ask"})
        elif w == "buy": out.append({"op": "acquire", "item": c.split(maxsplit=1)[1]})
        else: out.append({"op": "cmd", "cmd": c})
    return out

def _resolve(goal, state, world, need=""):
    """把意图落到一个具体目标：房间、物品、路线。kind 只来自 need 字段。"""
    import json
    from aqi.core.paths import MUD
    from aqi.mind import navigation as nav, route
    start = state.get("location") or ""
    try: m = worldmap.load()
    except Exception: m = {}
    kind = need if need in ("water", "food", "sleep") else ""
    if not kind:
        return {}
    # 食物：按地图物品
    if kind == "food":
        best = None
        for name, r in (m.get("rooms") or {}).items():
            for it in (r.get("items") or []):
                if not any(h in str(it).lower() for h in FOOD_HINT): continue
                seq = route.steps(start, name) if name != start else []
                if name == start: return {"target": name, "item": it, "steps": []}
                if seq and (best is None or len(seq) < best[0]): best = (len(seq), name, it, seq)
        if best: return {"target": best[1], "item": best[2], "steps": best[3]}
    # 水/睡：用导航地点
    try:
        opts = nav.places(kind, start, m) or []
        if opts:
            o = opts[0]
            return {"target": o["room"], "item": "hulu" if kind == "water" else None,
                    "steps": o.get("steps") or []}
    except Exception:
        pass
    return {}

def instantiate(steps, state, world, goal="", need=""):
    """通用步骤 → 当前可执行的具体命令；落不了就不硬编。"""
    out, ctx = [], {}
    if not need:
        try:
            _p = (world or {}).get("plan") or {}
            if str(_p.get("goal") or "")[:6] == str(goal or "")[:6]:
                need = str(_p.get("need") or "")
        except Exception:
            need = ""
    for s in steps or []:
        op = s.get("op")
        if op == "locate":
            ctx = _resolve(goal, state, world, need)
            if not ctx: return out
        elif op == "plan":
            if not ctx: ctx = _resolve(goal, state, world, need)
        elif op == "go":
            for x in (ctx.get("steps") or []):
                out.append(x[0] if isinstance(x, (list, tuple)) else x)
        elif op == "acquire":
            item = s.get("item") or ctx.get("item")
            if item: out.append(f"get {item}")
        elif op == "consume":
            item = s.get("item") or ctx.get("item")
            how = s.get("how") or ("drink" if item and "hulu" in str(item).lower() else "eat")
            if item: out.append(f"{how} {item}")
        elif op == "scan": out.append("look")
        elif op == "fill": out.append("fill hulu")
        elif op == "rest": out.append("sleep")
        elif op == "ask" and (state.get("npcs") or []):
            out.append(f"ask {(state.get('npcs') or [None])[0]} about 水")
        elif op == "cmd": out.append(s.get("cmd"))
    return out[:10]
