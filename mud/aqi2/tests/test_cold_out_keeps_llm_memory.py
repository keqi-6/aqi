"""降冷也不能把 LLM 判断过的记忆降权。"""
import os, sys, tempfile, time
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-cold-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-cold-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-isolated-"), "store.db")
from aqi.memory import memory_os


def test_cold_out_skips_llm_memory():
    old = time.time() - 40 * 86400
    i_llm = S.put("events", "酒铺可以买酒喝补水", kind="lesson",
                  source="llm.judge", importance=0.4, ts=old)
    i_raw = S.put("events", "在酒铺：look paizi 结果未知", kind="action",
                  source="look paizi", importance=0.4, ts=old)
    memory_os.cold_out(days=14, dry=False)
    c = S._conn()
    imp = dict(c.execute("SELECT id,importance FROM docs WHERE id IN (?,?)", (i_llm, i_raw)).fetchall())
    c.close()
    assert imp[i_llm] == 0.4, "LLM 记忆不该被降冷"
    assert imp[i_raw] == 0.1, "程序流水可以降冷"


if __name__ == "__main__":
    test_cold_out_skips_llm_memory()
    print("cold_out llm memory tests ok")
