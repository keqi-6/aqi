"""统一记忆存储：一个 SQLite，所有"记得的东西"都在这里。
命名空间（ns）区分种类：facts / events / notes / skills / world / self ...
- 文本、来源、置信度、重要性、访问时间、状态（active/suspect/invalid）
- 查询按 相关 × 置信度 × 激活 排序（中文用二元组）
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
import os as _os, sys as _sys
from aqi.core.paths import DATA
import json, math, os, re, sqlite3, time

DB = DATA + "/store.db"
ACT_D = 0.5
STOP = set("的了是在我你他她它们这那有和与就不都也还很更最一个些".split())

class EventConflict(ValueError):
    """同一事件身份被用于不同内容；不得静默覆盖历史。"""

def _tok(s):
    out = set()
    for run in re.findall(r"[A-Za-z_]+|[\u4e00-\u9fa5]+", s or ""):
        if run.isascii():
            if len(run) > 1 and run not in STOP: out.add(run.lower())
        else:
            if len(run) <= 4: out.add(run)
            for i in range(len(run) - 1):
                bg = run[i:i+2]
                if bg not in STOP: out.add(bg)
    return out

def _conn():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB, timeout=30)
    c.execute("""CREATE TABLE IF NOT EXISTS docs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ns TEXT NOT NULL, kind TEXT DEFAULT '', text TEXT NOT NULL,
        meta TEXT DEFAULT '{}', source TEXT DEFAULT '',
        conf REAL DEFAULT 0.6, importance REAL DEFAULT 0.5,
        created REAL, updated REAL, access TEXT DEFAULT '[]',
        status TEXT DEFAULT 'active', supersedes INTEGER DEFAULT 0,
        embedding TEXT DEFAULT '', world TEXT DEFAULT '')""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_docs_ns ON docs(ns, status)")
    # 结构迁移：老库补 embedding 列
    cols = [r[1] for r in c.execute("PRAGMA table_info(docs)")]
    if "embedding" not in cols:
        c.execute("ALTER TABLE docs ADD COLUMN embedding TEXT DEFAULT ''")
    if "world" not in cols:
        c.execute("ALTER TABLE docs ADD COLUMN world TEXT DEFAULT ''")
    if "event_id" not in cols:
        # 多进程第一次打开同一个旧库时，在迁移锁内重新检查。
        c.execute("BEGIN IMMEDIATE")
        try:
            if "event_id" not in [r[1] for r in c.execute("PRAGMA table_info(docs)")]:
                c.execute("ALTER TABLE docs ADD COLUMN event_id TEXT")
            c.commit()
        except BaseException:
            c.rollback()
            c.close()
            raise
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_docs_event_identity "
              "ON docs(world, event_id) WHERE ns='events' AND event_id IS NOT NULL")
    return c

def _ts(v):
    if isinstance(v, (int, float)): return float(v)
    if isinstance(v, str):
        for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%m-%d %H:%M"):
            try: return time.mktime(time.strptime(v[:26], fmt))
            except Exception: continue
    return time.time()

def put(ns, text, kind="", meta=None, source="", conf=None, importance=0.5, ts=None, world="",
        event_id=None, conn=None):
    text = re.sub(r"\s+", " ", str(text)).strip()
    if len(text) < 2: return None
    now = _ts(ts) if ts is not None else time.time()
    if event_id is not None and (ns != "events" or not isinstance(event_id, str)
                                 or not event_id.strip() or len(event_id) > 200
                                 or not isinstance(world, str)):
        raise ValueError("event_id requires events namespace and a nonempty string <=200 chars")
    if conn is not None and (event_id is None or not conn.in_transaction):
        raise ValueError("shared connection requires an identified event and active transaction")
    own = conn is None
    c = _conn() if own else conn
    if event_id is not None:
        # 身份与内容在同一事务核验。重复投递不 touch、不复活已作废记忆。
        try:
            if own:
                c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT id,text,kind,source,meta,created FROM docs "
                            "WHERE ns='events' AND world=? AND event_id=?",
                            (world, event_id)).fetchone()
            payload = json.loads(json.dumps(meta or {}, ensure_ascii=False))
            if row:
                previous = json.loads(row[4] or "{}")
                # 未指定时间的重投可沿用首次时间；显式时间必须一致。
                previous.pop("observed_at", None)
                comparable = dict(payload)
                comparable.pop("observed_at", None)
                if ((row[1], row[2], row[3], previous) != (text, kind, source, comparable)
                        or (ts is not None and float(row[5]) != now)):
                    raise EventConflict("conflicting event identity: " + event_id)
                if own:
                    c.commit()
                return row[0]
            cur = c.execute("""INSERT INTO docs
                (ns,kind,text,meta,source,conf,importance,created,updated,access,status,world,event_id)
                VALUES(?,?,?,?,?,?,?,?,?,?,'active',?,?)""",
                (ns, kind, text, json.dumps(payload, ensure_ascii=False), source,
                 conf if conf is not None else 0.6, importance, now, now,
                 json.dumps([now]), world, event_id))
            if own:
                c.commit()
            return cur.lastrowid
        except BaseException:
            if own:
                c.rollback()
            raise
        finally:
            if own:
                c.close()
    # 旧接口不允许按同文更新已经具备稳定身份的事件。
    row = c.execute("SELECT id,importance,world,status FROM docs WHERE ns=? AND text=? "
                    "AND event_id IS NULL", (ns, text)).fetchone()
    if row:
        # 重新写入要把作废/可疑的记忆复活，否则"再次想起"永远读不到
        c.execute("""UPDATE docs SET updated=?, access=?, status='active',
                     importance=MAX(COALESCE(importance,0), ?),
                     world=CASE WHEN COALESCE(world,'')='' THEN ? ELSE world END
                     WHERE id=?""",
                  (now, json.dumps([now]), importance, world, row[0]))
        c.commit(); c.close(); return row[0]
    cur = c.execute("""INSERT INTO docs(ns,kind,text,meta,source,conf,importance,created,updated,access,status,world)
                       VALUES(?,?,?,?,?,?,?,?,?,?,'active',?)""",
                    (ns, kind, text, json.dumps(meta or {}, ensure_ascii=False), source,
                     conf if conf is not None else 0.6, importance, now, now, json.dumps([now]), world))
    c.commit(); i = cur.lastrowid; c.close(); return i

def _cos(a, b):
    if not a or not b or len(a) != len(b): return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0

def embed(text, timeout=10):
    """调本地嵌入服务（OpenAI 兼容）。失败返回 None，不影响主流程。"""
    import os as _os
    if _os.environ.get("AQI_EMBED_DISABLED"): return None
    try:
        import urllib.request
        body = json.dumps({"input": [text], "model": "potion-multilingual-128M"}).encode()
        req = urllib.request.Request("http://127.0.0.1:8765/v1/embeddings", data=body,
                                     headers={"Content-Type": "application/json"})
        r = json.load(urllib.request.urlopen(req, timeout=timeout))
        return r["data"][0]["embedding"]
    except Exception:
        return None

def set_embedding(i, vec):
    c = _conn(); c.execute("UPDATE docs SET embedding=? WHERE id=?", (json.dumps(vec), i)); c.commit(); c.close()

def _activation(access):
    try: ts = json.loads(access or "[]")
    except Exception: ts = []
    if not ts: return 0.3
    now = time.time()
    vals = []
    for t in ts[-20:]:
        try: vals.append(float(t))
        except Exception:
            try: vals.append(_ts(t))
            except Exception: pass
    if not vals: return 0.3
    s = sum(max(1.0, now - v) ** (-ACT_D) for v in vals)
    return max(0.0, min(1.0, (math.log(max(s, 1e-9)) + 6) / 6))

def query(ns, q, k=5, min_conf=0.2, include=("active", "suspect"), world=None,
          visibility=None):
    qt = _tok(q)
    c = _conn()
    sql = "SELECT id,kind,text,conf,importance,access,status,source,created,embedding FROM docs WHERE ns=?"
    args = [ns]
    if world:
        sql += " AND (world=? OR world='')"; args.append(world)
    if visibility == "public_strict":
        # 群聊/外部可见：只读显式 public；NULL 是历史未分类，不能默认公开。
        sql += " AND json_extract(meta,'$.visibility') = 'public'"
    elif visibility == "public":
        # 兼容旧调用：public 包含无标签；群聊路径应使用 public_strict。
        sql += " AND (json_extract(meta,'$.visibility') IS NULL OR json_extract(meta,'$.visibility') != 'private')"
    rows = c.execute(sql, args).fetchall()
    c.close()
    qv = embed(q) if q else None
    scored = []
    for r in rows:
        if r[6] not in include: continue
        if r[3] < min_conf: continue
        rel = len(qt & _tok(r[2])) / (len(qt) + 1) if qt else 0
        vec = 0.0
        if qv:
            try: vec = max(0.0, _cos(qv, json.loads(r[9] or "[]")))
            except Exception: vec = 0.0
        if rel <= 0 and vec < 0.35: continue
        act = _activation(r[5])
        scored.append((rel * 0.35 + vec * 0.35 + act * 0.15 + float(r[4]) * 0.15, r))
    scored.sort(key=lambda x: -x[0])
    out = []
    for sc, r in scored[:k]:
        out.append({"id": r[0], "kind": r[1], "text": r[2], "conf": r[3],
                    "importance": r[4], "status": r[6], "source": r[7], "score": round(sc, 3),
                    "created": r[8] if len(r) > 8 else None})
    touch_many([o["id"] for o in out])
    return out

def recent(ns, n=3, world=None, include=("active",)):
    c = _conn()
    sql = ("SELECT id,kind,text,conf,importance,status,source,created,updated "
           "FROM docs WHERE ns=? AND status IN (%s)") % ",".join("?" * len(include))
    args = [ns] + list(include)
    if world:
        sql += " AND (world=? OR world='')"; args.append(world)
    rows = c.execute(sql, args).fetchall(); c.close()
    # 「最近」按**事件发生时间**（created）排；不能按 updated——touch() 每次召回都会改
    # updated，那样「最近」会变成「最近被想起」，把两天前的旧事当成刚发生（M3）。
    # 老库 created 可能是字符串，统一用 _ts()；缺失/坏值退回 0，让它排在后面。
    def _created(r):
        try:
            return _ts(r[7]) if r[7] not in (None, "") else 0.0
        except Exception:
            return 0.0
    rows.sort(key=lambda r: (_created(r), r[0]), reverse=True)
    return [{"id": r[0], "kind": r[1], "text": r[2], "conf": r[3], "importance": r[4],
             "status": r[5], "source": r[6], "created": r[7]} for r in rows[:int(n)]]

def touch_many(ids):
    """记一次「被想起」。只写 access，绝不写 updated。

    updated 是**内容**最后修改时间，召回时间只有一个真相源：access。
    早期这里顺带写 updated，导致 lessons/index/recipes 那些按 updated 排序的
    读者把「最近被想起」当成「最近发生」（events 里 69% 的行被这样改写）。
    """
    ids = [i for i in dict.fromkeys(ids or []) if i is not None]
    if not ids:
        return 0
    c = _conn()
    try:
        qs = ",".join("?" * len(ids))
        rows = c.execute("SELECT id,access FROM docs WHERE id IN (%s)" % qs, ids).fetchall()
        now = time.time()
        upd = []
        for i, a in rows:
            try: acc = json.loads(a or "[]")
            except Exception: acc = []
            acc.append(now)
            upd.append((json.dumps(acc[-30:]), i))
        if upd:
            c.executemany("UPDATE docs SET access=? WHERE id=?", upd)
            c.commit()
        return len(upd)
    finally:
        c.close()

def touch(i):
    return touch_many([i])

def set_meta(i, patch):
    c = _conn()
    row = c.execute("SELECT meta FROM docs WHERE id=?", (i,)).fetchone()
    if not row:
        c.close(); return False
    try: m = json.loads(row[0] or "{}")
    except Exception: m = {}
    m.update(patch or {})
    c.execute("UPDATE docs SET meta=? WHERE id=?", (json.dumps(m, ensure_ascii=False), i))
    c.commit(); c.close(); return True

def get(i):
    c = _conn()
    r = c.execute("SELECT id,ns,kind,text,meta,conf,importance,status,world,source,event_id "
                  "FROM docs WHERE id=?", (i,)).fetchone()
    c.close()
    if not r: return None
    return {"id": r[0], "ns": r[1], "kind": r[2], "text": r[3],
            "meta": json.loads(r[4] or "{}"), "conf": r[5], "importance": r[6],
            "status": r[7], "world": r[8], "source": r[9] or "", "event_id": r[10]}

def related(i, k=2, min_sim=0.5):
    """A-MEM 式关联：找语义相近的同类记忆。"""
    base = get(i)
    if not base: return []
    c = _conn()
    row = c.execute("SELECT embedding FROM docs WHERE id=?", (i,)).fetchone()
    if not row or not row[0]: c.close(); return []
    try: vec = json.loads(row[0])
    except Exception: c.close(); return []
    rows = c.execute("SELECT id,text,embedding FROM docs WHERE ns=? AND status='active' AND id!=?",
                     (base["ns"], i)).fetchall()
    c.close()
    out = []
    for rid, text, emb in rows:
        try: sim = _cos(vec, json.loads(emb or "[]"))
        except Exception: continue
        if sim >= min_sim: out.append((sim, rid, text))
    out.sort(reverse=True)
    return [{"id": r, "text": t[:100], "sim": round(sm, 2)} for sm, r, t in out[:k]]

def invalidate(i, reason="", superseded_by=None):
    """作废一条记忆。状态迁移走 mark_status；原因写进 meta.status_reason。

    旧实现里有一行 `... if False else ...`：字面量恒假，带 jsonb_set 的分支
    从不执行，reason 一直被丢掉。这里改成直连 mark_status，reason 不再丢。
    """
    ok = mark_status(int(i), "invalid", reason)
    if superseded_by is not None:
        c = _conn()
        c.execute("UPDATE docs SET supersedes=? WHERE id=?", (int(superseded_by), int(i)))
        c.commit(); c.close()
    return ok

def mark_status(i, status, reason=""):
    """唯一状态迁移入口：active/suspect/invalid；reason 只做审计。"""
    if status not in ("active", "suspect", "invalid"):
        return False
    c = _conn()
    c.execute("UPDATE docs SET status=?, updated=? WHERE id=?", (status, time.time(), i))
    c.commit(); c.close()
    if reason:
        try: set_meta(i, {"status_reason": str(reason)[:80]})
        except Exception: pass
    return True

def stats():
    c = _conn()
    rows = c.execute("SELECT ns, status, count(*) FROM docs GROUP BY ns, status").fetchall()
    c.close()
    out = {}
    for ns, st, n in rows: out.setdefault(ns, {})[st] = n
    return out

def export_jsonl(path, ns=None):
    c = _conn()
    q = "SELECT ns,kind,text,meta,source,conf,importance,created,updated,access,status,event_id,world FROM docs"
    args = ()
    if ns: q += " WHERE ns=?"; args = (ns,)
    with open(path, "w", encoding="utf-8") as f:
        for r in c.execute(q, args):
            f.write(json.dumps({"ns": r[0], "kind": r[1], "text": r[2], "meta": json.loads(r[3] or "{}"),
                                "source": r[4], "conf": r[5], "importance": r[6],
                                "created": r[7], "updated": r[8],
                                "access": json.loads(r[9] or "[]"), "status": r[10],
                                "event_id": r[11], "world": r[12]},
                               ensure_ascii=False) + "\n")
    c.close()

if __name__ == "__main__":
    put("facts", "未明谷溪边可以装水", kind="饮水", source="pkuxkx", conf=0.9)
    put("events", "在酒铺问老汉水在哪", kind="对话")
    print(query("facts", "哪里能装水"))
    print(stats())
