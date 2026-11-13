"""ask 目标不在场：允许试一次，但不继续浪费后续 ask。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game.action_runner import run_commands


def test_absent_ask_stops_following():
    calls = []
    def send(cmd):
        calls.append(cmd)
        return "这里没有这个人。\n> "
    def observe(full=None):
        return {"location": "A"}, ""
    before, out, res = run_commands(["ask X about 水", "ask Y about 票号"],
                                     {}, {}, send, observe)
    assert calls == ["ask X about 水"]
    assert len(res) == 1 and not res[0]["ok"]


def test_open_gate_writes_ttl():
    from aqi.world import map as wm
    old_load, old_save = wm.load, wm.save
    mem = {"rooms": {}, "edges": {"长廊|south": "山庄大门"}, "blocked": {}, "edge_meta": {}}
    wm.load = lambda: mem
    wm.save = lambda m: None
    try:
        before, out, res = run_commands(["open gate"], {"location": "长廊", "exits": ["north"]}, {},
                                        lambda c: "你使劲把大门打了开来。\n> ",
                                        lambda full=None: ({"location": "长廊", "exits": ["north", "south"]}, ""))
        assert "长廊|south" not in mem["blocked"]
        assert mem["edge_meta"]["长廊|south"].get("stale") is False
    finally:
        wm.load, wm.save = old_load, old_save


def test_move_observation_not_full_drink_full():
    seen = []
    def observe(full=None):
        seen.append(full)
        return {"location": "A", "exits": ["north"]}, ""
    run_commands(["north"], {"location": "A", "exits": ["north"]}, {},
                 lambda c: "正厅\n> ", observe)
    assert seen == [False], seen
    seen.clear()
    run_commands(["drink hulu"], {"location": "A", "hp_num": {"water": 0}}, {},
                 lambda c: "你喝了几口清水。\n> ", observe)
    assert seen == [True], seen


if __name__ == "__main__":
    test_absent_ask_stops_following(); test_open_gate_writes_ttl()
    test_move_observation_not_full_drink_full()
    print("action runner tests ok")
