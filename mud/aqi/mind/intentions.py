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

def _grams(t):
    t = str(t); return {t[i:i+2] for i in range(max(0, len(t) - 1))}

def _similar(a, b):
    a, b = str(a), str(b)
    if a[:5] == b[:5]: return True
    ga, gb = _grams(a), _grams(b)
    return bool(ga and gb and len(ga & gb) / len(ga | gb) >= 0.5)

def prune(keep=5):
    items = [i for i in all() if i.get("status") == "active"]
    items.sort(key=lambda x: (-float(x.get("progress", 0)), -x.get("last", 0)))
    out = []
    for it in items:
        if any(_similar(it.get("goal", ""), k.get("goal", "")) for k in out):
            continue
        out.append(it)
        if len(out) >= keep: break
    keep_ids = {i["id"] for i in out}
    rest = [i for i in all() if i.get("status") != "active" or i["id"] in keep_ids]
    save(rest[-10:])
    return out

def add(goal, why="", next_step="", ttl=3 * 86400):
    g = str(goal).strip()[:60]
    if not g: return None
    items = all()
    for it in items:
        if it.get("goal") == g or (it.get("status") == "active" and _similar(it.get("goal", ""), g)):
            return it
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
