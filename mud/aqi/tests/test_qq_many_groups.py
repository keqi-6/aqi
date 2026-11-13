"""P2：100 个群 key 独立限流，不串扰；private 独立。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-100g-"))
from aqi.social import qq_policy as P
from aqi.core import runtime


def test_100_groups_are_isolated():
    old_load, old_save = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        keys = [f"g{i}" for i in range(100)]
        for k in keys:
            assert P.allow(k, proactive=False)[0], k
            P.record(k)
        for k in keys:
            assert P.allow(k, proactive=False)[0] is False, k
        # 只锁自己：新 key 仍可发
        assert P.allow("g-new", proactive=False)[0] is True
        # private 不占群 key
        pk = P.chat_key("", "u1")
        assert P.allow(pk, proactive=False)[0] is True
    finally:
        runtime.load, runtime.save = old_load, old_save


if __name__ == "__main__":
    test_100_groups_are_isolated()
    print("100 groups tests ok")
