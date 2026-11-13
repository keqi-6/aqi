"""P3-D2a：eat/drink 的效果可由背包数量变化判定。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.body import parse
from aqi.game.result import judge


def test_inventory_counts():
    raw = "├─[食  物]─┤\n│烤鸡腿(Jitui)×4  葫芦(Hulu)×1 │\n└─"
    c = parse.inventory_counts(raw)
    assert c.get("Jitui") == 4 and c.get("Hulu") == 1, c


def test_eat_count_change_is_ok():
    b = {"location": "酒铺", "hp_num": {"food": 130}, "inventory": ["Jitui"],
         "inventory_counts": {"Jitui": 4}}
    a = {"location": "酒铺", "hp_num": {"food": 130}, "inventory": ["Jitui"],
         "inventory_counts": {"Jitui": 3}}
    r = judge("eat jitui", b, a, "你拿起烤鸡腿咬了几口。\n> ")
    assert r.ok, r.changes
    assert "inventory_counts" in r.changes


if __name__ == "__main__":
    test_inventory_counts(); test_eat_count_change_is_ok()
    print("effect count tests ok")
