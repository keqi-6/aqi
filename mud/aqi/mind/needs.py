"""需求层级：马斯洛 + 这个游戏的补丁。
L1 生理：水/食物/睡/伤
L2 安全：濒死风险、危险地点、身上没钱的安全感
L3 归属：关系、想说话、门派/同伴
L4 尊重：胜任、挣钱、名声
L5 自我实现：好奇、探索、任务、武学
低层缺口大时，高层需求让位；低层满足后，高层才抬头。
"""
import sys
from aqi.core.num import num
sys.path.insert(0, "/opt/qqbot/mud")

LEVELS = [
    {"name": "生理", "keys": ("口渴", "饥饿", "困", "疲惫")},
    {"name": "安全", "keys": ("风险", "健康")},
    {"name": "归属", "keys": ("关系", "想说话")},
    {"name": "尊重", "keys": ("胜任", "想挣钱")},
    {"name": "自我实现", "keys": ("好奇", "惦记事")},
]

def _clamp(x): return max(0.0, min(1.0, float(x or 0)))

def assess(world, state):
    d = (world or {}).get("drives") or {}
    hp = (state or {}).get("hp_num") or {}
    # 游戏补丁：身体比 drives 更硬
    body = 0.0
    if hp:
        body = max(1 - _clamp(num(hp, "water") / 300.0),
                   1 - _clamp(num(hp, "food") / 300.0))
    levels = []
    for i, L in enumerate(LEVELS):
        if L["name"] == "生理":
            v = max([_clamp(d.get(k)) for k in L["keys"]] + [body])
        elif L["name"] == "安全":
            v = max(_clamp(d.get("风险")), 0.3 if (world or {}).get("broke") else 0.0)
        else:
            v = max([_clamp(d.get(k)) for k in L["keys"]] or [0.0])
        levels.append({"name": L["name"], "level": i + 1, "deficit": round(v, 3)})
    # 主导层：最低的、缺口过线的层
    dom = next((x for x in levels if x["deficit"] >= 0.45), levels[0] if levels[0]["deficit"] > 0.25 else None)
    # 权重：主导层 1.0；更低层（已满足）衰减；更高层被压低
    weights = {}
    for x in levels:
        if dom is None: w = 0.6
        elif x["level"] < dom["level"]: w = 0.5
        elif x["level"] == dom["level"]: w = 1.0
        else: w = 0.35
        weights[x["name"]] = w
    return {"levels": levels, "dominant": dom["name"] if dom else "", "weights": weights}

SAT_KEY = "satiety"
SAT_HALF_MIN = 45.0

def satisfy(key, amount=0.6):
    """记录一次满足；同类需求短时间内的边际效用会下降。"""
    from aqi.core import runtime
    import time
    d = runtime.load(SAT_KEY, {})
    e = d.setdefault(str(key), {"lvl": 0.0, "ts": 0})
    age = max(0.0, (time.time() - float(e.get("ts") or 0)) / 60.0)
    lvl = float(e.get("lvl") or 0) * (0.5 ** (age / SAT_HALF_MIN))
    e["lvl"] = max(0.0, min(1.0, lvl + float(amount)))
    e["ts"] = time.time()
    runtime.save(SAT_KEY, d)
    return e

def satiation(key):
    from aqi.core import runtime
    import time
    e = (runtime.load(SAT_KEY, {}) or {}).get(str(key)) or {}
    if not e: return 0.0
    age = max(0.0, (time.time() - float(e.get("ts") or 0)) / 60.0)
    return max(0.0, min(1.0, float(e.get("lvl") or 0) * (0.5 ** (age / SAT_HALF_MIN))))

def weight_for(cons, world, state):
    """给效用里的需求项乘层级权重（只压非主导层，不硬删）。"""
    if not cons: return cons
    a = assess(world, state); w = a["weights"]
    m = {"渴": "生理", "饿": "生理", "困": "生理", "疲惫": "生理", "风险": "安全",
         "关系": "归属", "社交": "归属", "胜任": "尊重", "钱": "尊重",
         "好奇": "自我实现", "探索": "自我实现", "任务": "自我实现", "进展": "自我实现"}
    for k in list(cons.keys()):
        lv = m.get(k)
        if lv and cons[k] != 0:
            _w = w.get(lv, 0.6)
            if k == "任务": _w = max(0.8, _w)   # 已接的任务是承诺，不该被压没
            cons[k] = cons[k] * _w
    return cons
