"""P4-E：plan 必须绑定建立时的地点；跨地点不能继续。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import plan
from aqi.game import turn


def test_plan_set_records_origin():
    w = {}
    getattr(plan, "set")(w, ["north", "east"], goal="去", origin="A")
    assert w["plan"]["origin"] == "A"
    assert plan.valid(w, "A") is True


def test_plan_invalid_after_location_change():
    w = {"plan": {"steps": ["north"], "i": 0, "goal": "去", "origin": "A"}}
    assert plan.valid(w, "A") is True
    assert plan.valid(w, "B") is False


def test_turn_does_not_execute_cross_location_plan():
    calls = []
    old_decide = __import__("aqi.mind.mind", fromlist=["decide"]).decide
    from aqi.mind import mind
    mind.decide = lambda *a, **k: {"think": "idle", "action": "idle"}
    try:
        w = {"plan": {"steps": ["north"], "i": 0, "goal": "去", "origin": "A"}}
        st = {"location": "B", "exits": ["north"]}
        b, what, before, cmds, out = turn.take(
            st, w, {}, "memo", "hint", "", "", lambda c: calls.append(c) or "ok\n> ",
            lambda full=True: ({"location": "B", "exits": ["north"]}, ""))
        assert not plan.active(w), w
        assert calls == [], calls
    finally:
        mind.decide = old_decide


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("plan origin tests ok")
