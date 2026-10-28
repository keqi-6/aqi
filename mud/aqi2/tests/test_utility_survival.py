"""P3-3a：动作可行性进入 utility；空壶/不在场目标不能拿高分。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import utility


def _st(**kw):
    s = {"location": "A", "inventory": [], "npcs": [], "exits": ["north"],
         "hp_num": {"water": 0, "max_water": 300, "food": 0, "max_food": 300}}
    s.update(kw)
    return s


def test_empty_hulu_is_not_best():
    from aqi.body import containers
    old = containers.peek
    containers.peek = lambda name="": {"level": "空", "sips": 0}
    try:
        s = _st(inventory=["Hulu"])
        w = {"drives": {"口渴": 1.0, "饥饿": 1.0}, "water_here": ""}
        d, _ = utility.score({"kind": "drink", "cmd": "drink hulu"}, s, w)
        q, _ = utility.score({"kind": "quest", "cmd": "jq"}, s, w)
        n, _ = utility.score({"kind": "move", "cmd": "north"}, s, w)
        assert d < q and d < n, (d, q, n)
    finally:
        containers.peek = old


def test_fill_only_at_water_ask_only_present():
    from aqi.body import containers
    old = containers.peek
    containers.peek = lambda name="": {"level": "空", "sips": 0}
    try:
        s = _st(location="A", npcs=[], inventory=["Hulu"])
        w = {"drives": {"口渴": 1.0}, "water_here": ""}
        f1, _ = utility.score({"kind": "fill", "cmd": "fill hulu"}, s, w)
        a1, _ = utility.score({"kind": "ask", "cmd": "ask X about 水"}, s, w)
        assert f1 < 0 and a1 < 0
        s["npcs"] = ["X"]
        w["water_here"] = "A"
        f2, _ = utility.score({"kind": "fill", "cmd": "fill hulu"}, s, w)
        a2, _ = utility.score({"kind": "ask", "cmd": "ask X about 水"}, s, w)
        assert f2 > f1 and a2 > a1
    finally:
        containers.peek = old


def test_eat_requires_food():
    s = _st(inventory=[], room_items=[])
    w = {"drives": {"饥饿": 1.0}}
    e, _ = utility.score({"kind": "eat", "cmd": "eat ye guo"}, s, w)
    assert e < 0
    s["inventory"] = ["Ye guo"]
    e2, _ = utility.score({"kind": "eat", "cmd": "eat ye guo"}, s, w)
    assert e2 > e


if __name__ == "__main__":
    test_empty_hulu_is_not_best(); test_fill_only_at_water_ask_only_present()
    test_eat_requires_food()
    print("utility survival tests ok")
