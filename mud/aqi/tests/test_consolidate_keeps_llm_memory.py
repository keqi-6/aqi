"""夜间巩固不能按 importance 阈值把 LLM 判断过的记忆也删掉。

真实现场：consolidate.py:35-37 删除 >48h 且 importance<=0.4 的事件；
memory_judge 写出的记忆 importance 常是 0.3-0.4，会被整批清掉。
程序流水可以过期，LLM 记住的事不该由程序阈值决定。
"""
import os, sys, tempfile, time
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-cons-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-cons-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-isolated-"), "store.db")
from aqi.memory import consolidate


def test_llm_memory_survives_expiry():
    old = time.time() - 72 * 3600
    i_llm = S.put("events", "未明谷的溪水能装满葫芦", kind="lesson",
                  source="llm.judge", importance=0.3, ts=old)
    i_raw = S.put("events", "在酒铺：look paizi 结果未知", kind="action",
                  source="look paizi", importance=0.3, ts=old)
    consolidate.main()
    c = S._conn()
    st = dict(c.execute("SELECT id,status FROM docs WHERE id IN (?,?)", (i_llm, i_raw)).fetchall())
    c.close()
    assert st[i_llm] == "active", "LLM 记住的事不该被程序阈值删掉"
    assert st[i_raw] == "invalid", "程序流水可以过期"


if __name__ == "__main__":
    test_llm_memory_survives_expiry()
    print("consolidate llm memory tests ok")
