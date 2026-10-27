"""生存分层：不是硬接管，而是给候选加权。
0 舒适（>60%） 1 注意（<35%） 2 危急（<15%）
"""
def urgency(state):
    hp = state.get("hp_num") or {}
    def pct(k):
        v, m = hp.get(k), hp.get("max_" + k)
        if v is None or not m: return None
        return v / m
    w, f = pct("water"), pct("food")
    level = 0
    for x in (w, f):
        if x is None: continue
        if x < 0.15: level = 2
        elif x < 0.35 and level < 2: level = 1
    return {"water": w, "food": f, "level": level}

def is_survival(cmd):
    c = str(cmd or "").lower()
    return c.startswith(("drink", "fill", "eat", "get ye guo", "get hulu"))

def multiplier(level, cmd):
    """生存候选放大，其他活动压制；返回额外加分。"""
    if is_survival(cmd):
        return {0: 0.0, 1: 0.25, 2: 0.8}[level]
    return {0: 0.0, 1: -0.05, 2: -0.5}[level]
