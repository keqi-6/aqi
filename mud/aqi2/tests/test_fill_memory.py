"""P3-C2：fill 失败要记住，别在同一处反复装水。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-fill-"))
from aqi.mind import habits
from aqi.core import runtime
from aqi.body import containers


def _with(fn):
    old_load, old_save, old_peek = runtime.load, runtime.save, containers.peek
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    containers.peek = lambda name="": {"level": "空"}
    try:
        return fn(mem)
    finally:
        runtime.load, runtime.save, containers.peek = old_load, old_save, old_peek


def test_fill_failure_suppresses_fill_at_that_room():
    def go(mem):
        st = {"location": "尚武堂", "inventory": ["Hulu"],
              "hp_num": {"water": 100, "max_water": 300}}
        w = {"water_here": "尚武堂", "drives": {"口渴": 0.6}}
        for _ in range(3):
            habits.learn("drink", st, w)
        habits.note_result("fill hulu", st, dict(st))
        h = habits.best(st, w)
        assert h and h["cmd"] == "drink", h
        assert "尚武堂" in (mem.get("fill_bad") or {})
    _with(go)


def test_fill_success_clears_bad():
    def go(mem):
        st = {"location": "溪边", "inventory": ["Hulu"],
              "hp_num": {"water": 100, "max_water": 300}}
        mem["fill_bad"] = {"溪边": 1}
        mem["containers"] = {"hulu": {"level": "满"}}
        after = dict(st); after["hp_num"] = {"water": 200, "max_water": 300}
        habits.note_result("fill hulu", st, after)
        assert "溪边" not in (mem.get("fill_bad") or {})
    _with(go)


if __name__ == "__main__":
    test_fill_failure_suppresses_fill_at_that_room()
    test_fill_success_clears_bad()
    print("fill memory tests ok")
