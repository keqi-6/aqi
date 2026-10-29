"""地点经验：统一记忆层（store.db 的 facts）的门面。

地点不是一张独立表，而是“经历过的记忆”：房间 + 这里怎么满足某个需要
（水/食物/睡/买）+ 代价 + 证据。写入/读取都走 core.store，places.* 的 API
保持不变，调用方不用改。

来源：用户 15:51「根据过往经验知道哪里有水」；ledger §155。
参考：airi memory.ts（记忆条目+作用域，程序只做索引）；Voyager skill.py
（条目由 LLM 产出，程序只存/检索）。
"""
import json
import time

from aqi.core import store as S
from aqi.memory import facade

META_KEY = "place_meta"   # 兼容旧调用；新数据不再写它
KINDS = ("water", "food", "sleep", "shop", "npc", "quest")
PREFIX = "place:"

_RANK = {"confirmed": 3, "suspect": 2, "observed": 1}


def _rows(kind=None):
    c = S._conn()
    q = ("SELECT id,kind,text,meta,conf,source,status,updated FROM docs "
         "WHERE ns='facts' AND kind LIKE 'place:%'")
    args = []
    if kind:
        q += " AND kind=?"; args.append(PREFIX + kind)
    rows = c.execute(q, args).fetchall()
    c.close()
    out = []
    for i, k, t, m, cf, src, st, up in rows:
        try:
            meta = json.loads(m or "{}")
        except Exception:
            meta = {}
        out.append({"id": i, "kind": k, "room": meta.get("room") or t,
                    "text": t, "meta": meta, "conf": cf, "source": src,
                    "status": st, "updated": up})
    return out


def _active(kind=None):
    return [r for r in _rows(kind)
            if r["status"] == "active" and r["meta"].get("status") != "denied"]


def _desc(kind, meta):
    how = str(meta.get("how") or "")
    what = str(meta.get("what") or "")
    money = "（要花钱）" if meta.get("needs_money") else ""
    if kind == "water":
        if how == "fill":
            return "能装水" + (f"（{what}）" if what else "")
        if how == "buy_drink":
            return f"买{what or '喝的'}喝{money}"
        if how == "drink":
            return f"能喝{what or ''}"
        return "能补水" if how else "有水"
    if kind == "food":
        return f"有{what or '吃的'}" + ("（要花钱）" if meta.get("needs_money") else "")
    if kind == "sleep":
        return "有床可睡" + ("（要花钱）" if meta.get("needs_money") else "")
    if kind == "shop":
        return f"能买{what or '东西'}" + money
    return str(what or "")


def load():
    """兼容旧 API：返回 {kind: [room, ...]}，从记忆里现算。"""
    d = {k: [] for k in KINDS}
    for r in _active():
        k = r["kind"].split(":", 1)[1]
        if k in d and r["room"] not in d[k]:
            d[k].append(r["room"])
    return d


def save(_d):
    """兼容旧 API：地点现在逐条写 store，不再整表保存。"""
    return None


def learn(kind, room, source="observed", conf=0.7, evidence="", extra=None):
    if not kind or not room:
        return False
    room = str(room)
    meta = {"room": room, "evidence": str(evidence or "")[:120],
            "source": source or "observed", "ts": time.time()}
    if extra:
        for k, v in extra.items():
            if v is not None:
                meta[k] = v
    text = f"{room}：{_desc(kind, meta)}"
    old = next((r for r in _active(kind) if r["room"] == room), None)
    if old:
        c = S._conn()
        c.execute("UPDATE docs SET text=?, meta=?, conf=?, source=?, updated=? WHERE id=?",
                  (text, json.dumps(meta, ensure_ascii=False),
                   max(float(old.get("conf") or 0), float(conf or 0.7)),
                   source or old.get("source") or "observed", time.time(), old["id"]))
        c.commit(); c.close()
        return True
    facade.put("facts", text, kind=PREFIX + kind, meta=meta, source=source or "observed",
          conf=conf or 0.7, importance=0.6, world="mud")
    return True


def forget(kind, room):
    rows = [r for r in _active(kind) if r["room"] == str(room)]
    for r in rows:
        S.mark_status(r["id"], "invalid", "forget: " + str(kind))
    return bool(rows)


def mark_denied(kind, room, why=""):
    rows = [r for r in _active(kind) if r["room"] == str(room)]
    for r in rows:
        S.set_meta(r["id"], {"status": "denied", "deny_why": str(why)[:120],
                             "denied_at": time.time()})
    if not rows:
        # 没有正向条目时留一条“这里不是”的记忆
        facade.put("facts", f"{room}：不能补水", kind=PREFIX + kind,
              meta={"room": room, "status": "denied", "deny_why": str(why)[:120],
                    "denied_at": time.time()},
              source="denied", importance=0.4, world="mud")
    return True


def denied(kind, room, ttl=7 * 86400):
    for r in _rows(kind):
        if r["room"] != str(room):
            continue
        if r["meta"].get("status") != "denied":
            return False
        try:
            return time.time() - float(r["meta"].get("denied_at") or 0) <= ttl
        except Exception:
            return True
    return False


def known(kind, last=True):
    rooms = load().get(kind) or []
    if not rooms:
        return ""
    if not last:
        return rooms

    def _key(r):
        meta = next((x["meta"] for x in _active(kind) if x["room"] == r), {}) or {}
        return (_RANK.get(meta.get("source"), 0), float(meta.get("ts") or 0))

    return max(rooms, key=_key)


def info(kind, room):
    r = next((x for x in _active(kind) if x["room"] == str(room)), None)
    if not r:
        return {}
    meta = dict(r["meta"])
    meta.setdefault("source", r["source"])
    meta.setdefault("conf", r["conf"])
    return meta


def set_here(world, kind, room):
    if kind:
        world[f"{kind}_here"] = room


def clear_here(world, kind):
    world[f"{kind}_here"] = None


def here(world, kind, room):
    return (world or {}).get(f"{kind}_here") == room
