"""任务队列：长计划按步执行，不抢主循环的命令；完成/失败产生通知。
对应 airi 的 background task + notice（但共用同一具身体，不并发）。
"""
import sys, time, uuid
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "tasks"

def all_tasks():
    return runtime.load(KEY, [])

def submit(desc, steps, ttl=3600):
    steps = [str(s).strip() for s in (steps or []) if str(s).strip()]
    if not desc or not steps: return None
    ts = all_tasks()
    t = {"id": uuid.uuid4().hex[:8], "desc": str(desc)[:60], "steps": steps,
         "i": 0, "status": "running", "ts": time.time(), "ttl": ttl, "result": []}
    ts.append(t); runtime.save(KEY, ts[-5:])
    return t

def clear():
    runtime.save(KEY, [])

def active():
    now = time.time()
    for t in all_tasks():
        if t.get("status") == "running" and now - t.get("ts", 0) < t.get("ttl", 3600):
            return t
    return None

def fail_step(tid):
    ts = all_tasks()
    for t in ts:
        if t["id"] == tid:
            t["fails"] = t.get("fails", 0) + 1
            if t["fails"] >= 2:
                t["status"] = "failed"; t.setdefault("result", []).append("连续走不通")
            runtime.save(KEY, ts)
            return t
    return None

def peek():
    for t in all_tasks():
        if t.get("status") == "running" and time.time() - t.get("ts", 0) < t.get("ttl", 3600):
            if t["i"] < len(t["steps"]):
                return t["desc"], t["steps"][t["i"]]
            return t["desc"], None
    return None, None

def advance():
    ts = all_tasks()
    for t in ts:
        if t.get("status") == "running" and time.time() - t.get("ts", 0) < t.get("ttl", 3600):
            t["i"] += 1
            if t["i"] >= len(t["steps"]):
                t["status"] = "done"
            runtime.save(KEY, ts); return t
    return None

def next_step():
    ts = all_tasks()
    now = time.time()
    for t in ts:
        if t.get("status") != "running" or now - t.get("ts", 0) >= t.get("ttl", 3600):
            continue
        if t["i"] >= len(t["steps"]):
            t["status"] = "done"; runtime.save(KEY, ts); return None
        cmd = t["steps"][t["i"]]
        t["i"] += 1
        runtime.save(KEY, ts)
        return cmd
    return None

def finish(tid, status="done", result=""):
    ts = all_tasks()
    for t in ts:
        if t["id"] == tid:
            t["status"] = status; t["result"].append(result[:120])
            if status == "done":
                try:
                    from aqi.mind import intentions as _I
                    for _it in _I.all():
                        if _it.get("status") == "active" and _it.get("goal") == t["desc"]:
                            _I.complete(_it["id"], "任务做完了"); break
                except Exception:
                    pass
                try:
                    from aqi.core import store as _S
                    _S.put("plans", t["desc"] + "|" + " ;; ".join(t["steps"]), kind="plan",
                           meta={"goal": t["desc"], "steps": t["steps"], "source": "task"}, importance=0.6, world="mud")
                except Exception:
                    pass

            runtime.save(KEY, ts)
            return t
    return None

def notices(since_ts):
    out = []
    for t in all_tasks():
        if t.get("status") in ("done", "failed") and t.get("ts", 0) > since_ts:
            out.append(f"【任务{'完成' if t['status']=='done' else '失败'}】{t['desc']}（{len(t['steps'])} 步）")
    return out
