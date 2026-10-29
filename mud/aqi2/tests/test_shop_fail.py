"""P4-E：买失败要记录店/物品，不能重复盲买。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game.context_learning import learn_context


def test_buy_failure_records_shop_and_item():
    w = {}
    st = {"location": "杂货铺", "exits": ["west"]}
    learn_context(w, st, {}, False, "buy", ["buy shaodaozi"],
                  "你想买什么？\n> ", "杂货铺")
    f = w.get("shop_fail") or []
    assert f and f[-1]["room"] == "杂货铺" and f[-1]["item"] == "shaodaozi", f


if __name__ == "__main__":
    test_buy_failure_records_shop_and_item()
    print("shop fail tests ok")
