"""意图（project）：跨轮挂着的事——目标、为什么、下一步、进度、上次推进。
人会中断、会回来、会淡忘；不是命令队列。
"""
import sys, time, uuid
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "intentions"

def all():
    return runtime.load(KEY, [])

def save(items):
    runtime.save(KEY, items[-10:])

def add(goal, why="", next_step="", ttl=3 * 86400):
    g = str(goal).strip()[:60]
    if not g: return None
    items = all()
    for it in items:
        if it.get("goal") == g: return it
    it = {"id": uuid.uuid4().hex[:8], "goal": g, "why": str(why)[:80],
          "next": str(next_step)[:60], "progress": 0.0, "status": "active",
          "created": time.time(), "last": time.time(), "ttl": ttl, "notes": []}
    items.append(it); save(items)
    return it

def current():
    now = time.time(); best = None
    for it in all():
        if it.get("status") != "active": continue
        if now - it.get("last", 0) > it.get("ttl", 3 * 86400):
            it["status"] = "forgotten"; continue
        age = (now - it.get("created", now)) / 86400
        score = 1.0 / (1 + age) + 0.4 * float(it.get("progress", 0))
        if not best or score > best[0]: best = (score, it)
    save(all())
    return best[1] if best else None

def touch(iid, note="", progress=None, next_step=None):
    items = all()
    for it in items:
        if it["id"] != iid: continue
        it["last"] = time.time()
        if progress is not None: it["progress"] = max(0.0, min(1.0, progress))
        if next_step is not None: it["next"] = str(next_step)[:60]
        if note: it["notes"] = (it.get("notes") or [])[-5:] + [str(note)[:60]]
        save(items); return it
    return None

def complete(iid, note=""):
    items = all()
    for it in items:
        if it["id"] != iid: continue
        it["status"] = "done"; it["progress"] = 1.0; it["last"] = time.time()
        if note: it["notes"].append(str(note)[:60])
        save(items); return it
    return None

if __name__ == "__main__":
    print([(i["goal"], i["progress"], i["status"]) for i in all()])
