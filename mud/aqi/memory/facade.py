"""单库记忆门面：类型化 remember/recall/forget/conflict。

不新增存储：所有记忆仍在 aqi.core.store 的 docs 表。
- ns 表示类型：events / facts / self / people / skills / recipes / notes
- meta 存 provenance：refs / subject / predicate / object / observed_at / tags
- bus 只做事件流，不是记忆。
"""
import json
import time
from uuid import uuid4

from aqi.core import store as S

TYPES = ("events", "facts", "self", "notes", "people", "skills", "recipes")
ALLOWED_NS = set(TYPES) | {"lessons", "belief", "plans", "actions", "intentions", "world"}


def _put(ns, text, **kw):
    if ns not in ALLOWED_NS:
        raise ValueError("unknown ns: " + str(ns))
    meta = kw.get("meta") or {}
    vis = str(meta.get("visibility") or "")
    world = str(kw.get("world") or "")
    if vis == "private" and not world.startswith("qq"):
        raise ValueError("private memory cannot enter world=" + world)
    return S.put(ns, text, **kw)


def adjust_conf(i, delta, status_below=None):
    g = S.get(i)
    if not g:
        return False
    conf = max(0.0, min(1.0, float(g.get("conf") or 0.6) + float(delta)))
    fields = {"conf": conf}
    if status_below is not None and conf < float(status_below):
        fields["status"] = "suspect"
    return update(i, **fields)


def touch_where(where, args=(), conn=None):
    own = conn is None
    c = conn or S._conn()
    c.execute("UPDATE docs SET created=updated WHERE " + where, tuple(args))
    if own:
        c.commit(); c.close()
    return True


def invalidate_where(where, args=(), conn=None):
    """批量作废的唯一入口；where 由调用方给，但 SQL 留在 facade。"""
    own = conn is None
    c = conn or S._conn()
    q = "UPDATE docs SET status='invalid', updated=?"
    if where:
        q += " WHERE " + where
    cur = c.execute(q, (time.time(),) + tuple(args))
    if own:
        c.commit(); c.close()
    return max(0, cur.rowcount)


def invalidate(i, reason="", supersedes=None, conn=None):
    """删除/作废记忆的唯一入口；支持调用方已有事务连接。"""
    if conn is not None:
        conn.execute("UPDATE docs SET status='invalid', updated=? WHERE id=?", (time.time(), int(i)))
        if supersedes is not None:
            conn.execute("UPDATE docs SET supersedes=? WHERE id=?", (int(supersedes), int(i)))
        return True
    S.mark_status(int(i), "invalid", reason)
    if supersedes is not None:
        update(i, supersedes=int(supersedes))
    return True


def put(ns, text, **kw):
    """兼容旧适配器的统一写入口；P4b 加 ns/visibility 校验。"""
    return _put(ns, text, **kw)


def update(i, **fields):
    """门面内更新单条记忆的字段（text/meta/conf/source/importance/status/world）。"""
    allowed = {"text", "meta", "conf", "source", "importance", "status", "supersedes", "world"}
    sets, args = [], []
    for k, v in fields.items():
        if k not in allowed:
            raise ValueError("bad field: " + k)
        if k == "meta":
            v = json.dumps(v or {}, ensure_ascii=False)
        sets.append(k + "=?")
        args.append(v)
    if not sets:
        return False
    sets.append("updated=?")
    args.append(time.time())
    args.append(int(i))
    c = S._conn()
    try:
        c.execute("UPDATE docs SET " + ", ".join(sets) + " WHERE id=?", args)
        c.commit()
        return True
    finally:
        c.close()


def _meta(base=None, **kw):
    m = dict(base or {})
    for k, v in kw.items():
        if v not in (None, "", [], {}):
            m[k] = v
    return m


def remember_event(text, world="mud", source="", refs=None, importance=0.5,
                   ts=None, kind="event", meta=None, event_id=None, conn=None):
    m = dict(meta or {})
    legacy_id = m.pop("event_id", None)
    if event_id is not None and legacy_id is not None and event_id != legacy_id:
        raise ValueError("conflicting event_id arguments")
    identity = event_id if event_id is not None else legacy_id
    if identity is None:
        identity = uuid4().hex
    m = _meta(m, refs=list(refs or []) or None,
              observed_at=float(ts if ts is not None else time.time()))
    return _put("events", text, kind=kind, meta=m, source=source,
                 importance=importance, ts=ts, world=world, event_id=identity,
                 **({"conn": conn} if conn is not None else {}))


def remember_action(cmd, ok=False, known=True, changes=None, raw="", loc="",
                    world="mud", refs=None, importance=0.5, event_id=None, ts=None, conn=None):
    """逐命令情景：known 才写成败；unknown 只写“试过”。"""
    cmd = str(cmd or "").strip()
    if not cmd:
        return None
    ok = bool(known) and bool(ok)
    state = ("成功" if ok else "失败") if known else "结果未知"
    text = f"在{loc}：{cmd} {state}" if loc else f"{cmd} {state}"
    meta = {"cmd": cmd, "ok": bool(ok), "known": bool(known),
            "changes": changes or {}, "loc": loc, "raw": str(raw or ""),
            "evidence_kind": "action_receipt"}
    return remember_event(text, world=world, source=cmd, refs=refs,
                          importance=importance, kind="action", meta=meta,
                          event_id=event_id, ts=ts, conn=conn)


def remember_transport_receipt(receipt):
    """空闲传输来源，不宣称完整话语或游戏事实；帧身份可序列化重投。"""
    raw = str(receipt.get("raw") or "")
    if not raw:
        return None
    receipt.setdefault("event_id", uuid4().hex)
    receipt.setdefault("received_at", time.time())
    memory_id = remember_event(
        "空闲连接回显（接收片段，混合来源未分类）：" + raw,
        world="mud", source="mud.idle", kind="receipt",
        meta={"raw": raw, "evidence_kind": "transport_receipt",
              "source_kind": "mixed_unclassified", "boundary": "recv_chunk"},
        event_id=receipt["event_id"], ts=receipt["received_at"])
    receipt["memory_id"] = memory_id
    return memory_id


def remember_fact(text, world="mud", source="", subject="", predicate="", object="",
                  conf=0.7, importance=0.6, tags=None, ts=None, meta=None, kind=None):
    # 同一 subject+predicate 的旧事实先标 suspect，再写新事实；不静默覆盖
    for old in _conflicts(world, subject, predicate, text):
        try: S.mark_status(old, "suspect", "contradicted by: " + str(text)[:60])
        except Exception: pass
    m = _meta(meta, subject=subject, predicate=predicate, object=object,
              tags=list(tags or []) or None, observed_at=float(ts or time.time()))
    return _put("facts", text, kind=kind or predicate or "fact", meta=m, source=source,
                 conf=conf, importance=importance, ts=ts, world=world)


def remember_self(text, world="", source="", importance=0.8, meta=None):
    return _put("self", text, kind="self", meta=_meta(meta, observed_at=time.time()),
                 source=source, importance=importance, world=world)


def _conflicts(world, subject, predicate, text):
    if not subject or not predicate:
        return []
    c = S._conn()
    rows = c.execute("SELECT id, meta, text FROM docs WHERE ns='facts' AND status='active' "
                     "AND (world=? OR world='')", (world,)).fetchall()
    c.close()
    out = []
    for i, raw, old_text in rows:
        try: m = json.loads(raw or "{}")
        except Exception: continue
        if (m.get("subject") == subject and m.get("predicate") == predicate
                and old_text != text):
            out.append(i)
    return out


def recall(query, world=None, k=5, ns=("facts", "events", "self"), budget_chars=800):
    """跨类型检索；返回带 ns/world/source/conf/score/meta 的条目。"""
    merged = {}
    for name in ns:
        try:
            for r in S.query(name, query, k=k, world=world):
                merged[r["id"]] = r
        except Exception:
            continue
    items = sorted(merged.values(), key=lambda x: -float(x.get("score") or 0))[:k]
    out, used = [], 0
    for r in items:
        g = S.get(r.get("id")) or {}
        text = str(g.get("text") or r.get("text") or "")
        if used + len(text) > budget_chars:
            text = text[:max(0, budget_chars - used)]
        meta = g.get("meta") or {}
        try:
            observed = float(meta.get("observed_at") or 0)
            age_days = round(max(0.0, (time.time() - observed) / 86400.0), 2) if observed else None
        except Exception:
            age_days = None
        out.append({"id": r.get("id"), "ns": g.get("ns"), "text": text,
                    "event_id": g.get("event_id"),
                    "world": g.get("world") or "", "source": g.get("source") or "",
                    "conf": g.get("conf"), "score": r.get("score"),
                    "age_days": age_days,
                    "why": f"{g.get('ns') or '?'}/{g.get('source') or '-'}/conf={g.get('conf')}",
                    "meta": meta})
        used += len(text)
        if used >= budget_chars:
            break
    return out


def context_pack(query, world=None, k=8, budget_chars=1200,
                 ns=("facts", "events", "self")):
    """给一次判断的 ContextPack：跨源召回、预算内、带 provenance。"""
    items = recall(query, world=world, k=k, ns=ns, budget_chars=max(1, int(budget_chars)))
    out, used, sources = [], 0, {}
    for it in items:
        text = str(it.get("text") or "")
        if not text:
            continue
        if used + len(text) > budget_chars:
            continue
        out.append(it); used += len(text)
        key = it.get("ns") or "?"
        sources[key] = sources.get(key, 0) + 1
    return {"query": query, "items": out, "chars": used,
            "budget": int(budget_chars), "sources": sources}


def forget(i, reason=""):
    return S.mark_status(i, "invalid", reason)


def stats():
    return S.stats()
