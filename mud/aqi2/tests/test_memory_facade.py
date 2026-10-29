"""MEM1：单库记忆门面；world/source/provenance/冲突。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S


def _with_db(fn):
    old = S.DB
    fd, p = tempfile.mkstemp(prefix="aqi-mem-", suffix=".db")
    os.close(fd)
    S.DB = p
    try:
        return fn()
    finally:
        S.DB = old
        try: os.unlink(p)
        except OSError: pass


def test_event_and_fact_provenance():
    from aqi.memory import facade as M
    def go():
        e = M.remember_event("在尚武堂喝水", world="mud", source="cli:drink",
                             refs=["evt1"], importance=0.7)
        f = M.remember_fact("尚武堂有水源", world="mud", source="observed",
                            subject="尚武堂", predicate="has_water", object="true", conf=0.8)
        assert e and f
        g = S.get(e)
        assert g["world"] == "mud" and g["source"] == "cli:drink"
        assert g["meta"]["refs"] == ["evt1"]
        gf = S.get(f)
        assert gf["meta"]["subject"] == "尚武堂"
    _with_db(go)


def test_recall_filters_world():
    from aqi.memory import facade as M
    def go():
        M.remember_fact("尚武堂有水源", world="mud", subject="尚武堂", predicate="has_water")
        M.remember_fact("群里说水源在河边", world="qq", subject="群", predicate="chat")
        mud = M.recall("水源", world="mud", k=5)
        qq = M.recall("水源", world="qq", k=5)
        assert all(x["world"] == "mud" for x in mud), mud
        assert all(x["world"] == "qq" for x in qq), qq
    _with_db(go)


def test_conflict_marks_old_suspect():
    from aqi.memory import facade as M
    def go():
        a = M.remember_fact("药铺金创药五十文", world="mud", subject="药铺", predicate="price:金创药",
                            object="五十文", source="list")
        b = M.remember_fact("药铺金创药四十文", world="mud", subject="药铺", predicate="price:金创药",
                            object="四十文", source="buy")
        assert a != b
        assert S.get(a)["status"] == "suspect", S.get(a)
        assert S.get(b)["status"] == "active"
    _with_db(go)


def test_forget_invalidates():
    from aqi.memory import facade as M
    def go():
        i = M.remember_event("旧事", world="mud")
        M.forget(i, "她确认记错了")
        assert S.get(i)["status"] == "invalid"
    _with_db(go)


def test_recent_mixed_timestamp_types():
    """老库 updated 是字符串、新写入是 float；新事件不能被文字时间藏住。"""
    def go():
        c = S._conn()
        c.execute("INSERT INTO docs(ns,kind,text,meta,source,conf,importance,created,updated,access,status,world) "
                  "VALUES('events','event','老事件','{}','',0.5,0.5,1.0,?,'[]','active','mud')",
                  ("2026-10-27 16:20:23.0",))
        c.commit(); c.close()
        new = S.put("events", "新事件", kind="event", world="mud")
        r = S.recent("events", n=1)
        assert r and r[0]["id"] == new, r
    _with_db(go)


def test_no_direct_put_outside_store_or_facade():
    root = os.path.join(os.path.dirname(__file__), "..", "..")
    bad = []
    for dp, _, fs in os.walk(os.path.join(root, "aqi")):
        if "/tests" in dp or "__pycache__" in dp:
            continue
        for f in fs:
            if not f.endswith(".py"):
                continue
            p = os.path.join(dp, f)
            if p.endswith(("/core/store.py", "/memory/facade.py")):
                continue
            if "S.put(" in open(p, encoding="utf-8").read():
                bad.append(os.path.relpath(p, root))
    assert not bad, bad


def test_facade_has_generic_put():
    from aqi.memory import facade
    assert callable(getattr(facade, "put", None))


def test_scope_private_cannot_enter_mud():
    from aqi.memory import facade as M
    def go():
        try:
            M.remember_event("私聊内容", world="mud", meta={"visibility": "private"})
        except ValueError:
            pass
        else:
            raise AssertionError("private 写进 mud 没被拒")
        e = M.remember_event("私聊内容", world="qq", meta={"visibility": "private"})
        assert e
    _with_db(go)


def test_unknown_ns_rejected():
    from aqi.memory import facade as M
    def go():
        try:
            M.put("bogus", "x")
        except ValueError:
            pass
        else:
            raise AssertionError("未知 ns 没被拒")
    _with_db(go)


def test_knowledge_conflict_has_provenance():
    from aqi.memory import knowledge
    from aqi.core import store as S
    def go():
        knowledge.add("水井", "井里有水", source="test")
        knowledge.add("水井", "井里没水", source="test")
        rows = S._conn().execute("select text,status,meta from docs where ns='facts' order by id").fetchall()
        active = [r[0] for r in rows if r[1] == "active"]
        assert active == ["井里没水"], rows
        import json
        meta = json.loads(rows[-1][2])
        assert meta.get("subject") == "水井" and meta.get("predicate") == "topic", meta
    _with_db(go)


def test_facade_invalidate_is_the_delete_path():
    from aqi.memory import facade as M
    from aqi.core import store as S
    def go():
        i = M.remember_event("旧事", world="mud")
        assert M.invalidate(i, "测试") is True
        assert S.get(i)["status"] == "invalid"
    _with_db(go)


def test_adjust_conf_and_touch():
    from aqi.memory import facade as M
    from aqi.core import store as S
    def go():
        i = M.remember_fact("药铺四十文", world="mud", subject="药铺", predicate="price")
        M.adjust_conf(i, -0.25, status_below=0.3)
        g = S.get(i)
        assert abs(float(g["conf"]) - 0.45) < 1e-6, g["conf"]
        assert g["status"] == "active"
    _with_db(go)


if __name__ == "__main__":
    test_no_direct_put_outside_store_or_facade()
    test_facade_has_generic_put()
    test_scope_private_cannot_enter_mud()
    test_unknown_ns_rejected()
    test_knowledge_conflict_has_provenance()
    test_facade_invalidate_is_the_delete_path()
    test_adjust_conf_and_touch()
    print("p4d facade update tests ok")
