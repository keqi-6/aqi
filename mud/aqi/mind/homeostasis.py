"""稳态需求：水/食物/睡眠/安全/社交/胜任/好奇。
只产生驱力和候选的预期驱力下降，供效用打分；不执行动作。
"""
import time

from aqi.core.num import num

SETPOINTS = {
    "water": 0.85,
    "food": 0.85,
    "sleep": 0.80,
    "safety": 0.80,
    "social": 0.55,
    "competence": 0.60,
    "curiosity": 0.50,
}

WEIGHTS = {"water": 1.0, "food": 1.0, "sleep": 0.7, "safety": 0.9,
           "social": 0.35, "competence": 0.3, "curiosity": 0.25}

CRITICALITY = {"water": 1.0, "food": 0.95, "sleep": 0.55, "shop": 0.30}


def confidence(state):
    """身体事实的置信度：越旧越不敢当“此刻”。"""
    ts = state.get("body_at") or state.get("hp_at")
    if not ts:
        return 0.35
    try:
        age = max(0.0, (time.time() - float(ts)) / 60.0)
    except Exception:
        return 0.35
    if age <= 5:
        return 1.0
    if age <= 10:
        return 0.75
    if age <= 30:
        return 0.45
    return 0.2


def urgency_scores(state, world):
    """唯一的需求竞争：deficit × weight × criticality × confidence。"""
    hp = state.get("hp_num") or {}
    drv = (world or {}).get("drives") or {}

    def ratio(k):
        v, m = hp.get(k), hp.get("max_" + k)
        return (v / m) if (v is not None and m) else 1.0

    c = confidence(state)
    out = {
        "water": (1.0 - _clamp(ratio("water"))) * WEIGHTS["water"] * CRITICALITY["water"] * c,
        "food": (1.0 - _clamp(ratio("food"))) * WEIGHTS["food"] * CRITICALITY["food"] * c,
        "sleep": _clamp(drv.get("困", 0)) * WEIGHTS["sleep"] * CRITICALITY["sleep"] * 0.9,
        "shop": _clamp(drv.get("想挣钱", 0)) * 0.30 * CRITICALITY["shop"],
    }
    return {k: round(v, 3) for k, v in out.items()}


def choose_need(state, world, floor=0.18):
    scores = urgency_scores(state, world)
    need, score = max(scores.items(), key=lambda kv: kv[1])
    return need if score >= floor else None

def _clamp(x):
    try:
        return max(0.0, min(1.0, float(x)))
    except Exception:
        return 0.0

def values(state, world):
    hp = state.get("hp_num") or {}
    drv = world.get("drives") or {}
    out = {}
    for k in ("water", "food"):
        v, m = hp.get(k), hp.get("max_" + k)
        out[k] = _clamp(v / m) if (v is not None and m) else 0.5
    out["sleep"] = 1.0 - _clamp(drv.get("困", 0))
    out["safety"] = 1.0 - _clamp(drv.get("风险", 0))
    out["social"] = _clamp(max(drv.get("想说话", 0), drv.get("关系", 0)))
    out["competence"] = _clamp(drv.get("胜任", 0))
    out["curiosity"] = _clamp(drv.get("好奇", 0))
    return out

def drives(state, world):
    v = values(state, world)
    return {k: round(max(0.0, SETPOINTS[k] - v.get(k, 0.0)) * WEIGHTS[k], 3) for k in SETPOINTS}

def _cmd(c):
    return str(c or "").strip().split()[0].lower() if str(c or "").strip() else ""

def expected_effect(c, state, world):
    """一步动作的预期驱力下降：优先学到的效果，再退启发式。只做估计。"""
    cmd = _cmd(c.get("cmd") if isinstance(c, dict) else c)
    need = (c.get("need") if isinstance(c, dict) else "") or ""
    try:
        from aqi.mind import effects
        learned = effects.expected(cmd)
        if learned:
            hp = state.get("hp_num") or {}
            out = {}
            for k, v in learned.items():
                m = hp.get("max_" + k)
                if m:
                    out[k] = float(v) / float(m)
            if out:
                return out
    except Exception:
        pass
    eff = {}
    if cmd in ("drink", "he"):
        eff["water"] = 0.25
    elif cmd == "eat":
        eff["food"] = 0.30
    elif cmd == "sleep":
        eff["sleep"] = 0.45
    elif cmd in ("fill", "zhuang"):
        eff["water"] = 0.0
    if need == "water":
        eff.setdefault("water", 0.0)
    if need == "food":
        eff.setdefault("food", 0.0)
    if need == "sleep":
        eff.setdefault("sleep", 0.0)
    return eff

def reduction(c, state, world):
    """预期驱力下降总量，归一化到 0~1。"""
    d = drives(state, world)
    eff = expected_effect(c, state, world)
    total = 0.0
    for k, gain in eff.items():
        before = d.get(k, 0.0)
        after = max(0.0, before - float(gain) * WEIGHTS.get(k, 1.0))
        total += before - after
    return round(min(1.0, total), 3)

def explain(state, world):
    d = drives(state, world)
    return "，".join(f"{k}{v:+.2f}" for k, v in sorted(d.items(), key=lambda x: -x[1]) if v > 0.02)
