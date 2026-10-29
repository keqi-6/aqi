"""执行计划：选定一条已知路线后，按步骤走完，不再每步重新决策。
- 只在"路线已知"时建立
- 每步执行前只做低成本校验（方向还在、没濒死）
- 到了/路断了/出现生存危机 → 取消，回到正常决策
"""
import hashlib, os, time


def _route_version():
    """地图边的稳定版本；用于判断 plan 建立后路线是否已变。"""
    try:
        from aqi.world import map as _wm
        m = _wm.load()
        edges = sorted((m.get("edges") or {}).keys())
        return hashlib.sha1(("\n".join(edges)).encode("utf-8")).hexdigest()[:12]
    except Exception:
        return ""

def set(world, steps, goal="", need="", target="", origin="", route_version=None, source="mind"):
    steps = [str(s) for s in (steps or []) if str(s).strip()]
    if not steps:
        clear(world); return None
    world["plan"] = {"steps": steps, "i": 0, "goal": str(goal)[:40], "need": need,
                     "target": target, "origin": str(origin or ""),
                     "source": str(source or "mind"),
                     "route_version": (route_version if route_version is not None
                                       else _route_version()),
                     "created_at": time.time(), "ts": time.time()}
    return world["plan"]


def valid(world, location="", map_version=None):
    """plan 必须属于建立时的房间；旧 plan 无 origin 时保持兼容。"""
    if not active(world):
        return False
    p = world.get("plan") or {}
    origin = str(p.get("origin") or "")
    if origin and location and origin != str(location):
        return False
    # 地图只增不减；走一步新增边不应把合法 plan 误杀。
    # 下一步是否还能走，由 turn/reflexes 用 step_usable 检查。
    return True

def active(world):
    p = world.get("plan") or {}
    return bool(p.get("steps") and 0 <= int(p.get("i", 0)) < len(p["steps"]))

def next_step(world):
    p = world.get("plan") or {}
    i = int(p.get("i", 0))
    return p["steps"][i] if 0 <= i < len(p.get("steps") or []) else None

def advance(world, location=""):
    p = world.get("plan")
    if not p: return
    p["i"] = int(p.get("i", 0)) + 1
    if location:
        # 计划推进后，origin 跟着走到当前房间；否则下一步会被 valid 误杀
        p["origin"] = str(location)
    if p["i"] >= len(p.get("steps") or []):
        clear(world)

def clear(world):
    # 留空墓碑：world 合并是 dict.update，pop 会被旧值复活
    world["plan"] = None
