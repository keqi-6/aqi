#!/usr/bin/env python3
"""内心循环：每 60 秒更新一次想法，不调模型。"""
import json, os, sys, time
sys.path.insert(0, os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.mind import inner
from aqi.core import runtime

while True:
    try:
        w = runtime.load("world", {})
        st = w.get("last_state") or {}
        if st: inner.tick(st, w)
    except Exception:
        pass
    time.sleep(60)
