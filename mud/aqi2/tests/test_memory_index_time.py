"""MEM3b：memory_index 兼容老字符串 updated。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-index-"))
from aqi.core import store as S
from aqi.memory import index
from aqi.core import runtime


def test_build_handles_string_and_float_updated():
    old_db, old_load, old_save = S.DB, runtime.load, runtime.save
    fd, p = tempfile.mkstemp(prefix="aqi-index-", suffix=".db"); os.close(fd)
    S.DB = p
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        c = S._conn()
        c.execute("INSERT INTO docs(ns,kind,text,meta,source,conf,importance,created,updated,access,status,world) "
                  "VALUES('facts','f','老事实啊','{}','',0.8,0.8,1.0,?,'[]','active','mud')",
                  ("2026-10-27 16:20:23.0",))
        c.commit(); c.close()
        S.put("facts", "新事实啊", kind="f", importance=0.9, world="mud")
        items = index.build(n=5)
        assert items, "索引为空"
        assert any("事实" in x["desc"] for x in items)
    finally:
        S.DB, runtime.load, runtime.save = old_db, old_load, old_save
        try: os.unlink(p)
        except OSError: pass


if __name__ == "__main__":
    test_build_handles_string_and_float_updated()
    print("memory index time tests ok")
