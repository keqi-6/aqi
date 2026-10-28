"""行为链：不写死步骤，从记忆里的配方/成功序列里找。
- 一条路线/做法连续成功 2 次 → 编译成配方（Soar chunking）
- 意图需要下一步时，先查配方
"""
import sys, re, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "behavior_seqs"

def _norm(t):
    return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", str(t or ""))

def record(goal, steps, ok=True):
    steps = [str(s) for s in (steps or []) if str(s).strip()]
    if not ok or len(steps) < 2: return None
    d = runtime.load(KEY, {})
    k = _norm(goal)[:40] or "未命名"
    e = d.setdefault(k, {"goal": str(goal)[:60], "steps": steps[:8], "n": 0, "ts": 0})
    e["steps"] = steps[:8]; e["n"] = int(e.get("n", 0)) + 1; e["ts"] = time.time()
    runtime.save(KEY, d)
    if e["n"] >= 2:
        try:
            from aqi.memory import recipes
            recipes.save(str(goal)[:40], str(goal)[:60], steps[:8], background=True, source="behavior")
        except Exception:
            pass
    return e

def lookup(goal):
    # 先信"自己走成功过"的序列，再信早先的配方
    k = _norm(goal)[:40]
    e = (runtime.load(KEY, {}) or {}).get(k)
    if e and e.get("steps"): return list(e["steps"])[:8]
    try:
        from aqi.memory import recipes
        st = recipes.match_steps(str(goal), 1)
        if st: return [str(x) for x in st][:8]
    except Exception:
        pass
    return []

def known(goal):
    return bool(lookup(goal))
