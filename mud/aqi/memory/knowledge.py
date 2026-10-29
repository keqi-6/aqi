"""知识层（统一存储的适配器）：对外 API 不变，底层写进 core.store 的 facts。"""
import time
from aqi.core import store as S
from aqi.memory import facade

def _supersede(topic, text):
    """同一话题的新事实，旧的就失效（Mem0 式覆盖）。"""
    try:
        c = S._conn()
        c.execute("UPDATE docs SET status='invalid', updated=? WHERE ns='facts' AND kind=? AND text<>? AND status='active'",
                  (time.time(), topic, text))
        c.commit(); c.close()
    except Exception:
        pass

def add(topic, text, source="推断", conf=None):
    conf = conf if conf is not None else (0.85 if any(k in str(source) for k in ("源码","实测","pkuxkx","xkx","观察")) else 0.5)
    _supersede(str(topic)[:40], text)
    i = facade.remember_fact(text, world="mud", source=source, subject=str(topic)[:40],
                             predicate="topic", kind=str(topic)[:40],
                             conf=conf, importance=0.6)
    return {"id": i, "topic": topic, "text": text, "conf": conf} if i else None

def search(query, k=3, min_conf=0.25, world="mud"):
    return S.query("facts", query, k=k, min_conf=min_conf, world=world)

def _load():
    """兼容旧调用：返回全量（含 kind→topic 映射）。"""
    import sqlite3
    c = sqlite3.connect(S.DB)
    rows = c.execute("SELECT id,kind,text,conf,status,source FROM docs WHERE ns='facts'").fetchall()
    c.close()
    return [{"id": r[0], "topic": r[1], "text": r[2], "conf": r[3], "status": r[4], "source": r[5]} for r in rows]

def _save(items):
    pass  # 统一存储自己持久化

def confirm(keyword):
    import sqlite3
    c = sqlite3.connect(S.DB); n = 0
    for (i,) in c.execute("SELECT id FROM docs WHERE ns='facts' AND text LIKE ?", (f"%{keyword}%",)):
        c.execute("UPDATE docs SET conf=min(1.0,conf+0.1), updated=? WHERE id=?", (time.time(), i)); n += 1
    c.commit(); c.close(); return n

def contradict(keyword, evidence=""):
    import sqlite3
    c = sqlite3.connect(S.DB); n = 0
    for (i,) in c.execute("SELECT id FROM docs WHERE ns='facts' AND status='active' AND text LIKE ?", (f"%{keyword}%",)):
        c.execute("UPDATE docs SET conf=max(0.0,conf-0.25), status=CASE WHEN conf-0.25<0.3 THEN 'suspect' ELSE status END WHERE id=?", (i,))
        n += 1
    c.commit(); c.close(); return n

def invalidate(fact_id, reason="", new_text=None, source="实测"):
    S.invalidate(int(fact_id), reason)
    if new_text:
        i = facade.put("facts", new_text, kind="修正", source=source, conf=0.85)
        if i:
            import sqlite3
            c = sqlite3.connect(S.DB); c.execute("UPDATE docs SET supersedes=? WHERE id=?", (int(fact_id), i)); c.commit(); c.close()
        return i
    return True


