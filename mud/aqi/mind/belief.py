"""信念：带置信度和时间的记忆（统一走 store，不再单独维护 belief.json）。

- 房间/边/NPC：见过几次、多久以前
- 置信度随时间衰减；越新越常走越可信
- 探索用"信息气味"排序，不是随机
"""
import json
import sys
import time

sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import store as S
from aqi.memory import facade

NS = "belief"
LANDMARK = "landmark"


def _row(text):
    c = S._conn()
    r = c.execute("SELECT id,meta FROM docs WHERE ns=? AND text=? AND status='active'",
                  (NS, text)).fetchone()
    c.close()
    if not r:
        return None
    try:
        meta = json.loads(r[1] or "{}")
    except Exception:
        meta = {}
    return {"id": r[0], "meta": meta}


def _decay(ts, half_days=7.0):
    age = max(0.0, (time.time() - float(ts or 0)) / 86400.0)
    return 0.5 ** (age / half_days)


def observe(kind, key, n=1):
    text = f"{kind}:{key}"
    ts = time.time()
    r = _row(text)
    if r:
        meta = dict(r["meta"])
        meta["n"] = int(meta.get("n", 0)) + n
        meta["ts"] = ts
        S.set_meta(r["id"], meta)
        return {"n": meta["n"], "ts": ts}
    facade.put(NS, text, meta={"n": int(n), "ts": ts}, source="belief",
          importance=0.5, world="mud")
    return {"n": int(n), "ts": ts}


def info(kind, key):
    r = _row(f"{kind}:{key}")
    if not r:
        return {"n": 0, "conf": 0.0, "age_h": None}
    n = int(r["meta"].get("n", 0))
    ts = float(r["meta"].get("ts", 0))
    if not n:
        return {"n": 0, "conf": 0.0, "age_h": None}
    conf = min(0.95, 0.25 + 0.12 * n) * _decay(ts)
    return {"n": n, "conf": round(conf, 2), "age_h": round((time.time() - ts) / 3600.0, 1)}


def stale(kind, key, hours=24):
    i = info(kind, key)
    return i["n"] == 0 or (i["age_h"] or 999) > hours


def landmark():
    r = _row(LANDMARK)
    return (r["meta"].get("room") if r else "") or ""


def note_landmark(room):
    if not room:
        return
    if any(w in room for w in ("桥", "镇", "庄", "铺", "店", "行", "村", "城")):
        ts = time.time()
        r = _row(LANDMARK)
        if r:
            S.set_meta(r["id"], {"room": str(room), "ts": ts})
        else:
            facade.put(NS, LANDMARK, meta={"room": str(room), "ts": ts}, source="belief",
                  importance=0.4, world="mud")


def _load():
    """兼容旧调用：返回 {key: {n, ts}}（含 landmark）。低频，不用于热路径。"""
    c = S._conn()
    rows = c.execute("SELECT text,meta FROM docs WHERE ns=? AND status='active'", (NS,)).fetchall()
    c.close()
    d = {}
    for t, m in rows:
        try:
            d[t] = json.loads(m or "{}")
        except Exception:
            d[t] = {}
    return d


def _save(_d):
    """兼容旧调用：信念逐条写 store，不再整表保存。"""
    return None


def scent(state, world):
    """给当前未知方向打"信息气味"分：目的地像不像我要找的地方。"""
    from aqi.world import map as worldmap
    try:
        m = worldmap.load()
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
