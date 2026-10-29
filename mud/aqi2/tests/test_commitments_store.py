"""承诺 = intentions(kind=promise) 的视图：单一目标系统。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-cm-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-cm-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-cm-db-"), "store.db")
from aqi.social import commitments as C
from aqi.mind import intentions as I


def test_add_creates_promise_intention():
    c = C.add("回头帮你看看镇上的客栈", to="柯祁", when="今晚")
    assert c and c["status"] == "open"
    rows = [i for i in I.all() if i.get("kind") == "promise"]
    assert len(rows) == 1 and rows[0]["goal"].startswith("答应：")
    assert C.open_items()[0]["what"] == "回头帮你看看镇上的客栈"


def test_close_updates_intention():
    c = C.add("去看看桥头", to="柯祁")
    C.close(c["id"], "去了", source="mud")
    rows = [i for i in I.all() if i.get("kind") == "promise"]
    row = next(i for i in rows if (i.get("promise") or {}).get("what") == "去看看桥头")
    assert row["status"] == "done"
    assert all(x["what"] != "去看看桥头" for x in C.open_items())


def test_no_separate_json_store():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "aqi", "social", "commitments.py")
    src = open(p, encoding="utf-8").read()
    assert "runtime.load(KEY" not in src and 'runtime.save(KEY' not in src


if __name__ == "__main__":
    test_add_creates_promise_intention()
    test_close_updates_intention()
    test_no_separate_json_store()
    print("commitments store tests ok")
