"""COM1：QQ 承诺带来源；MUD 履约回写本地事件/记忆；不碰真机。"""
import os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import commitments as C
from aqi.core import runtime, store as S
import bus


def _with_env(fn):
    old_load, old_save, old_push = runtime.load, runtime.save, bus.push
    old_db = S.DB
    fd, db = tempfile.mkstemp(prefix="aqi-com1-", suffix=".db"); os.close(fd)
    mem = {}; calls = []
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    bus.push = lambda *a, **k: calls.append((a, k))
    S.DB = db
    try:
        return fn(mem, calls)
    finally:
        runtime.load, runtime.save, bus.push = old_load, old_save, old_push
        S.DB = old_db
        try: os.unlink(db)
        except OSError: pass


def test_add_stores_source_meta():
    def go(mem, calls):
        c = C.add("明天去客栈睡一觉", to="柯祁", source="qq", meta={
            "group_id": "G", "visibility": "public", "refs": ["e1"]})
        assert c["meta"]["group_id"] == "G"
        assert c["meta"]["visibility"] == "public"
        assert c["meta"]["refs"] == ["e1"]
    _with_env(go)


def test_close_writes_back_bus_and_memory():
    def go(mem, calls):
        c = C.add("明天去客栈睡一觉", source="qq", meta={
            "group_id": "G", "visibility": "public", "refs": ["e1"]})
        C.close(c["id"], "MUD: sleep at 客栈", source="mud")
        assert C.load()[0]["status"] == "done"
        assert calls, "close 没有回写 bus"
        a, k = calls[-1]
        assert a[1] == "commitment_done", a
        assert k.get("commitment_id") == c["id"]
        assert k.get("visibility") == "public"
        rows = S.recent("events", n=3)
        assert any("兑现" in r["text"] for r in rows), rows
    _with_env(go)


def test_private_writeback_stays_private():
    def go(mem, calls):
        c = C.add("私聊里答应的事", source="qq", meta={
            "visibility": "private", "refs": ["p1"]})
        C.close(c["id"], "MUD done", source="qq")
        assert calls and calls[-1][1].get("visibility") == "private"
        rows = S.recent("events", n=3)
        assert rows and (rows[0]["source"] == "commitment")
    _with_env(go)


def test_old_commitment_without_meta_does_not_writeback():
    def go(mem, calls):
        c = C.add("旧的承诺内容", source="qq")
        C.close(c["id"], "done")
        assert calls == [], calls
    _with_env(go)


if __name__ == "__main__":
    test_add_stores_source_meta()
    test_close_writes_back_bus_and_memory()
    test_private_writeback_stays_private()
    test_old_commitment_without_meta_does_not_writeback()
    print("commitment bridge tests ok")
