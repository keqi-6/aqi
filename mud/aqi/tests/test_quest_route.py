"""P3-C：quest 只给候选路线；不自动建 plan。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-p3c-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-p3cd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world import map as wm
from aqi.game import refresh, turn
from aqi.mind import mind, route


def test_quest_route_is_candidate_only():
    m = {"rooms": {"A": {"exits": ["north", "east"]}, "B": {"exits": ["east"]}, "C": {"exits": []}},
         "edges": {"A|north": "B", "B|east": "C"}, "blocked": {}, "edge_meta": {}}
    old = wm.load
    wm.load = lambda: m
    try:
        q = {"action": "go C", "goal": "去 C"}
        r = refresh.quest_route("A", q)
        assert r["target"] == "C" and r["steps"] == ["north", "east"], r
    finally:
        wm.load = old


def test_non_go_quest_has_no_route():
    assert refresh.quest_route("A", {"action": "buy sword"}) == {}


def test_turn_creates_plan_only_after_choice():
    old, old_steps = mind.decide, route.steps
    mind.decide = lambda *a, **k: {"think": "去C", "action": "mud", "dest": "C"}
    route.steps = lambda frm, to: [("north", "B"), ("east", "C")]
    try:
        world = {"destinations": ["C"]}
        st = {"location": "A", "exits": ["north"], "hp_num": {"water": 100, "food": 100}}
        turn.take(st, world, {}, [], "", "", "",
                  lambda c: "B\n> ",
                  lambda full=True: ({"location": "B", "exits": ["east"],
                                      "hp_num": {"water": 100, "food": 100}}, ""))
        assert (world.get("plan") or {}).get("steps") == ["east"], world.get("plan")
        assert (world.get("plan") or {}).get("source") == "mind", world.get("plan")
    finally:
        mind.decide, route.steps = old, old_steps


if __name__ == "__main__":
    test_quest_route_is_candidate_only()
    test_non_go_quest_has_no_route()
    test_turn_creates_plan_only_after_choice()
    print("quest route tests ok")
