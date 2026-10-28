"""动作效果学习：从真实 before/after 学一条命令对水/食物的影响。"""
from aqi.core import runtime

KEY = "effect_stats"
MIN_N = 3
MAX = 20

def _hp(d):
    return (d or {}).get("hp_num") or {}

def observe(cmd, before, after):
    cmd = str(cmd or "").strip().lower()
    if not cmd:
        return
    b, a = _hp(before), _hp(after)
    deltas = {}
    for k in ("water", "food"):
        if b.get(k) is not None and a.get(k) is not None:
            deltas[k] = float(a[k]) - float(b[k])
    if not deltas:
        return
    d = runtime.load(KEY, {})
    e = d.setdefault(cmd[:40], {"n": 0, "water": 0.0, "food": 0.0})
    e["n"] = int(e.get("n", 0)) + 1
    for k, v in deltas.items():
        e[k] = float(e.get(k, 0.0)) + v
    d = dict(list(d.items())[-200:])
    runtime.save(KEY, d)

def expected(cmd):
    cmd = str(cmd or "").strip().lower()
    e = (runtime.load(KEY, {}) or {}).get(cmd[:40]) or {}
    n = int(e.get("n", 0))
    if n < MIN_N:
        return {}
    return {"water": e.get("water", 0.0) / n, "food": e.get("food", 0.0) / n}

def explain(cmd):
    e = expected(cmd)
    if not e: return ""
    return "学到的效果：" + "，".join(f"{k}{v:+.0f}" for k, v in e.items())

def observe_delta(cmd, changes):
    """从逐命令 before/after 变化学习；changes 形如 {'water': (0,30)}。"""
    cmd = str(cmd or "").strip().lower()
    if not cmd or not changes:
        return
    d = runtime.load(KEY, {})
    e = d.setdefault(cmd[:40], {"n": 0, "water": 0.0, "food": 0.0})
    e["n"] = int(e.get("n", 0)) + 1
    for k in ("water", "food"):
        if k in changes:
            try:
                b, a = changes[k]
                e[k] = float(e.get(k, 0.0)) + (float(a) - float(b))
            except Exception:
                pass
    d = dict(list(d.items())[-200:])
    runtime.save(KEY, d)
