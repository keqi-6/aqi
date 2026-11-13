"""MEM3：跨源召回带 provenance，ContextPack 有预算。"""
import os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S


def _with_db(fn):
    old = S.DB
    fd, p = tempfile.mkstemp(prefix="aqi-mem3-", suffix=".db")
    os.close(fd); S.DB = p
    try: return fn()
    finally:
        S.DB = old
        try: os.unlink(p)
        except OSError: pass


def test_recall_facts_events_self_with_provenance():
    from aqi.memory import facade as M
    def go():
        M.remember_fact("西门有水井", world="mud", source="observed", subject="西门", predicate="has_water")
        M.remember_event("在酒铺买酒", world="mud", source="cli:buy")
        M.remember_self("我怕黑", source="reflection")
        rows = M.recall("水井", world="mud", k=9)
        assert any(r["ns"] == "facts" for r in rows), rows
        f = [r for r in rows if r["ns"] == "facts"][0]
        assert f["why"] and "age_days" in f and f["source"] == "observed"
    _with_db(go)


def test_context_pack_budget_and_sources():
    from aqi.memory import facade as M
    def go():
        M.remember_fact("西门有水井", world="mud", source="observed", subject="西门", predicate="has_water")
        M.remember_event("在酒铺买酒", world="mud", source="cli:buy")
        M.remember_self("我怕黑", source="reflection")
        pack = M.context_pack("水井", world="mud", k=9, budget_chars=18)
        assert pack["chars"] <= 18, pack
        assert pack["items"], pack
        assert all("why" in it and it["ns"] for it in pack["items"])
        assert pack["sources"], pack
    _with_db(go)


if __name__ == "__main__":
    test_recall_facts_events_self_with_provenance()
    test_context_pack_budget_and_sources()
    print("context pack tests ok")
