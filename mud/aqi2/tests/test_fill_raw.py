"""P3-C2：真实 fill 回显「装满清水」要进容器状态。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-fillraw-"))
from aqi.body import containers
from aqi.core import runtime


def test_fill_full_water_updates_hulu():
    old = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        containers.on_fill("hulu", "你将葫芦装满清水。\n> ")
        assert containers.peek("hulu")["level"] == "满", containers.peek("hulu")
    finally:
        runtime.load, runtime.save = old


def test_fill_failure_does_not_mark_full():
    old = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        containers.on_fill("hulu", "这里没有地方可以装水。\n> ")
        assert containers.peek("hulu").get("level") != "满"
    finally:
        runtime.load, runtime.save = old


if __name__ == "__main__":
    test_fill_full_water_updates_hulu()
    test_fill_failure_does_not_mark_full()
    print("fill raw tests ok")
