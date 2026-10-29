"""P3：计划必须由心智建立；程序路线不再自动变成 plan。"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-p3-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-p3-data-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.mind import plan
from aqi.game import turn


def test_plan_set_marks_source():
    w = {}
    plan.set(w, ["north"], goal="去", origin="A", source="mind")
    assert w["plan"]["source"] == "mind", w


def test_plan_clear_is_tombstone():
    w = {"plan": {"steps": ["north"], "i": 0, "source": "mind"}}
    plan.clear(w)
    assert w.get("plan") is None, w


def test_plan_advance_updates_origin():
    w = {}
    plan.set(w, ["south", "east"], goal="C", origin="A")
    plan.advance(w, "B")
    assert w["plan"]["origin"] == "B", w
    assert plan.valid(w, "B") is True
    assert plan.next_step(w) == "east"


def test_plan_survives_map_growth():
    w = {}
    plan.set(w, ["south"], goal="缓坡", origin="A", route_version="old")
    assert plan.valid(w, "A", map_version="new") is True, w


def test_turn_clears_program_plan():
    w = {"plan": {"steps": ["north"], "i": 0, "goal": "去", "origin": "A", "source": "program"}}
    calls = []
    old = turn.mind.decide if hasattr(turn, "mind") else None
    from aqi.mind import mind as _m
    old = _m.decide
    _m.decide = lambda *a, **k: {"think": "idle", "action": "idle"}
    try:
        turn.take({"location": "A", "exits": ["north"]}, w, {}, "m", "h", "", "",
                  lambda c: calls.append(c) or "ok\n> ",
                  lambda full=True: ({"location": "A", "exits": ["north"]}, ""))
    finally:
        _m.decide = old
    assert not plan.active(w), w
    assert calls == [], calls


def test_turn_dest_creates_mind_plan():
    from aqi.mind import route, mind as _m
    old_steps, old_decide = route.steps, _m.decide
    route.steps = lambda frm, to: [("north", "B"), ("east", "C")]
    _m.decide = lambda *a, **k: {"think": "去C", "action": "mud", "dest": "C"}
    try:
        w = {"destinations": ["C"]}
        st = {"location": "A", "exits": ["north"], "hp_num": {"water": 100, "food": 100}}
        turn.take(st, w, {}, "m", "h", "", "",
                  lambda c: "B\n> ",
                  lambda full=True: ({"location": "B", "exits": ["east"],
                                      "hp_num": {"water": 100, "food": 100}}, ""))
    finally:
        route.steps, _m.decide = old_steps, old_decide
    assert w.get("plan", {}).get("steps") == ["east"], w.get("plan")
    assert w.get("plan", {}).get("source") == "mind", w.get("plan")


def test_refresh_has_no_program_route():
    src = open(os.path.join(os.path.dirname(__file__), "..", "..", "aqi", "game", "refresh.py"),
               encoding="utf-8").read()
    assert "route_steps = _qr" not in src
    assert "route_steps\" = _qr" not in src
    assert "_route_for_need" not in src


def test_mind_prompt_has_dest_and_destinations():
    src = open(os.path.join(os.path.dirname(__file__), "..", "..", "aqi", "mind", "mind.py"),
               encoding="utf-8").read()
    assert '"dest"' in src or "'dest'" in src or "dest" in src
    assert "destinations" in src


if __name__ == "__main__":
    test_plan_set_marks_source()
    test_plan_clear_is_tombstone()
    test_plan_advance_updates_origin()
    test_plan_survives_map_growth()
    test_turn_clears_program_plan()
    test_turn_dest_creates_mind_plan()
    test_refresh_has_no_program_route()
    test_mind_prompt_has_dest_and_destinations()
    print("plan authority tests ok")
