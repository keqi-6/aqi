"""持续动作：跟随某人时，她处于"跟着走"状态。
- 不每轮重新决策、不抢方向
- jq 不再要求跟随 / 超时 / 目标消失 → 结束
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")

MAX_SECONDS = 15 * 60

def active(world):
    f = (world or {}).get("follow") or {}
    return bool(f.get("target")) and time.time() - float(f.get("ts") or 0) < f.get("max", MAX_SECONDS)

def start(world, target):
    world["follow"] = {"target": str(target)[:30], "ts": time.time(), "max": MAX_SECONDS,
                       "room": (world.get("last_state") or {}).get("location") or ""}

def stop(world, why=""):
    f = world.pop("follow", None)
    if f: world.setdefault("notices", []).append("跟随结束：" + (why or f.get("target", "")))

def should_stop(world, quest):
    if not active(world): return True, "超时"
    raw = str((quest or {}).get("raw") or "")
    act = str((quest or {}).get("action") or "")
    if raw and "follow" not in raw.lower() and not act.lower().startswith("follow"):
        return True, "任务已经变了"
    return False, ""
