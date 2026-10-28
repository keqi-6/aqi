#!/usr/bin/env python3
"""内心循环：每 60 秒更新一次想法，不调模型。"""
import os, sys, time
sys.path.insert(0, os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.mind import inner
from aqi.core import runtime
from aqi.social import qq_mind
from aqi.mind import selfstate
from aqi.social import appraisal
from aqi.mind import intentions

while True:
    try:
        w = runtime.load("world", {})
        st = w.get("last_state") or {}
        if st: inner.tick(st, w)
        selfstate.tick(w, st)
        appraisal.check_group()
        try:
            from aqi.social import practices as _pr
            _pr.expire()
        except Exception:
            pass
        intentions.prune(3)
        try:
            from aqi.social import commitments as _cmt4
            _cmt4.expire_open()
        except Exception:
            pass
        # 顺带持续读群：新消息进群聊心智
        try:
            import bus
            last = runtime.load("qq_mind_seen", 0)
            rows = [m for m in bus.recent(600, "qq") if m.get("kind") == "in" and m.get("ts", 0) > last]
            for m in rows:
                qq_mind.ingest("987654321", m.get("who") or "", m.get("text") or "", m.get("ts"))
                last = max(last, m.get("ts", 0))
            for m in bus.recent(600, "qq"):
                if m.get("kind") == "out" and m.get("ts", 0) > runtime.load("qq_mind_her_seen", 0):
                    qq_mind.her_said("987654321", m.get("text") or "", m.get("ts"))
                    runtime.save("qq_mind_her_seen", m.get("ts", 0))
            runtime.save("qq_mind_seen", last)
        except Exception:
            pass
    except Exception:
        pass
    time.sleep(60)
