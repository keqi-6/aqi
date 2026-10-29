"""情景记忆（统一存储的适配器）：写 events，读 events。"""
import time
from aqi.core import store as S
from aqi.memory import facade

def remember(text, importance=0.5, kind="event", world="mud"):
    return facade.put("events", text, kind=kind, importance=importance, world=world)

def latest(world="mud", n=1):
    """最近的事件（跨世界取）。"""
    rows = S.recent("events", n=n, world=world)
    return rows[:n]

def recall(query, k=3, min_conf=0.0, world="mud", expand=True, allow_private=True):
    rows = S.query("events", query, k=k, min_conf=0.0, world=world,
                   visibility=None if allow_private else "public_strict")
    if expand and rows:
        try:
            rel = S.related(rows[0]["id"], k=1, min_sim=0.55)
            for r in rel:
                rows.append({"text": "（联想到）" + r["text"], "id": r["id"], "importance": 0.5,
                             "ts": time.time(), "imp": 0.5})
        except Exception:
            pass
    _seen, _uniq = set(), []
    for r in rows:
        _k = "".join(str(r.get("text") or "").lower().split())[:60]
        if _k and _k in _seen: continue
        _seen.add(_k); _uniq.append(r)
    rows = _uniq
    for r in rows:
        r["ts"] = r.get("created") or time.time()
        r["imp"] = r.get("importance", 0.5)
    return rows
