#!/usr/bin/env python3
"""内心循环：每 60 秒更新一次想法，不调模型。"""
import os, sys, time
sys.path.insert(0, os.environ.get("AQI_MUD") or os.path.join(os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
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
        _g = qq_mind.latest_group()
        selfstate.tick(w, st, group=_g)
        appraisal.check_group(_g)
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
    except Exception:
        pass
    time.sleep(60)
