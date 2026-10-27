"""情景记忆（统一存储的适配器）：写 events，读 events。"""
import re, time
import core.store as S

def remember(text, importance=0.5, kind="event", world="mud"):
    return S.put("events", text, kind=kind, importance=importance, world=world)

def recall(query, k=3, min_conf=0.0, world="mud"):
    rows = S.query("events", query, k=k, min_conf=0.0, world=world)
    for r in rows:
        r["ts"] = r.get("created") or time.time()
        r["imp"] = r.get("importance", 0.5)
    return rows
