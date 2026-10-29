"""belief 并入 store：门面不变，底层走 docs（ns=belief）。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-bel-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-bel-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-bel-db-"), "store.db")
from aqi.mind import belief


def test_observe_accumulates_and_info_decays():
    belief.observe("room", "青石桥头")
    belief.observe("room", "青石桥头")
    i = belief.info("room", "青石桥头")
    assert i["n"] == 2 and i["conf"] > 0
    assert belief.info("room", "没去过")["n"] == 0


def test_landmark_roundtrip():
    belief.note_landmark("酒铺")
    assert belief.landmark() == "酒铺"


def test_load_compat_shape():
    d = belief._load()
    assert "room:青石桥头" in d and d["room:青石桥头"]["n"] == 2


def test_belief_lives_in_store_docs():
    c = S._conn()
    n = c.execute("SELECT count(*) FROM docs WHERE ns='belief'").fetchone()[0]
    c.close()
    assert n >= 2, "belief 必须写进 store 的 docs（单一真相源）"


if __name__ == "__main__":
    test_observe_accumulates_and_info_decays()
    test_landmark_roundtrip()
    test_load_compat_shape()
    test_belief_lives_in_store_docs()
    print("belief store tests ok")
