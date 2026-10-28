"""P3-B2：模型选了已知路线第一步后，后续按 plan 走，不每步问 LLM。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game import turn
from aqi.mind import plan, mind


def test_plan_skips_llm_and_advances():
    calls = []
    old_decide = mind.decide
    mind.decide = lambda *a, **k: calls.append(1) or {"think": "x", "action": "mud", "cmd": "east"}
    try:
        w = {"plan": {"steps": ["north"], "i": 0, "goal": "去"}}
        st = {"location": "A", "exits": ["north"]}
        b, what, before, cmds, out = turn.take(
            st, w, {}, "memo", "hint", "", "", lambda c: "ok\n> ",
            lambda full=True: ({"location": "B", "exits": ["east"]}, ""))
        assert calls == []
        assert cmds == ["north"], cmds
        assert plan.next_step(w) is None       # advanced/cleared
    finally:
        mind.decide = old_decide


def test_bad_exit_clears_plan():
    w = {"plan": {"steps": ["north"], "i": 0, "goal": "去"}}
    st = {"location": "A", "exits": ["south"]}
    old_decide = mind.decide
    mind.decide = lambda *a, **k: {"think": "idle", "action": "idle"}
    try:
        b, what, before, cmds, out = turn.take(
            st, w, {}, "memo", "hint", "", "", lambda c: "ok\n> ",
            lambda full=True: ({"location": "A", "exits": ["south"]}, ""))
    finally:
        mind.decide = old_decide
    assert not plan.active(w)


def test_route_first_step_creates_plan():
    old_decide = mind.decide
    mind.decide = lambda *a, **k: {"think": "去", "action": "mud", "cmd": "north"}
    try:
        w = {"route_steps": ["north", "east"], "quest": {"goal": "去"}}
        st = {"location": "A", "exits": ["north"]}
        turn.take(st, w, {}, "memo", "hint", "", "", lambda c: "ok\n> ",
                  lambda full=True: ({"location": "B", "exits": ["east"]}, ""))
        assert plan.next_step(w) == "east", w.get("plan")
    finally:
        mind.decide = old_decide


if __name__ == "__main__":
    test_plan_skips_llm_and_advances(); test_bad_exit_clears_plan()
    test_route_first_step_creates_plan()
    print("plan turn tests ok")
