"""NEED1/2/4：水 0 必须压过困 .95；stale body 不驱动。"""
import os, sys, time, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-needs-"))
from aqi.mind import homeostasis, navigation


def _st(water=0, food=200, body_age=0):
    return {"location": "正厅",
            "hp_num": {"water": water, "max_water": 300,
                       "food": food, "max_food": 300},
            "body_at": time.time() - body_age}


def _advise(st, w):
    old = navigation.places
    navigation.places = lambda kind, start: []
    try:
        return navigation.advise(st, w)
    finally:
        navigation.places = old


def test_water_zero_beats_sleep():
    a = _advise(_st(water=0, body_age=0), {"drives": {"困": 0.95}})
    assert a and a["need"] == "water", a


def test_stale_body_does_not_force_water():
    # 水 0 但身体观测 1 小时前：不能当“此刻水 0”去压睡眠
    a = _advise(_st(water=0, body_age=3600), {"drives": {"困": 0.95}})
    assert a and a["need"] == "sleep", a


def test_low_food_chooses_food():
    a = _advise(_st(water=250, food=20, body_age=0), {"drives": {"困": 0.1}})
    assert a and a["need"] == "food", a


def test_urgency_has_confidence():
    scores = homeostasis.urgency_scores(_st(water=0, body_age=0), {"drives": {"困": 0.95}})
    assert scores["water"] > scores["sleep"], scores
    stale = homeostasis.urgency_scores(_st(water=0, body_age=3600), {"drives": {"困": 0.95}})
    assert stale["water"] < scores["water"], stale


if __name__ == "__main__":
    test_water_zero_beats_sleep()
    test_stale_body_does_not_force_water()
    test_low_food_chooses_food()
    test_urgency_has_confidence()
    print("needs engine tests ok")
