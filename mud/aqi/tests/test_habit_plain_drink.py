"""P3-D：plain drink 也能学成习惯；本地水写进 world。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-habit-"))
from aqi.mind import habits
from aqi.core import runtime
from aqi.body import containers


def test_plain_drink_learns_and_is_selected():
    old_load, old_save, old_peek = runtime.load, runtime.save, containers.peek
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    containers.peek = lambda name="": {"level": "空"}
    try:
        st = {"location": "尚武堂", "inventory": ["Hulu"],
              "hp_num": {"water": 100, "max_water": 300}}
        w = {"water_here": "尚武堂", "drives": {"口渴": 0.5}}
        for _ in range(3):
            habits.learn("drink", st, w)
        h = habits.best(st, w)
        assert h and h["cmd"] == "drink", h
    finally:
        runtime.load, runtime.save, containers.peek = old_load, old_save, old_peek


def test_successful_plain_drink_learns():
    from aqi.game import action_runner
    calls = []
    old = habits.learn
    habits.learn = lambda cmd, st, w, reward=1.0: calls.append(cmd)
    try:
        before = {"location": "尚武堂", "hp_num": {"water": 100, "max_water": 300},
                  "inventory": ["Hulu"], "exits": ["north"]}
        after = {"location": "尚武堂", "hp_num": {"water": 180, "max_water": 300},
                 "inventory": ["Hulu"], "exits": ["north"]}
        action_runner.run_commands(["drink"], before, {},
                                   lambda c: "你倒了一碗茶水喝下去。\n> ",
                                   lambda full=True: (after, ""))
        assert "drink" in calls, calls
    finally:
        habits.learn = old


if __name__ == "__main__":
    test_plain_drink_learns_and_is_selected()
    test_successful_plain_drink_learns()
    print("habit plain drink tests ok")
