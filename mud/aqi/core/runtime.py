"""运行态服务：新实例社会状态、任务经验与消费标记同库事务；其余状态保留文件。
- 新实例affect/people/last_appraisal/jq_exp首次迁移后以store.db为唯一读写来源
- 其余状态用文件锁和原子rename，不能宣称与SQLite形成跨文件事务
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD, INSTANCE
import fcntl, hashlib, json, os, tempfile, time
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps

# 运行态根目录：生产默认 mud/；测试/CI 用 AQI_RUNTIME 指到临时目录。
# 参考 pytest 的 tmp_path / Django 的 test DB：测试绝不写生产运行态。
BASE = os.environ.get("AQI_RUNTIME") or (MUD + "")
FILES = {
    "world": "world.json",
    "state": "state.json",
    "map": "map.json",
    "affect": "affect.json",
    "people": "people.json",
    "group_memory": "group_memory.json",
    "group_style": "group_style.json",
    "containers": "containers.json",
    "inner": "inner.json",
    "selfstate": "selfstate.json",
    "workspace": "workspace.json",
    "tasks": "tasks.json",
    "qq_policy": "qq_policy.json",
    "qq_sent": "qq_sent.json",
    "qq_ambient": "qq_ambient.json",
    "qq_activity": "qq_activity.json",
    "qq_last_reply": "qq_last_reply.json",
    "qq_last_msg": "qq_last_msg.json",
    "qq_mind": "qq_mind.json",
    "qq_mind_seen": "qq_mind_seen.json",
    "qq_mind_her_seen": "qq_mind_her_seen.json",
    "appraisal_flag": "appraisal_flag.json",
    "automations": "automations.json",
    "memory_index": "memory_index.json",
    "room_visits": "room_visits.json",
    "sip_gain": "sip_gain.json",
    "food_gain": "food_gain.json",
    "proactive": "proactive.json",

}

# 新实例：这些状态与事件消费标记属于同一SQLite事务。其他状态暂仍走文件。
DB_STATES = frozenset(("affect", "people", "last_appraisal", "jq_exp"))
TASK_COMPLETION = "mud.quest_completion.v1"
_STATE_TX = ContextVar("aqi_state_transaction", default=None)


class ProjectionConflict(RuntimeError):
    pass


class PendingProjection(RuntimeError):
    pass


def database_states():
    return bool(INSTANCE)


def _state_name(name):
    canonical = str(name).removesuffix(".json")
    return canonical if database_states() and canonical in DB_STATES else None


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def _db():
    from aqi.core import store
    c = store._conn()
    try:
        c.execute("PRAGMA foreign_keys=ON")
        c.execute("CREATE TABLE IF NOT EXISTS runtime_state (name TEXT PRIMARY KEY, value TEXT NOT NULL)")
        c.execute("""CREATE TABLE IF NOT EXISTS state_projections (
            id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT NOT NULL UNIQUE,
            consumer TEXT NOT NULL, sources TEXT NOT NULL, payload TEXT NOT NULL,
            created REAL NOT NULL, applied INTEGER NOT NULL DEFAULT 0 CHECK(applied IN (0,1)))""")
        c.execute("""CREATE TABLE IF NOT EXISTS state_projection_sources (
            consumer TEXT NOT NULL, source_id INTEGER NOT NULL REFERENCES docs(id),
            projection_id INTEGER NOT NULL REFERENCES state_projections(id),
            PRIMARY KEY(consumer, source_id))""")
        return c
    except BaseException:
        c.close()
        raise


def state_time(fallback):
    ctx = _STATE_TX.get()
    return ctx["at"] if ctx is not None else fallback


def projection_connection():
    """只向投影内的记忆门面提供当前事务，禁止另开写事务。"""
    ctx = _STATE_TX.get()
    if not ctx or not ctx.get("projection"):
        raise RuntimeError("no active projection transaction")
    return ctx["conn"]


@contextmanager
def state_transaction(read_only=False):
    if not database_states() or _STATE_TX.get() is not None:
        yield
        return
    c = _db()
    token = None
    try:
        c.execute("BEGIN IMMEDIATE")
        if not read_only and c.execute("SELECT 1 FROM state_projections WHERE applied=0 LIMIT 1").fetchone():
            raise PendingProjection("recover pending state projections before new writes")
        token = _STATE_TX.set({"conn": c, "at": time.time(), "projection": False,
                               "read_only": read_only})
        yield
        c.commit()
    except BaseException:
        c.rollback()
        raise
    finally:
        if token is not None:
            _STATE_TX.reset(token)
        c.close()


def atomic_state(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        with state_transaction():
            return fn(*args, **kwargs)
    return wrapped


def _state_load(name, default):
    c = _STATE_TX.get()["conn"]
    row = c.execute("SELECT value FROM runtime_state WHERE name=?", (name,)).fetchone()
    if row:
        value = json.loads(row[0])
    else:
        # 只在首次迁移读取旧文件；损坏JSON必须报错，不能重置情绪/关系。
        value = _file_load(name, default, strict=True)
        if not isinstance(value, dict):
            raise ValueError("invalid runtime state: " + name)
        c.execute("INSERT INTO runtime_state(name,value) VALUES(?,?)", (name, _json(value)))
    if not isinstance(value, dict):
        raise ValueError("invalid runtime state: " + name)
    return value


def _state_save(name, obj):
    if not isinstance(obj, dict):
        raise ValueError("state must be an object: " + name)
    ctx = _STATE_TX.get()
    if ctx.get("read_only"):
        raise RuntimeError("mutation in read-only state transaction")
    ctx["conn"].execute("INSERT INTO runtime_state(name,value) VALUES(?,?) "
                         "ON CONFLICT(name) DO UPDATE SET value=excluded.value", (name, _json(obj)))


def _projection_key(consumer, sources):
    if not isinstance(consumer, str) or not consumer or len(consumer) > 100:
        raise ValueError("invalid projection consumer")
    ids = list(sources)
    if not ids or any(type(i) is not int or i <= 0 for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("projection requires distinct source document ids")
    ids.sort()
    return hashlib.sha256(_json([consumer, ids]).encode()).hexdigest(), ids


def find_projection(consumer, sources, conn=None):
    key, _ = _projection_key(consumer, sources)
    c = _db() if conn is None else conn
    try:
        row = c.execute("SELECT id FROM state_projections WHERE key=?", (key,)).fetchone()
        return row[0] if row else None
    finally:
        if conn is None:
            c.close()


def projection_bundle(sources, conn):
    """同一来源组首次登记的消费者名单；旧无名单队列保持兼容。"""
    _, ids = _projection_key("bundle", sources)
    rows = conn.execute("SELECT payload FROM state_projections WHERE sources=? ORDER BY id",
                        (_json(ids),)).fetchall()
    bundles = []
    for row in rows:
        payload = json.loads(row[0])
        if "bundle" in payload:
            bundle = payload["bundle"]
            if (not isinstance(bundle, list) or not bundle
                    or any(not isinstance(name, str) or not name for name in bundle)
                    or len(set(bundle)) != len(bundle)):
                raise ProjectionConflict("invalid consumer bundle")
            bundles.append(bundle)
    if not bundles:
        return None
    if any(b != bundles[0] for b in bundles):
        raise ProjectionConflict("source group has conflicting consumer bundles")
    return bundles[0]


def enqueue_projection(consumer, sources, payload, conn=None, created=None):
    """先存待应用变化；指定任务消费者可引用任务回执，其余仍限动作来源。"""
    if not database_states() or _STATE_TX.get() is not None:
        raise RuntimeError("projection enqueue requires a new-instance boundary")
    key, ids = _projection_key(consumer, sources)
    encoded = _json(payload)
    at = time.time() if created is None else float(created)
    _json(at)  # 非有限时间不能进入恢复队列。
    own = conn is None
    if not own and not conn.in_transaction:
        raise RuntimeError("projection requires an active shared transaction")
    c = _db() if own else conn
    try:
        if own:
            c.execute("BEGIN IMMEDIATE")
        previous = c.execute("SELECT id,payload FROM state_projections WHERE key=?", (key,)).fetchone()
        if previous:
            if previous[1] != encoded:
                raise ProjectionConflict("projection payload differs from persisted version")
            if own:
                c.commit()
            return previous[0]
        for i in ids:
            row = c.execute("SELECT ns,kind,world,event_id,source,meta FROM docs WHERE id=?", (i,)).fetchone()
            if consumer == TASK_COMPLETION:
                valid = (len(ids) == 1 and row and row[:3] == ("events", "receipt", "mud")
                         and row[3] and row[4] == "mud.task_query"
                         and json.loads(row[5]).get("evidence_kind") == "task_query_receipt")
            else:
                valid = row and row[:3] == ("events", "action", "mud") and row[3]
            if not valid:
                raise ValueError("projection source does not match consumer")
            if c.execute("SELECT 1 FROM state_projection_sources WHERE consumer=? AND source_id=?",
                         (consumer, i)).fetchone():
                raise ProjectionConflict("source already assigned to another projection group")
        cur = c.execute("INSERT INTO state_projections(key,consumer,sources,payload,created) VALUES(?,?,?,?,?)",
                        (key, consumer, _json(ids), encoded, at))
        projection_id = cur.lastrowid
        c.executemany("INSERT INTO state_projection_sources VALUES(?,?,?)",
                      [(consumer, i, projection_id) for i in ids])
        if own:
            c.commit()
        return projection_id
    except BaseException:
        if own:
            c.rollback()
        raise
    finally:
        if own:
            c.close()


def pending_projections():
    c = _db()
    try:
        return [r[0] for r in c.execute("SELECT id FROM state_projections WHERE applied=0 ORDER BY id")]
    finally:
        c.close()


def apply_projection(projection_id, apply):
    """状态变化与applied标记同事务；回放回调只能访问选定状态。"""
    if not database_states() or _STATE_TX.get() is not None:
        raise RuntimeError("invalid projection boundary")
    c = _db()
    token = None
    try:
        c.execute("BEGIN IMMEDIATE")
        row = c.execute("SELECT payload,created,applied FROM state_projections WHERE id=?",
                        (projection_id,)).fetchone()
        if not row:
            raise ValueError("unknown projection")
        if row[2]:
            c.commit()
            return False
        first = c.execute("SELECT MIN(id) FROM state_projections WHERE applied=0").fetchone()[0]
        if projection_id != first:
            raise PendingProjection("projections must be applied in persisted order")
        token = _STATE_TX.set({"conn": c, "at": row[1], "projection": True, "read_only": False})
        apply(json.loads(row[0]))
        c.execute("UPDATE state_projections SET applied=1 WHERE id=?", (projection_id,))
        c.commit()
        return True
    except BaseException:
        c.rollback()
        raise
    finally:
        if token is not None:
            _STATE_TX.reset(token)
        c.close()

def path(name):
    return os.path.join(BASE, FILES.get(name, name if name.endswith(".json") else name + ".json"))

def load(name, default=None, strict=False):
    state = _state_name(name)
    if state:
        with state_transaction(read_only=True):
            return _state_load(state, default if default is not None else {})
    if (_STATE_TX.get() or {}).get("projection"):
        raise ValueError("projection cannot read unrelated runtime file: " + str(name))
    return _file_load(name, default, strict)


def _file_load(name, default=None, strict=False):
    try:
        with open(path(name), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default if default is not None else {}
    except Exception:
        if strict:
            raise
        return default if default is not None else {}

def _write_unlocked(p, obj):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p), prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)
    directory = os.open(os.path.dirname(p), os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)

def save(name, obj):
    state = _state_name(name)
    if state:
        with state_transaction():
            # 首写也先校验/迁移旧值，拒绝覆盖损坏存档。
            _state_load(state, {})
            _state_save(state, obj)
            return True
    if (_STATE_TX.get() or {}).get("projection"):
        raise ValueError("projection cannot write unrelated runtime file: " + str(name))
    p = path(name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    lock = open(p + ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        _write_unlocked(p, obj)
        return True
    finally:
        try: fcntl.flock(lock, fcntl.LOCK_UN)
        except Exception: pass
        lock.close()

def update(name, fn, default=None):
    """读-改-写在同一把文件锁内完成；避免两个写者互相覆盖。"""
    state = _state_name(name)
    if state:
        with state_transaction():
            obj = _state_load(state, default if default is not None else {})
            out = fn(obj)
            out = out if out is not None else obj
            _state_save(state, out)
            return out
    if (_STATE_TX.get() or {}).get("projection"):
        raise ValueError("projection cannot update unrelated runtime file: " + str(name))
    p = path(name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    lock = open(p + ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        obj = load(name, default if default is not None else {})
        out = fn(obj)
        out = out if out is not None else obj
        _write_unlocked(p, out)
        return out
    finally:
        try: fcntl.flock(lock, fcntl.LOCK_UN)
        except Exception: pass
        lock.close()

if __name__ == "__main__":
    print("world 键数:", len(load("world", {})))
