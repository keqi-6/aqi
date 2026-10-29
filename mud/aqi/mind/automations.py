"""自动化触发（airi 的 automation）：静默、时间、观察，产出"通知"而不是直接行动。
她看到通知后自己决定要不要做——不替她做决定。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "automations"
DEFAULTS = [
    {"id": "qq_silence", "every": 7200, "last": 0,
     "check": "if 45 分钟没群消息 且 9-23 点 → 群里安静很久了"},
    {"id": "mud_idle", "every": 1800, "last": 0,
     "check": "if 25 分钟没动作 → 身体在原地待太久"},
]

def _load():
    d = runtime.load(KEY, {"rules": DEFAULTS})
    if not d.get("rules"): d["rules"] = DEFAULTS
    return d

def check(state, world, now=None):
    now = now or time.time(); d = _load(); out = []
    try:
        import bus
        qq = [m for m in bus.recent(3600, "qq") if m.get("kind") in ("in", "out")
              and m.get("visibility") != "private"]
    except Exception:
        qq = []
    hour = time.localtime(now).tm_hour
    for r in d["rules"]:
        if now - r.get("last", 0) < r.get("every", 3600): continue
        note = None
        if r["id"] == "qq_silence":
            last = max([m.get("ts", 0) for m in qq] or [0])
            if 9 <= hour <= 23 and last and now - last > 2700:
                note = "群里安静快一小时了，没什么人说话"
        elif r["id"] == "mud_idle":
            logs = world.get("log") or []
            last = float(world.get("last_action_ts") or 0)
            if not last and logs: last = float(logs[-1].get("ts") or 0)
            if last and now - last > 1500:
                note = "在原地待了挺久，没怎么动"
        if note:
            r["last"] = now; out.append(note)
    runtime.save(KEY, d)
    return out

def push(world, notes):
    if not notes: return
    world.setdefault("notices", [])
    for n in notes:
        world["notices"].append(n)
        try:
            import bus; bus.push("mud", "notice", n)
        except Exception: pass
    world["notices"] = world["notices"][-5:]
