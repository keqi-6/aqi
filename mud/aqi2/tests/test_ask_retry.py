"""P3-Eb：失败 topic 只允许一次归一化重试。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import npc_ask


def test_retry_once():
    old = npc_ask.load
    try:
        npc_ask.load = lambda: {"You kunyi": {"tried": ["闯荡江湖"], "topics": [], "attempts": {}}}
        assert npc_ask.retryable("You kunyi", "闯荡江湖")
        npc_ask.load = lambda: {"You kunyi": {"tried": ["闯荡江湖"], "topics": [], "attempts": {"闯荡江湖": 1}}}
        assert not npc_ask.retryable("You kunyi", "闯荡江湖")
        npc_ask.load = lambda: {"You kunyi": {"tried": ["闯荡江湖"], "topics": ["闯荡江湖"], "attempts": {}}}
        assert not npc_ask.retryable("You kunyi", "闯荡江湖")
    finally:
        npc_ask.load = old


if __name__ == "__main__":
    test_retry_once()
    print("ask retry tests ok")
