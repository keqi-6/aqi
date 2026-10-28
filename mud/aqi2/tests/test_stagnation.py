"""停滞检测：A-B-A-B 警告，第二次停；不误判新路线。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import stagnation


def _note(world, loc, water=0, food=0):
    return stagnation.note(world, {"location": loc, "water": water, "food": food})


def test_abab_warns_then_stops():
    w = {}
    for loc in ("A", "B", "A", "B"):
        r = _note(w, loc)
    assert r["warning"] and not r["stop"]
    for loc in ("A", "B", "A", "B"):
        r = _note(w, loc)
    assert r["stop"]


def test_no_false_positive_on_new_route():
    w = {}
    for loc in ("A", "B", "C", "D", "E"):
        r = _note(w, loc)
        assert not r["warning"]


def test_progress_resets_warning():
    w = {}
    for loc in ("A", "B", "A", "B"):
        r = _note(w, loc)
    assert r["warning"]
    r = _note(w, "B", water=30, food=0)
    assert not r["warning"] and not r["stop"]


if __name__ == "__main__":
    test_abab_warns_then_stops(); test_no_false_positive_on_new_route()
    test_progress_resets_warning()
    print("stagnation tests ok")
