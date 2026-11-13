"""M3-2：`recent()` 的「最近」必须按事件时间，不能被 touch() 的召回时间改写。

来源：用户 10-28 01:17「不止写没人读、读没人写，更要搞明白每行代码的作用」；
现场：S.recent('events',world='mud') 首位是 created 10-28 02:58，10-30 00:34 的反而在后。
参考：generative_agents@fe05a71 retrieve.py:132-152（recency = 节点时间顺序）；
      prometheus/client_python@ff9a2d3 metrics.py（读取不改变已记录的事实顺序）。
"""
import os
import sys
import tempfile
import time

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-recent-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-recent-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S


def test_recent_ignores_recall_touch():
    now = time.time()
    old = S.put("events", "旧事：一小时前在酒铺喝过水", kind="event", world="mud", ts=now - 3600)
    new = S.put("events", "新事：刚才买到了钢剑", kind="event", world="mud", ts=now - 60)
    # 模拟「旧事被反复召回」：touch 会改 updated
    S.touch(old)
    rows = S.recent("events", n=50, world="mud")
    ids = [r["id"] for r in rows]
    assert ids.index(new) < ids.index(old), ids


def test_recent_still_newest_first_without_touch():
    now = time.time()
    a = S.put("events", "更早的一条（排序用）", kind="event", world="mud", ts=now - 7200)
    b = S.put("events", "更晚的一条（排序用）", kind="event", world="mud", ts=now - 10)
    rows = S.recent("events", n=50, world="mud")
    ids = [r["id"] for r in rows]
    assert ids.index(b) < ids.index(a), ids


if __name__ == "__main__":
    test_recent_ignores_recall_touch()
    test_recent_still_newest_first_without_touch()
    print("recent order tests ok")
