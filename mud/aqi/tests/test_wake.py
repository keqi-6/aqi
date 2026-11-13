"""事件唤醒：flag 消费与 5 分钟节流。"""
import os, sys, tempfile
os.environ["AQI_WAKE"] = os.path.join(tempfile.mkdtemp(prefix="aqi-wake-"), "wake")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import wake


def test_request_then_consume():
    assert wake.request("qq")
    assert wake.consume(last_cycle_ts=None) is True
    assert wake.consume(last_cycle_ts=None) is False


def test_throttle_keeps_flag():
    import time
    assert wake.request("mud")
    now = time.time()
    assert wake.consume(last_cycle_ts=now - 60, now=now) is False
    assert wake.peek(), "节流时不能丢掉唤醒请求"
    assert wake.consume(last_cycle_ts=now - 400, now=now) is True


if __name__ == "__main__":
    test_request_then_consume()
    test_throttle_keeps_flag()
    print("wake tests ok")
