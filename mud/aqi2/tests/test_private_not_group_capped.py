"""P1：用户主动私聊不应被群组限流挡住。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-pvt-"))
from aqi.social import qq_policy as P
from aqi.core import runtime


def test_private_replies_bypass_group_limits():
    old_load, old_save = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        k = P.chat_key("", "u1")
        P.record(k); P.record(k)
        ok, why = P.allow(k, proactive=False)
        assert ok is True, why
        g = P.chat_key("g1", "u1")
        P.record(g); P.record(g)
        ok2, _ = P.allow(g, proactive=False)
        assert ok2 is False, "群聊限流不应被放开"
    finally:
        runtime.load, runtime.save = old_load, old_save


if __name__ == "__main__":
    test_private_replies_bypass_group_limits()
    print("private policy tests ok")
