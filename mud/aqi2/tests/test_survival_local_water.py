"""P3-C：本地水源可见；空葫芦不要硬喝。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-survive-"))
from aqi.mind import navigation, info
from aqi.game.commands import sanitize
from aqi.body import containers


def test_local_water_source_is_visible():
    old_info, old_places = info.known_water, navigation.places
    info.known_water = lambda: "尚武堂"
    navigation.places = lambda kind, start: []
    try:
        a = navigation.advise({"location": "尚武堂",
                               "hp_num": {"water": 20, "max_water": 300,
                                          "food": 200, "max_food": 300},
                               "body_at": __import__("time").time()},
                              {"drives": {"困": 0.1}})
        assert a and a["need"] == "water"
        assert a["unknown"] is False and a["options"], a
        assert a["options"][0]["here"] is True
        assert a["options"][0]["first"] == "drink"
    finally:
        info.known_water, navigation.places = old_info, old_places


def test_empty_hulu_becomes_plain_drink_at_water():
    old_info, old_peek = info.known_water, containers.peek
    info.known_water = lambda: "尚武堂"
    containers.peek = lambda name="": {"level": "空"}
    try:
        st = {"location": "尚武堂", "exits": ["north"],
              "hp_num": {"water": 20, "max_water": 300}}
        out = sanitize(["drink hulu"], st, {})
        assert out == ["drink"], out
    finally:
        info.known_water, containers.peek = old_info, old_peek


if __name__ == "__main__":
    test_local_water_source_is_visible()
    test_empty_hulu_becomes_plain_drink_at_water()
    print("survival local water tests ok")
