"""停滞检测：只停/提醒，不强制换方向。

进度账本只记地点/水/食；A-B-A-B 且需求无改善算一次 warning；
第二次停 loop。新地点/水食增长会清零。
"""
import time

MAX_HISTORY = 12


def _num(state, key):
    v = (state or {}).get(key)
    if v is None:
        v = ((state or {}).get("hp_num") or {}).get(key)
    try:
        return int(v) if v is not None else None
    except Exception:
        return None


def _snapshot(state):
    return {"loc": str((state or {}).get("location") or ""),
            "water": _num(state, "water"), "food": _num(state, "food"),
            "at": time.time()}


def note(world, state, plan=None):
    world = world if world is not None else {}
    hist = list(world.get("progress_ledger") or [])
    snap = _snapshot(state)
    if plan is not None:
        snap["plan"] = list(plan or [])[:6]
    hist.append(snap)
    hist = hist[-MAX_HISTORY:]
    world["progress_ledger"] = hist

    locs = [str(x.get("loc") or "") for x in hist]
    loop = (len(locs) >= 4 and locs[-4] == locs[-2] and
            locs[-3] == locs[-1] and locs[-4] != locs[-3])

    progress = False
    if len(hist) >= 2:
        prev = hist[-2]
        for k in ("water", "food"):
            a, b = prev.get(k), snap.get(k)
            if a is not None and b is not None and b > a:
                progress = True
    if progress:
        world["stagnation_warnings"] = 0
        world.pop("stagnation_notice", None)
        return {"warning": False, "stop": False, "reason": ""}

    if not loop:
        world["stagnation_warnings"] = 0
        world.pop("stagnation_notice", None)
        return {"warning": False, "stop": False, "reason": ""}

    n = int(world.get("stagnation_warnings") or 0) + 1
    world["stagnation_warnings"] = n
    world["stagnation_notice"] = f"你已经在 {locs[-3]} 和 {locs[-1]} 之间来回走；换个办法或停一下。"
    return {"warning": True, "stop": n >= 2,
            "reason": "location_loop" if n < 2 else "stagnation"}
