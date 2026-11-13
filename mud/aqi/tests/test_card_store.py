"""card 进 store（ns=self）：人格条目走 docs，带 5 秒缓存。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-card2-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-card2-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-card2-db-"), "store.db")
from aqi.mind import card


def test_set_traits_writes_and_reads_back():
    card.set_traits(["渴了先找水", "问路一次问全"])
    assert card.load()["grown"]["traits"] == ["渴了先找水", "问路一次问全"]
    c = S._conn()
    n = c.execute("SELECT count(*) FROM docs WHERE ns='self' AND kind='card_traits' AND status='active'").fetchone()[0]
    c.close()
    assert n == 2


def test_add_and_cap():
    for i in range(10):
        card.add("habits", f"习惯{i}")
    assert len(card.load()["grown"]["habits"]) == 8


def test_core_and_chapter_roundtrip():
    d = card.load()
    d["chapter"] = "找水这一章"
    card.save(d)
    assert card.load()["chapter"] == "找水这一章"
    assert card.load()["core"]["name"] == "阿栖"


if __name__ == "__main__":
    test_set_traits_writes_and_reads_back()
    test_add_and_cap()
    test_core_and_chapter_roundtrip()
    print("card store tests ok")
