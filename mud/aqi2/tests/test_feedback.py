import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.feedback import learn

def test_fill():
    assert learn("fill hulu", "这里没有地方可以装水。")["water_room"] is False
    assert learn("fill hulu", "你将葫芦装满清水。")["water_room"] is True

def test_sleep():
    assert learn("sleep", "你一觉醒来，精神抖擞。")["sleep_room"] is True
    assert learn("sleep", "这里不是你能睡的地方！")["sleep_room"] is False
    assert learn("sleep", "你刚在三分钟内睡过一觉")["sleep_cooldown"] is True

def test_changes():
    f = learn("drink hulu", "", {"water": 0}, {"water": 30})
    assert f["changes"]["water"] == 30

if __name__ == "__main__":
    test_fill(); test_sleep(); test_changes()
    print("aqi2 feedback tests ok")
