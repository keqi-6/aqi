"""T8：私聊记忆不得被群上下文召回；public 过滤只排除显式 private。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-t8-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-t8-data-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
from aqi.memory import memories

def _fresh_db():
    S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-t8-db-"), "store.db")
    S.put("events", "私聊：背包里有两个葫芦", meta={"visibility": "private"}, world="qq",
          importance=0.9)
    S.put("events", "群聊：今天天气不错", meta={"visibility": "public"}, world="qq",
          importance=0.9)

def test_public_query_excludes_private():
    _fresh_db()
    pub = S.query("events", "背包 葫芦 天气", k=5, min_conf=0.0, world="qq", visibility="public")
    assert all("私聊" not in r["text"] for r in pub), pub
    all_rows = S.query("events", "背包 葫芦 天气", k=5, min_conf=0.0, world="qq")
    assert any("私聊" in r["text"] for r in all_rows), all_rows

def test_recall_can_exclude_private():
    _fresh_db()
    rows = memories.recall("背包 葫芦", k=5, world="qq", expand=False, allow_private=False)
    assert all("私聊" not in r["text"] for r in rows), rows
    rows2 = memories.recall("背包 葫芦", k=5, world="qq", expand=False, allow_private=True)
    assert any("私聊" in r["text"] for r in rows2), rows2

if __name__ == "__main__":
    test_public_query_excludes_private()
    test_recall_can_exclude_private()
    print("memory visibility tests ok")
