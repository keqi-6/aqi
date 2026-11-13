"""narrative 进 store（ns=self）：章节/价值/故事都走 docs。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-nar2-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-nar2-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-nar2-db-"), "store.db")
from aqi.mind import narrative


def test_update_writes_chapter_and_values_to_store():
    narrative.update("在集镇找水", traits=["渴了先找水"], values=["好奇", "自立"])
    d = narrative.load()
    assert any(c["title"] == "在集镇找水" for c in d["chapters"])
    assert "好奇" in d["values"]
    c = S._conn()
    n = c.execute("SELECT count(*) FROM docs WHERE ns='self' AND kind='chapter'").fetchone()[0]
    v = c.execute("SELECT count(*) FROM docs WHERE ns='self' AND kind='value'").fetchone()[0]
    c.close()
    assert n >= 1 and v >= 2


def test_self_story_from_recent_chapters():
    narrative.update("第二章", values=[])
    d = narrative.load()
    assert "第二章" in d["self_story"]


def test_brief_contains_story_and_values():
    b = narrative.brief()
    assert "第二章" in b or "看重" in b


if __name__ == "__main__":
    test_update_writes_chapter_and_values_to_store()
    test_self_story_from_recent_chapters()
    test_brief_contains_story_and_values()
    print("narrative store tests ok")
