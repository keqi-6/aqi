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
    # 活跃意图必须保留；非活跃只留最近 10 条
    act = [i for i in items if i.get("status") == "active"]
    rest = [i for i in items if i.get("status") != "active"]
    runtime.save(KEY, (act + rest[-10:])[-40:])

import re as _re

def _norm(t):
    """去标点/空白 + 同义词归一，避免同义说法被当成两件事。"""
    t = _re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", str(t))
    for a, b in (("打听", "问"), ("询问", "问"), ("寻", "找"), ("瞧瞧", "看"), ("看看", "看")):
        t = t.replace(a, b)
    return t

def _grams(t):
    t = _norm(t)
    return {t[i:i+2] for i in range(max(0, len(t) - 1))}

def _similar(a, b):
    a, b = _norm(a), _norm(b)
    if not a or not b: return False
    if a[:4] == b[:4]: return True
    ga, gb = _grams(a), _grams(b)
    if ga and gb and len(ga & gb) / len(ga | gb) >= 0.45: return True
    # 动作+对象相同也算同一件：往东/找水源
    KEYS = ("往东","往西","找水源","找客栈","任务","客栈","水源","镇上","问","打听","找","去","走")
    ka = {w for w in KEYS if w in a}
    kb = {w for w in KEYS if w in b}
    return bool(ka and kb and len(ka & kb) >= 2)

def _cos_dup(a, b):
    try:
        from aqi.core import store as S
        va, vb = S.embed(a, timeout=0.5), S.embed(b, timeout=0.5)
        if not va or not vb: return False
        dot = sum(x * y for x, y in zip(va, vb))
        na = sum(x * x for x in va) ** 0.5; nb = sum(y * y for y in vb) ** 0.5
        return dot / (na * nb + 1e-9) > 0.82
    except Exception:
        return False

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

def add(goal, why="", next_step="", ttl=3 * 86400, source="self", kind="other"):
    g = str(goal).strip()[:60]
    if not g: return None
    items = all()
    for it in items:
        if it.get("status") != "active": continue
        if it.get("goal") == g or _similar(it.get("goal", ""), g) or _cos_dup(it.get("goal", ""), g):
            return it
    it = {"id": uuid.uuid4().hex[:8], "goal": g, "why": str(why)[:80],
          "next": str(next_step)[:60], "progress": 0.0, "status": "active",
          "created": time.time(), "last": time.time(), "last_progress_at": time.time(),
          "ttl": ttl, "source": source, "kind": kind, "notes": []}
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
        if progress is not None:
            _old = float(it.get("progress", 0))
            it["progress"] = max(0.0, min(1.0, progress))
            if it["progress"] > _old + 1e-6:
                it["last_progress_at"] = time.time()
        if next_step is not None: it["next"] = str(next_step)[:60]
        if note: it["notes"] = (it.get("notes") or [])[-5:] + [str(note)[:60]]
        save(items); return it
    return None

def stalled(hours=2.0):
    """长时间没有进展的意图：不是失败，是"该换个办法了"。"""
    now = time.time()
    return [i for i in all() if i.get("status") == "active"
            and float(i.get("progress", 0)) < 0.9
            and now - float(i.get("last_progress_at") or i.get("created") or now) > hours * 3600]

def fail(iid, reason="", kind="ability"):
    """失败归因：ability（做不动）/ info（不知道）/ world（世界变了）。
    info 不放弃，只换策略；ability 连续两次且没进展才放弃。"""
    items = all()
    for it in items:
        if it.get("id") != iid: continue
        it["fails"] = int(it.get("fails", 0)) + 1
        it["last_fail"] = time.time()
        it["last_fail_kind"] = kind
        it.setdefault("notes", []).append((reason or kind)[:60])
        it["notes"] = it["notes"][-6:]
        if kind == "ability" and it["fails"] >= 2 and float(it.get("progress", 0)) < 0.3:
            it["status"] = "abandoned"
        elif kind == "world":
            it["next"] = ""
        save(items)
        return it
    return None

def abandoned():
    return [i for i in all() if i.get("status") == "abandoned"]

def complete(iid, note=""):
    items = all()
    for it in items:
        if it["id"] != iid: continue
        it["status"] = "done"; it["progress"] = 1.0; it["last"] = time.time()
        if note: it.setdefault("notes", []).append(str(note)[:60])
        save(items); return it
    return None

if __name__ == "__main__":
    print([(i["goal"], i["progress"], i["status"]) for i in all()])
