"""意图：跨轮挂着的事——目标、为什么、下一步、进度、上次推进。

统一存 store（ns=intentions），不再维护 intentions.json。
docs.status 只表示记录是否有效；意图自己的状态（active/done/abandoned/
forgotten）放 meta.status，两者不混用。
"""
import json
import re as _re
import sys
import time
import uuid

sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import store as S
from aqi.memory import facade

NS = "intentions"


def _meta(row):
    try:
        return json.loads(row[1] or "{}")
    except Exception:
        return {}


def _rows(include=("active",)):
    c = S._conn()
    q = ("SELECT id,meta,status,updated FROM docs WHERE ns=? AND status IN (%s)"
         % ",".join("?" * len(include)))
    rows = c.execute(q, (NS,) + tuple(include)).fetchall()
    c.close()
    out = []
    for i, m, st, up in rows:
        d = _meta((i, m))
        d["id"] = d.get("id") or str(i)
        d["_doc"] = i
        d["_status"] = st
        out.append(d)
    return out


def _active_rows():
    return [r for r in _rows(("active",)) if r.get("status") == "active"]


def _find(goal=None, iid=None):
    for r in _rows(("active", "invalid")):
        if iid is not None and str(r.get("id")) == str(iid):
            return r
        if goal is not None and str(r.get("goal") or "") == str(goal):
            return r
    return None


def all():
    """返回全部意图（活跃 + 最近非活跃），与旧 JSON 字段兼容。"""
    rows = _rows(("active", "invalid"))
    act = [r for r in rows if r.get("status") == "active"]
    rest = [r for r in rows if r.get("status") != "active"][-10:]
    return act + rest


def save(items):
    """兼容旧调用：逐条 upsert（不再整表写）。"""
    for it in (items or []):
        _upsert(it)
    return items


def _upsert(it):
    iid = str(it.get("id") or "")
    meta = {k: v for k, v in it.items() if not str(k).startswith("_")}
    meta["id"] = iid or (meta.get("id") or uuid.uuid4().hex[:8])
    doc_status = "active" if meta.get("status") == "active" else "invalid"
    row = _find(iid=meta["id"])
    if not row:
        i = facade.put(NS, "intent:" + meta["id"], kind="intent", meta=meta,
                  source=meta.get("source") or "self", importance=0.6, world="mud")
        if i and doc_status != "active":
            S.mark_status(i, doc_status, "intent:" + str(meta.get("status") or ""))
        return meta["id"]
    S.set_meta(row["_doc"], meta)
    if row["_status"] != doc_status:
        S.mark_status(row["_doc"], doc_status, "intent:" + meta.get("status", ""))
    return meta["id"]


def _norm(t):
    t = _re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", str(t))
    for a, b in (("打听", "问"), ("询问", "问"), ("寻", "找"), ("瞧瞧", "看"), ("看看", "看")):
        t = t.replace(a, b)
    return t


def _grams(t):
    t = _norm(t)
    return {t[i:i + 2] for i in range(max(0, len(t) - 1))}


def _similar(a, b):
    a, b = _norm(a), _norm(b)
    if not a or not b:
        return False
    if a[:4] == b[:4]:
        return True
    ga, gb = _grams(a), _grams(b)
    if ga and gb and len(ga & gb) / len(ga | gb) >= 0.45:
        return True
    KEYS = ("往东", "往西", "找水源", "找客栈", "任务", "客栈", "水源", "镇上", "问", "打听", "找", "去", "走")
    ka = {w for w in KEYS if w in a}
    kb = {w for w in KEYS if w in b}
    return bool(ka and kb and len(ka & kb) >= 2)


def _cos_dup(a, b):
    try:
        va, vb = S.embed(a, timeout=0.5), S.embed(b, timeout=0.5)
        if not va or not vb:
            return False
        dot = sum(x * y for x, y in zip(va, vb))
        na = sum(x * x for x in va) ** 0.5
        nb = sum(y * y for y in vb) ** 0.5
        return dot / (na * nb + 1e-9) > 0.82
    except Exception:
        return False


def prune(keep=5):
    # M16/P1-5：承诺不是普通意图，不能被“只留 5 条”静默忘掉；
    # 它只由 close / TTL / 用户明确撤销来结束。
    items = [it for it in _active_rows() if it.get("kind") != "promise"]
    items.sort(key=lambda x: (-float(x.get("progress", 0)), -x.get("last", 0)))
    out = []
    for it in items:
        if any(_similar(it.get("goal", ""), k.get("goal", "")) for k in out):
            it["status"] = "forgotten"
            _upsert(it)
            continue
        out.append(it)
        if len(out) >= keep:
            for rest in items:
                if rest not in out and rest.get("status") == "active":
                    rest["status"] = "forgotten"
                    _upsert(rest)
            break
    return out


def add(goal, why="", next_step="", ttl=3 * 86400, source="self", kind="other"):
    g = str(goal).strip()[:60]
    if not g:
        return None
    for it in _rows(("active", "invalid")):
        if it.get("goal") == g or _similar(it.get("goal", ""), g) or _cos_dup(it.get("goal", ""), g):
            # 同一件事（含已经 done/abandoned 的）复用同一条，不再重复新建
            if it.get("status") != "active":
                it.update({"status": "active", "progress": 0.0, "next": str(next_step)[:60],
                           "created": time.time(), "last": time.time(),
                           "last_progress_at": time.time(), "ttl": ttl,
                           "source": source, "kind": kind})
                _upsert(it)
            return it
    it = {"id": uuid.uuid4().hex[:8], "goal": g, "why": str(why)[:80],
          "next": str(next_step)[:60], "progress": 0.0, "status": "active",
          "created": time.time(), "last": time.time(), "last_progress_at": time.time(),
          "ttl": ttl, "source": source, "kind": kind, "notes": []}
    _upsert(it)
    return it


def current():
    now = time.time()
    best = None
    for it in _active_rows():
        if now - float(it.get("last", 0)) > float(it.get("ttl", 3 * 86400)):
            it["status"] = "forgotten"
            _upsert(it)
            continue
        age = (now - float(it.get("created", now))) / 86400
        score = 1.0 / (1 + age) + 0.4 * float(it.get("progress", 0))
        if not best or score > best[0]:
            best = (score, it)
    return best[1] if best else None


def touch(iid, note="", progress=None, next_step=None):
    for it in _active_rows():
        if str(it.get("id")) != str(iid):
            continue
        it["last"] = time.time()
        if progress is not None:
            _old = float(it.get("progress", 0))
            it["progress"] = max(0.0, min(1.0, progress))
            if it["progress"] > _old + 1e-6:
                it["last_progress_at"] = time.time()
        if next_step is not None:
            it["next"] = str(next_step)[:60]
        if note:
            it["notes"] = (it.get("notes") or [])[-5:] + [str(note)[:60]]
        _upsert(it)
        return it
    return None


def stalled(hours=2.0):
    now = time.time()
    return [i for i in _active_rows()
            if float(i.get("progress", 0)) < 0.9
            and now - float(i.get("last_progress_at") or i.get("created") or now) > hours * 3600]


def fail(iid, reason="", kind="ability"):
    for it in _active_rows():
        if str(it.get("id")) != str(iid):
            continue
        it["fails"] = int(it.get("fails", 0)) + 1
        it["last_fail"] = time.time()
        it["last_fail_kind"] = kind
        it.setdefault("notes", []).append((reason or kind)[:60])
        it["notes"] = it["notes"][-6:]
        if kind == "ability" and it["fails"] >= 2 and float(it.get("progress", 0)) < 0.3:
            it["status"] = "abandoned"
        elif kind == "world":
            it["next"] = ""
        _upsert(it)
        return it
    return None


def abandoned():
    return [i for i in _rows(("invalid",)) if i.get("status") == "abandoned"]


def complete(iid, note=""):
    for it in _active_rows():
        if str(it.get("id")) != str(iid):
            continue
        it["status"] = "done"
        it["progress"] = 1.0
        it["last"] = time.time()
        if note:
            it.setdefault("notes", []).append(str(note)[:60])
        _upsert(it)
        return it
    return None
