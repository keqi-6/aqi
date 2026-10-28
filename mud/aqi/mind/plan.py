"""执行计划：选定一条已知路线后，按步骤走完，不再每步重新决策。
- 只在"路线已知"时建立
- 每步执行前只做低成本校验（方向还在、没濒死）
- 到了/路断了/出现生存危机 → 取消，回到正常决策
"""
import time

def set(world, steps, goal="", need="", target=""):
    steps = [str(s) for s in (steps or []) if str(s).strip()]
    if not steps:
        clear(world); return None
    world["plan"] = {"steps": steps, "i": 0, "goal": str(goal)[:40], "need": need,
                     "target": target, "ts": time.time()}
    return world["plan"]

def active(world):
    p = world.get("plan") or {}
    return bool(p.get("steps") and 0 <= int(p.get("i", 0)) < len(p["steps"]))

def next_step(world):
    p = world.get("plan") or {}
    i = int(p.get("i", 0))
    return p["steps"][i] if 0 <= i < len(p.get("steps") or []) else None

def advance(world):
    p = world.get("plan")
    if not p: return
    p["i"] = int(p.get("i", 0)) + 1
    if p["i"] >= len(p.get("steps") or []):
        clear(world)

def clear(world):
    world.pop("plan", None)
