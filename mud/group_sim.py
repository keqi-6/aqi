"""大群策略模拟：不接真实群，也能验证限流/观察模式。
"""
import sys
sys.path.insert(0, "/opt/qqbot/mud")

def simulate(n=120, interval_s=5, group=""):
    if not group:
        raise ValueError("group is required")
    from aqi.social import qq_policy as P
    from aqi.core import runtime
    old = runtime.load("qq_sent", {})
    runtime.save("qq_sent", {})
    sent = 0
    try:
        import time as _t
        _real = _t.time
        _clock = [_real()]
        _t.time = lambda: _clock[0]
        for _ in range(n):
            _clock[0] += interval_s
            ok, _why = P.allow(group, proactive=True)
            if ok:
                P.record(group); sent += 1
        return {"消息数": n, "发送数": sent, "上限/小时": P.policy(group).get("per_hour")}
    finally:
        try: _t.time = _real
        except Exception: pass
        runtime.save("qq_sent", old)

if __name__ == "__main__":
    print(simulate())
