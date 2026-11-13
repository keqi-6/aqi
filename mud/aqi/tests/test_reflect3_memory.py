"""P0-4：自由叙事不能写成 self 的 state 事实。

来源：用户 10-30 12:03「太多错误记忆」；12:16 清理后 12:50 又写入
      「我在酒铺里把葫芦灌满」，但 raw 104314 明确酒铺 fill 失败。
边界：reflect3 负责 traits/focal/mood（自我模型）；事件事实由 judge/events 写。
参考：generative_agents@fe05a71 associative_memory.py:13-32,199-240
      （thought / event / chat 分开，反思不能当 event）。
"""
import os
import sqlite3
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r3-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r3-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-r3-db-"), "store.db")


def test_reflect3_does_not_persist_recent_as_state():
    import reflect3
    state = {"recent": "我在酒铺里把葫芦灌满，又啃了鸡腿。",
             "traits": ["渴了先找水"], "focal": ["找水"]}
    d = {"self_facts": [{"text": "渴了会先找水", "importance": 0.7}],
         "focal": ["找水"]}
    reflect3._persist_self(d, state)
    c = sqlite3.connect(S.DB)
    rows = c.execute("select kind,text from docs where ns='self'").fetchall()
    c.close()
    assert all(k != "state" for k, _ in rows), rows
    assert not any("葫芦灌满" in t for _, t in rows), rows
    assert any(k == "trait" and "先找水" in t for k, t in rows), rows


if __name__ == "__main__":
    test_reflect3_does_not_persist_recent_as_state()
    print("reflect3 memory tests ok")
