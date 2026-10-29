"""地点经验走 store 记忆层：learn/known/forget/denied 都在 docs 表。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-pl-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-pl-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-pl-db-"), "store.db")
import importlib
from aqi.world import places_store as P


def test_learn_writes_fact_and_reads_back():
    P.learn("water", "未明谷", source="confirmed", conf=1.0,
            evidence="你将葫芦装满清水", extra={"how": "fill", "what": "溪水"})
    assert P.known("water") == "未明谷"
    m = P.info("water", "未明谷")
    assert m["how"] == "fill" and "装满清水" in m["evidence"]
    rows = [r for r in S.query("facts", "未明谷", k=5)]
    assert any("能装水" in r["text"] for r in rows), rows


def test_confirmed_beats_suspect():
    P.learn("water", "A房", source="suspect", conf=0.9, extra={"how": "buy_drink"})
    P.learn("water", "B房", source="confirmed", conf=0.9, extra={"how": "fill"})
    assert P.known("water") == "B房"
    assert "A房" in P.known("water", last=False)


def test_forget_and_denied():
    P.learn("water", "C房", source="suspect", conf=0.9, extra={"how": "buy_drink"})
    P.mark_denied("water", "C房", "fill: 没有地方可以装水")
    assert P.denied("water", "C房")
    assert "C房" not in (P.load().get("water") or [])
    P.learn("water", "D房", source="observed")
    P.forget("water", "D房")
    assert "D房" not in (P.load().get("water") or [])


if __name__ == "__main__":
    test_learn_writes_fact_and_reads_back()
    test_confirmed_beats_suspect()
    test_forget_and_denied()
    print("places store tests ok")
