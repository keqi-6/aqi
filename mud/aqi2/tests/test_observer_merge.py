"""Observer 必须把 hp_num 的顶层水食合回 st，避免 last_state.water/food=None。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
from aqi.game.observer import Observer


class FakeBody:
    def snapshot(self, full=None):
        return {"look_ok": True, "room": "A", "location": "A",
                "hp_num": {"water": 0, "food": 42, "max_water": 300, "max_food": 300}}


def test_observer_merges_hp_num():
    old_load, old_save = runtime.load, runtime.save
    runtime.load = lambda k, d=None: {"last_state": {}}
    runtime.save = lambda *a, **k: None
    try:
        st, _ = Observer(FakeBody()).observe()
        assert st["water"] == 0 and st["food"] == 42, st
    finally:
        runtime.load, runtime.save = old_load, old_save


if __name__ == "__main__":
    test_observer_merges_hp_num()
    print("observer merge tests ok")
