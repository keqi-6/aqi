"""预期结果：做这个动作，世界大概会变成什么样；离目标更近多少。
只用她学过的（喝一口涨多少、吃一口涨多少、走过的路），不查源码。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

def _r(state, k):
    hp = state.get("hp_num") or {}
    v, m = hp.get(k), hp.get("max_" + k)
    return (v / m) if (v is not None and m) else None

def food_gain():
    d = runtime.load("food_gain", {})
    return round(d.get("sum", 0) / d["n"], 1) if d.get("n") else None

def learn_food(before, after, n=1):
    try:
        b, a = (before or {}).get("food"), (after or {}).get("food")
        if b is None or a is None or a <= b or n < 1: return None
        d = runtime.load("food_gain", {"n": 0, "sum": 0})
        d["n"] += n; d["sum"] += (a - b)
        runtime.save("food_gain", d)
    except Exception:
        pass

def predict(cmd, state, world):
    v = str(cmd or "").split()[0].lower()
    out = {}
    if v in ("drink", "he"):
        try:
            from aqi.body import containers as _ct
            g = _ct.sip_gain()
        except Exception:
            g = None
        if g: out["water"] = g
    elif v == "eat":
        g = food_gain()
        if g: out["food"] = g
    elif v in ("fill",):
        out["container"] = "满"
    elif v in ("north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "up", "down"):
        try:
            import json, os
            m = json.load(open(os.path.join(os.environ.get("AQI_MUD", "/opt/qqbot/mud"), "map.json")))
            out["location"] = (m.get("edges") or {}).get(f"{state.get('location')}|{v}")
        except Exception:
            pass
    return out

def deficit(state, world):
    w, f = _r(state, "water"), _r(state, "food")
    d = 0.0
    if w is not None: d += max(0.0, 0.7 - w)
    if f is not None: d += max(0.0, 0.7 - f)
    return d

def progress_toward(cmd, state, world, intention):
    """预估这一步让"缺口/距离目标"改善多少（0~1）。"""
    p = predict(cmd, state, world)
    old = deficit(state, world)
    hp = dict(state.get("hp_num") or {})
    if "water" in p and hp.get("water") is not None: hp["water"] = hp["water"] + p["water"]
    if "food" in p and hp.get("food") is not None: hp["food"] = hp["food"] + p["food"]
    sim = dict(state, hp_num=hp)
    if "location" in p and p["location"]: sim["location"] = p["location"]
    new = deficit(sim, world)
    gain = old - new
    # 目标房间：距离变短也算进展
    if intention and "去" in (intention.get("goal") or "") and p.get("location"):
        try:
            from aqi.mind import route
            tgt = (intention.get("goal") or "").replace("去", "").strip()[:8]
            for r in (world.get("_rooms") or []):
                if tgt in r:
                    if route.path(sim["location"], r) is not None:
                        gain += 0.1
                    break
        except Exception:
            pass
    return max(0.0, min(1.0, gain))
