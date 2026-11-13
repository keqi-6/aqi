"""P3-Ea：ask topic 末尾标点归一化，不做同义词猜测。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game.commands import sanitize


def test_ask_topic_punctuation():
    st = {"exits": [], "npcs": ["Testnpc"]}
    out = sanitize(["ask Testnpc about 闯荡江湖！！"], st, {})
    assert out == ["ask Testnpc about 闯荡江湖"], out
    out2 = sanitize(["ask Testnpc about 闯荡江湖"], st, {})
    assert out2 == ["ask Testnpc about 闯荡江湖"], out2


if __name__ == "__main__":
    test_ask_topic_punctuation()
    print("ask topic tests ok")
