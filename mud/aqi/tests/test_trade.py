"""P3-C2：buy 只看前后现金差，不猜价格。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.body import parse
from aqi.game import learning


def test_cash_value():
    assert parse.cash_value("白银×48 铜板×80") == 4880
    assert parse.cash_value("白银×50") == 5000
    assert parse.cash_value("") == 0


def test_learn_trade_delta():
    w = {}
    learning.learn_trade(w, {"wealth": "白银×50"}, {"wealth": "白银×48 铜板×80"}, "buy jitui")
    t = w["last_trade"]
    assert t["cmd"] == "buy jitui"
    assert t["delta"] == -120
    assert "白银×48" in t["to"]
    w2 = {}
    learning.learn_trade(w2, {"wealth": "白银×50"}, {"wealth": "白银×50"}, "look")
    assert "last_trade" not in w2


if __name__ == "__main__":
    test_cash_value(); test_learn_trade_delta()
    print("trade tests ok")
