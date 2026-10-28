"""整备：游侠的习惯——出远门前把水粮拉到满（游戏谷口要八成，她给自己定十成）。
不是硬锁，是给候选加权 + 在补给点优先补满。
"""
TARGET = 0.9      # 她自己的标准：够用（不必 100%）
GATE = 0.8        # 游戏硬门槛：谷口八成

def state(st):
    hp = st.get("hp_num") or {}
    def r(k):
        v, m = hp.get(k), hp.get("max_" + k)
        return (v / m) if (v is not None and m) else None
    w, f = r("water"), r("food")
    gaps = {}
    if w is not None: gaps["water"] = max(0.0, TARGET - w)
    if f is not None: gaps["food"] = max(0.0, TARGET - f)
    ready = all(v <= 0.05 for v in gaps.values()) if gaps else True
    gate_ok = all((v is None or v >= GATE) for v in (w, f))
    return {"water": w, "food": f, "gaps": gaps, "ready": ready, "gate_ok": gate_ok}

def summary(st):
    s = state(st)
    if s["ready"]: return "水粮都满了"
    parts = []
    if s["gaps"].get("water", 0) > 0.05: parts.append(f"水还差 {s['gaps']['water']:.0%}")
    if s["gaps"].get("food", 0) > 0.05: parts.append(f"食物还差 {s['gaps']['food']:.0%}")
    return "、".join(parts) + ("；没到谷口要求的八成" if not s["gate_ok"] else "")
