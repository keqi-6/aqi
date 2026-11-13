"""夜间卫生的衰减也不能按阈值清掉 LLM 判断过的记忆。"""
import os, sys, tempfile, time
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-hyg-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-hyg-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-isolated-"), "store.db")
from aqi.memory import hygiene


def test_llm_memory_survives_decay():
    old = time.time() - 400 * 86400
    i_llm = S.put("events", "未明谷的溪水能装满葫芦（llm）", kind="lesson",
                  source="llm.judge", importance=0.3, ts=old)
    i_raw = S.put("events", "在酒铺：look paizi 结果未知", kind="action",
                  source="look paizi", importance=0.3, ts=old)
    hygiene.run(dry_run=False)
    c = S._conn()
    st = dict(c.execute("SELECT id,status FROM docs WHERE id IN (?,?)", (i_llm, i_raw)).fetchall())
    c.close()
    assert st[i_llm] == "active", "LLM 记忆不该被程序衰减清掉"
    assert st[i_raw] == "invalid"


if __name__ == "__main__":
    test_llm_memory_survives_decay()
    print("hygiene llm memory tests ok")
