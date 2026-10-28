"""野外生存习惯：定期看状态、身上留余量、见水/食物就补。
阈值来自她自己的经验（状态栏可见），不是源码常数。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")

CHECK_EVERY = 600        # 每 10 分钟看一次 hp/i
FOOD_ITEMS = ("ye guo", "yeguo", "ganliang", "gunfu", "mantou", "jiaozi", "rou")

def food_count(state):
    inv = [str(x).lower() for x in (state.get("inventory") or [])]
    return sum(1 for x in inv if any(k in x for k in FOOD_ITEMS))

def containers_count(state):
    inv = [str(x).lower() for x in (state.get("inventory") or [])]
    return sum(1 for x in inv if "hulu" in x or "葫芦" in x or "jiudai" in x or "酒袋" in x)

def stock(state):
    hp = state.get("hp_num") or {}
    def ratio(k):
        v, m = hp.get(k), hp.get("max_" + k)
        return (v / m) if (v is not None and m) else None
    return {"water": ratio("water"), "food": ratio("food"),
            "food_items": food_count(state), "containers": containers_count(state)}

def needs_restock(st):
    w, f = st.get("water"), st.get("food")
    low = (w is not None and w < 0.6) or (f is not None and f < 0.6)
    lacking = st.get("food_items", 0) < 2 or st.get("containers", 0) < 2
    return bool(low or lacking)

def check_due(world):
    return time.time() - float(world.get("last_check") or 0) > CHECK_EVERY


# ── 习惯强度（系统1）────────────────────────────────────────────
HKEY = "habit_strength"
HALF_DAYS = 14.0
THRESH = 0.55

def _clamp(x): return max(0.0, min(1.0, float(x or 0)))

def _cues(state, world):
    loc = str(state.get("location") or "")
    drv = world.get("drives") or {}
    hp = state.get("hp_num") or {}
    out = [f"loc:{loc}"]
    if world.get("water_here") == loc: out.append("at:water")
    if world.get("food_here") == loc: out.append("at:food")
    if any(w in loc for w in ("铺", "店", "行")): out.append("at:shop")
    if (drv.get("口渴") or 0) > 0.3: out.append("need:water")
    if (drv.get("饥饿") or 0) > 0.2: out.append("need:food")
    if (drv.get("困") or 0) > 0.6: out.append("need:sleep")
    if food_count(state) < 2: out.append("stock:food")
    if containers_count(state) < 2: out.append("stock:container")
    return out

def learn(action, state, world, reward=1.0):
    from aqi.core import runtime
    d = runtime.load(HKEY, {})
    for cue in _cues(state, world):
        k = f"{cue}|{str(action)[:30]}"
        e = d.setdefault(k, {"s": 0.0, "ts": 0})
        e["s"] = _clamp(float(e.get("s", 0)) + 0.35 * float(reward))
        e["ts"] = time.time()
    d = {k: v for k, v in d.items() if time.time() - float(v.get("ts", 0)) < 60 * 86400}
    runtime.save(HKEY, d)

def strength(cue, action):
    from aqi.core import runtime
    e = (runtime.load(HKEY, {}) or {}).get(f"{cue}|{str(action)[:30]}")
    if not e: return 0.0
    age = max(0.0, (time.time() - float(e.get("ts", 0))) / 86400.0)
    return _clamp(float(e.get("s", 0)) * (0.5 ** (age / HALF_DAYS)))

def _food_item(state):
    for x in (state.get("inventory") or []):
        if any(k in str(x).lower() for k in FOOD_ITEMS): return str(x)
    return ""

def _room_item(state):
    for x in (state.get("room_items") or state.get("items") or []):
        if any(k in str(x).lower() for k in FOOD_ITEMS): return str(x)
    return ""

def best(state, world):
    """返回一个足够强的习惯动作；没有就到 None，交回深思。"""
    loc = str(state.get("location") or "")
    drv = world.get("drives") or {}
    hp = state.get("hp_num") or {}
    cands = []
    if world.get("water_here") == loc:
        from aqi.body import containers as _ct
        _c = _ct.peek("hulu") or {}
        _lv = str(_c.get("level") or "")
        try:
            from aqi.core import runtime as _rt
            _bad = (_rt.load("fill_bad", {}) or {})
        except Exception:
            _bad = {}
        if (containers_count(state) and _lv not in ("满",) and (hp.get("water") or 0) < 290
                and loc not in _bad):
            cands.append(("fill hulu", "at:water"))
        if containers_count(state) and _lv not in ("空",):
            cands.append(("drink hulu", "at:water"))
        if _lv in ("空", "") and (hp.get("water") or 0) < 290:
            cands.append(("drink", "at:water"))
    fi = _food_item(state)
    if fi and (drv.get("饥饿") or 0) > 0.25: cands.append((f"eat {fi}", "need:food"))
    ri = _room_item(state)
    if ri and food_count(state) < 2: cands.append((f"get {ri}", "stock:food"))
    if any(w in loc for w in ("铺", "店", "行")): cands.append(("list", "at:shop"))
    bestc, bs = None, 0.0
    for cmd, cue in cands:
        s = strength(cue, cmd)
        if s > bs: bestc, bs = cmd, s
    return {"cmd": bestc, "strength": round(bs, 2), "threshold": THRESH} if bestc and bs >= THRESH else None


LKEY = "habit_last"

def _sig(state):
    hp = state.get("hp_num") or {}
    try:
        from aqi.body import containers as _ct
        cv = tuple(sorted((k, str((v or {}).get("level") or "")) for k, v in (_ct.load() or {}).items()))
    except Exception:
        cv = ()
    return (hp.get("water"), hp.get("food"), tuple(state.get("inventory") or []), cv)

def allow(cmd, state):
    """同一动作、状态没变、5 分钟内重复 → 不执行（防死循环）。"""
    from aqi.core import runtime
    e = (runtime.load(LKEY, {}) or {}).get(str(cmd))
    if not e: return True
    if time.time() - float(e.get("ts", 0)) > 300: return True
    return e.get("sig") != _sig(state)

def note_result(cmd, before, after):
    """执行后记录；如果状态没变，说明这个习惯此刻无效，降强度。"""
    from aqi.core import runtime
    d = runtime.load(LKEY, {})
    changed = _sig(before) != _sig(after)
    d[str(cmd)] = {"ts": time.time(), "sig": _sig(after)}
    runtime.save(LKEY, d)
    try:
        if str(cmd).strip().lower().startswith("fill"):
            fb = runtime.load("fill_bad", {}) or {}
            _loc = str((after or {}).get("location") or (before or {}).get("location") or "")
            if _loc:
                if changed: fb.pop(_loc, None)
                else: fb[_loc] = time.time()
                runtime.save("fill_bad", fb)
    except Exception:
        pass
    if not changed:
        hs = runtime.load(HKEY, {})
        for k in list(hs.keys()):
            if k.endswith("|" + str(cmd)[:30]):
                hs[k]["s"] = max(0.0, float(hs[k].get("s", 0)) - 0.5)
        runtime.save(HKEY, hs)
    return changed
