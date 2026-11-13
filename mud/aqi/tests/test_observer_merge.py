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


def test_observer_binds_duplicate_room_key():
    from aqi.mind import worldmap
    old_load, old_rt = worldmap.load, runtime.load
    worldmap.load = lambda: {"rooms": {
        "集镇小道1": {"name": "集镇小道", "desc": "你到了一行不宽的道路，柳树越来越密。",
                       "exits": ["north", "east", "south", "west"]},
        "集镇小道2": {"name": "集镇小道", "desc": "这是个并不繁荣，却显得极为安详的小镇。",
                       "exits": ["south", "north", "northeast", "southeast", "west"]},
    }, "edges": {}}
    runtime.load = lambda k, d=None: {"last_state": {}}
    try:
        class DupBody:
            def snapshot(self, full=None):
                return {"look_ok": True, "room": "集镇小道", "location": "集镇小道",
                        "desc": "这是个并不繁荣，却显得极为安详的小镇。",
                        "exits": ["south", "north", "northeast", "southeast", "west"],
                        "hp_num": {"water": 0, "food": 0}}
        st, _ = Observer(DupBody()).observe()
        assert st["location"] == "集镇小道2", st
        assert st["room_name"] == "集镇小道", st
    finally:
        worldmap.load, runtime.load = old_load, old_rt


if __name__ == "__main__":
    test_observer_merges_hp_num()
    test_observer_binds_duplicate_room_key()
    print("observer merge tests ok")
