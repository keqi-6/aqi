"""信念：世界模型不是"知道/不知道"两态，而是带置信度和时间的记忆。
- 房间/边/NPC/店货：见过几次、多久以前
- 置信度随时间衰减；越新越常走越可信
- 探索用"信息气味"排序，不是随机
"""
import sys, time, json
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime
from aqi.core.paths import MUD

KEY = "belief"

def _load(): return runtime.load(KEY, {})
def _save(d): runtime.save(KEY, d)

def _decay(ts, half_days=7.0):
    age = max(0.0, (time.time() - float(ts or 0)) / 86400.0)
    return 0.5 ** (age / half_days)

def observe(kind, key, n=1):
    d = _load(); e = d.setdefault(f"{kind}:{key}", {"n": 0, "ts": 0})
    e["n"] = int(e.get("n", 0)) + n; e["ts"] = time.time()
    _save(d); return e

def info(kind, key):
    e = _load().get(f"{kind}:{key}") or {}
    n = int(e.get("n", 0)); ts = float(e.get("ts", 0))
    if not n: return {"n": 0, "conf": 0.0, "age_h": None}
    conf = min(0.95, 0.25 + 0.12 * n) * _decay(ts)
    return {"n": n, "conf": round(conf, 2), "age_h": round((time.time() - ts) / 3600.0, 1)}

def stale(kind, key, hours=24):
    i = info(kind, key)
    return i["n"] == 0 or (i["age_h"] or 999) > hours

def landmark():
    """最近到过的地标，迷路时回这里。"""
    return _load().get("last_landmark") or ""

def note_landmark(room):
    if not room: return
    if any(w in room for w in ("桥", "镇", "庄", "铺", "店", "行", "村", "城")):
        d = _load(); d["last_landmark"] = room; d["landmark_ts"] = time.time(); _save(d)

def scent(state, world):
    """给当前未知方向打"信息气味"分：目的地像不像我要找的地方。"""
    from aqi.core.paths import MUD
    try:
        m = json.load(open(MUD + "/map.json", encoding="utf-8"))
    except Exception:
        return []
    here = state.get("location") or ""
    want = []
    if (world.get("drives", {}).get("困") or 0) > 0.7: want += ["客栈", "厢房", "庄", "店"]
    if (world.get("drives", {}).get("饥饿") or 0) > 0.3: want += ["林", "果", "店", "铺", "镇"]
    if (world.get("drives", {}).get("口渴") or 0) > 0.3: want += ["溪", "河", "桥", "井", "泉"]
    out = []
    for d in (world.get("frontier") or []):
        dst = (m.get("edges") or {}).get(f"{here}|{d}")
        name = str(dst or "")
        s = 0.2
        if any(w in name for w in want): s += 0.6
        if dst and not info("room", dst)["n"]: s += 0.2
        if dst and info("edge", f"{here}|{d}")["n"]: s += 0.1
        out.append({"dir": d, "to": name, "scent": round(s, 2)})
    out.sort(key=lambda x: -x["scent"])
    return out
