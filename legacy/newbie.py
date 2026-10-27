"""新手村出谷：完全按 d/newbie_lxsz/weiminggu.c 的源码逻辑写死。
链路：quest → 走三块地方并回到未明谷 → quest 推进 → look path → climb up → huanpo
"""
import re, time

ROUTE = ["west", "east", "east", "west", "south", "north"]

def _out(send_wait, cmd):
    return send_wait(cmd, timeout=10)

def try_escape(send_wait, on_log=None):
    log = on_log or (lambda m: None)
    q = _out(send_wait, "quest")
    log(f"quest: {q.strip()[-120:]}")
    if "三块地方" in q:
        for c in ROUTE:
            _out(send_wait, c)
            time.sleep(0.4)
        q = _out(send_wait, "quest")
        log(f"回来后的 quest: {q.strip()[-100:]}")
    if "look path" in q or "离开未明谷" in q:
        _out(send_wait, "look path")
        out = _out(send_wait, "climb up")
        log(f"climb: {out.strip()[-100:]}")
        time.sleep(9)          # 源码里 climb 有 8 秒 call_out
        return _out(send_wait, "look")
    return q
