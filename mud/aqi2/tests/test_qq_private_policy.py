"""QQ-PRIV：private/group key 独立限流，不碰真机。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-qqpriv-"))
from aqi.social import qq_policy as P
from aqi.core import runtime


def _with_runtime(fn):
    old_load, old_save = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        return fn(mem)
    finally:
        runtime.load, runtime.save = old_load, old_save


def test_chat_key_shape():
    assert P.chat_key("G", "u1") == "G"
    assert P.chat_key("", "u1") == "private:u1"


def test_private_and_group_limits_are_independent():
    def go(mem):
        pk, gk = P.chat_key("", "u1"), P.chat_key("G", "u1")
        assert P.allow(pk, proactive=False)[0]
        P.record(pk)
        P.record(pk)
        # 用户主动私聊不应被群组限流挡住（ADR 2026-10-29）
        assert P.allow(pk, proactive=False)[0] is True
        for _ in range(3):
            P.record(gk)
        assert P.allow(gk, proactive=False)[0] is False
    _with_runtime(go)


if __name__ == "__main__":
    test_chat_key_shape()
    test_private_and_group_limits_are_independent()
    print("qq private policy tests ok")
