"""P3-6b：look hulu 的水位要进容器状态和决策上下文。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.body import containers
from aqi.mind import context, mind


def test_from_look_level_and_stock():
    old_l, old_s = containers.load, containers.save
    mem = {}
    containers.load = lambda: mem
    containers.save = lambda d: mem.update(d)
    try:
        containers.from_look("这是一个葫芦。里面装了七、八分满的清水。")
        assert containers.peek("hulu")["level"] == "七分"
        desc = containers.describe()
        assert "七分" in desc, desc
        txt, score = context._b_stock({}, {"stock": {"water": 0.3, "food": 0.3,
                                                       "food_items": 0, "containers": 1}})
        assert "七分" in txt, txt
    finally:
        containers.load, containers.save = old_l, old_s


def test_decide_context_has_hulu():
    seen = {}
    class Fake:
        @staticmethod
        def chat(messages, **kw):
            seen["u"] = messages[1]["content"]
            return '{"think":"看看","action":"idle"}'
    old = mind._llmcfg.chat
    mind._llmcfg.chat = Fake.chat
    try:
        st = {"location": "A", "hp_num": {"water": 0, "food": 0}, "exits": [],
              "screen": "", "inventory": ["Hulu"], "room_items": [], "npcs": []}
        mind.decide(st, {"water_left": "hulu（七分）", "needs": {}}, {"口渴": 1.0})
        import json
        assert "水壶" in json.loads(seen["u"]), seen["u"]
    finally:
        mind._llmcfg.chat = old


if __name__ == "__main__":
    test_from_look_level_and_stock(); test_decide_context_has_hulu()
    print("container context tests ok")
