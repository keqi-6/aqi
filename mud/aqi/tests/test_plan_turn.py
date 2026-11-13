"""P3-B2：模型选了已知路线第一步后，后续按 plan 走，不每步问 LLM。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game import turn
from aqi.mind import plan, mind, route


def test_plan_skips_llm_and_advances():
    calls = []
    old_decide = mind.decide
    mind.decide = lambda *a, **k: calls.append(1) or {"think": "x", "action": "mud", "cmd": "east"}
    try:
        w = {"plan": {"steps": ["north"], "i": 0, "goal": "去", "source": "mind"}}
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
    w = {"plan": {"steps": ["north"], "i": 0, "goal": "去", "source": "mind"}}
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


def test_plan_continues_across_rooms():
    calls = []
    old = mind.decide
    mind.decide = lambda *a, **k: calls.append(1) or {"think": "x", "action": "mud", "cmd": "east"}
    try:
        w = {"plan": {"steps": ["south", "east"], "i": 0, "goal": "去", "origin": "A",
                      "source": "mind"}}
        st = {"location": "A", "exits": ["south"]}
        turn.take(st, w, {}, "memo", "hint", "", "", lambda c: "ok\n> ",
                  lambda full=True: ({"location": "B", "exits": ["east"]}, ""))
        assert calls == [], calls
        assert w["plan"]["origin"] == "B", w.get("plan")
        assert plan.next_step(w) == "east", w.get("plan")
    finally:
        mind.decide = old


def test_dest_plan_survives_unknown_result_if_moved():
    old_decide, old_steps = mind.decide, route.steps
    mind.decide = lambda *a, **k: {"think": "去C", "action": "mud", "dest": "C"}
    route.steps = lambda frm, to: [("south", "B"), ("east", "C")]
    try:
        w = {}
        st = {"location": "A", "exits": ["south"]}
        turn.take(st, w, {}, "memo", "hint", "", "", lambda c: "> ",
                  lambda full=True: ({"location": "B", "exits": ["east"]}, ""))
        assert w.get("plan", {}).get("steps") == ["east"], w.get("plan")
    finally:
        mind.decide, route.steps = old_decide, old_steps


def test_dest_creates_plan_after_choice():
    old_decide, old_steps = mind.decide, route.steps
    mind.decide = lambda *a, **k: {"think": "去C", "action": "mud", "dest": "C"}
    route.steps = lambda frm, to: [("north", "B"), ("east", "C")]
    try:
        w = {"destinations": ["C"]}
        st = {"location": "A", "exits": ["north"]}
        turn.take(st, w, {}, "memo", "hint", "", "", lambda c: "ok\n> ",
                  lambda full=True: ({"location": "B", "exits": ["east"]}, ""))
        assert plan.next_step(w) == "east", w.get("plan")
        assert (w.get("plan") or {}).get("source") == "mind", w.get("plan")
    finally:
        mind.decide, route.steps = old_decide, old_steps


if __name__ == "__main__":
    test_plan_skips_llm_and_advances(); test_bad_exit_clears_plan()
    test_dest_creates_plan_after_choice()
    print("plan turn tests ok")
