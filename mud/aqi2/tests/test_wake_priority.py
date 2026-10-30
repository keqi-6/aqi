"""M20k：具体承诺创建写 priority wake，30 秒优先节流；普通 QQ 仍 300 秒。

真实现场（2026-10-30 14:09）：/tmp/aqi_wake 是 QQ 入站 reason=qq；
commitments.add 不写 wake；wake.THROTTLE=300；承诺最短等 5 分钟。
参考：AIRI 队列生命周期、Voyager 单步 observation、systemd 事件状态。
"""
import os
import sys
import tempfile
import time

os.environ["AQI_WAKE"] = os.path.join(tempfile.mkdtemp(prefix="aqi-wake-p-"), "wake")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import wake


def _reset():
    try:
        os.unlink(wake.PATH)
    except OSError:
        pass


def test_priority_uses_30s_throttle():
    _reset()
    assert wake.request("promise:p1", priority=True)
    now = time.time()
    assert wake.consume(last_cycle_ts=now - 20, now=now) is False
    assert wake.peek(), "节流时不能丢请求"
    assert wake.consume(last_cycle_ts=now - 31, now=now) is True


def test_normal_still_uses_300s_throttle():
    _reset()
    assert wake.request("qq")
    now = time.time()
    assert wake.consume(last_cycle_ts=now - 60, now=now) is False
    assert wake.consume(last_cycle_ts=now - 301, now=now) is True


def test_normal_does_not_overwrite_priority():
    _reset()
    assert wake.request("promise:p2", priority=True)
    assert wake.request("qq") is False
    d = wake.peek()
    assert d.get("priority") is True, d
    assert str(d.get("reason") or "").startswith("promise:"), d


def test_commitment_add_requests_priority_wake():
    calls = []
    old_req = wake.request
    wake.request = lambda reason="", priority=False: calls.append((reason, priority)) or True
    from aqi.social import commitments as C
    from aqi.mind import intentions as I
    old_load, old_add, old_save = C.load, I.add, I.save
    C.load = lambda: []
    I.add = lambda *a, **k: {"id": "p123", "goal": "g", "status": "active"}
    I.save = lambda items: None
    try:
        C.add("明天去看一眼那个地方")
    finally:
        wake.request = old_req
        C.load, I.add, I.save = old_load, old_add, old_save
    assert calls, calls
    assert calls[0][1] is True, calls
    assert "promise:p123" in calls[0][0], calls


if __name__ == "__main__":
    test_priority_uses_30s_throttle()
    test_normal_still_uses_300s_throttle()
    test_normal_does_not_overwrite_priority()
    test_commitment_add_requests_priority_wake()
    print("wake priority tests ok")
