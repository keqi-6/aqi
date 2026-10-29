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

def _pre(goal, state, world, steps=None):
    g = str(goal or ""); loc = str((state or {}).get("location") or "")
    _ops = []
    try:
        from aqi.mind import ops
        _ops = ops.abstract(steps or [])
    except Exception:
        pass
    _needs_loc = any(o.get("op") in ("go", "locate", "plan") for o in _ops)
    pre = {}
    # need 来自 plan/意图的字段（选择时已定），不从 goal 文本猜
    try:
        _p = (world or {}).get("plan") or {}
        _pg = str(_p.get("goal") or "")
        if _p.get("need") and (not _pg or _pg == g
                               or _norm(_pg)[:6] == _norm(g)[:6]):
            pre["need"] = str(_p["need"])
    except Exception:
        pass
    # 只有不需要行路的本地链，才把"当前地点类型"当前置条件
    if not _needs_loc:
        if any(w in loc for w in ("溪", "河", "湖", "井", "泉", "桥")): pre["loc_kind"] = "water"
        elif any(w in loc for w in ("林", "树", "果", "山", "谷")): pre["loc_kind"] = "food"
        elif any(w in loc for w in ("铺", "店", "行")): pre["loc_kind"] = "shop"
        elif any(w in loc for w in ("客栈", "厢房", "客房", "旅店")): pre["loc_kind"] = "inn"
    return pre

def record(goal, steps, ok=True, state=None, world=None):
    steps = [str(s) for s in (steps or []) if str(s).strip()]
    if not ok or len(steps) < 2: return None
    from aqi.mind import ops
    abs_steps = ops.abstract(steps)
    d = runtime.load(KEY, {})
    k = _norm(goal)[:40] or "未命名"
    pre = _pre(goal, state, world, steps)
    e = d.setdefault(k, {"goal": str(goal)[:60], "steps": steps[:8], "n": 0, "ts": 0, "pre": pre})
    e["steps"] = steps[:8]; e["abs"] = abs_steps; e["n"] = int(e.get("n", 0)) + 1; e["ts"] = time.time()
    if pre: e["pre"] = pre
    runtime.save(KEY, d)
    if e["n"] >= 2:
        try:
            from aqi.memory import recipes
            recipes.save(str(goal)[:40], str(goal)[:60], steps[:8], background=True, source="behavior", pre=pre, abs_steps=abs_steps)
        except Exception:
            pass
    return e

def lookup(goal, state=None, world=None):
    # 通用步骤 → 按当前地图/背包落地；落不了就不硬编
    k = _norm(goal)[:40]
    e = (runtime.load(KEY, {}) or {}).get(k)
    abs_steps = []
    try:
        from aqi.memory import recipes as _r
        if e and e.get("steps") and _r._pre_ok(e.get("pre"), state or {}, world or {}):
            abs_steps = e.get("abs") or []
        if not abs_steps:
            ab = _r.abstract_for(str(goal), 1, state, world)
            abs_steps = ab[0] if ab else []
        if abs_steps:
            from aqi.mind import ops
            need = ""
            try:
                need = str((e or {}).get("pre", {}).get("need") or "")
                if not need:
                    _p = (world or {}).get("plan") or {}
                    if _p.get("need") and str(_p.get("goal") or "")[:6] == str(goal)[:6]:
                        need = str(_p["need"])
            except Exception:
                need = ""
            return ops.instantiate(abs_steps, state or {}, world or {},
                                   goal=str(goal), need=need)
        st = _r.match_steps(str(goal), 1, state, world)
        if st: return [str(x) for x in st][:8]
    except Exception:
        pass
    return []

def known(goal):
    return bool(lookup(goal))
