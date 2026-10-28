"""P1.4 loop：dry-run 不动作；移动后补 look；unknown 不写失败。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi2 import loop


def _patch(world, decision):
    old = (loop.observe, loop.runtime.load, loop.drives.compute, loop.mind.decide,
           loop._persist_world)
    loop.observe = lambda send=None: [{"cmd": "look", "ok": True}]
    loop.runtime.load = lambda k, d=None: world
    loop.drives.compute = lambda st, w: {}
    loop.mind.decide = lambda st, w, drv, memory="": decision
    loop._persist_world = lambda *a, **k: None      # 测试绝不写 production world
    return old


def _restore(old):
    (loop.observe, loop.runtime.load, loop.drives.compute, loop.mind.decide,
     loop._persist_world) = old


def test_dry_run_no_action():
    world = {"last_state": {"location": "A", "hp_num": {"water": 10, "food": 10}}}
    old = _patch(world, {"think": "走走", "action": "mud", "plan": ["north"]})
    calls = []
    try:
        r = loop.one_tick(dry_run=True, send=lambda c, timeout=20: calls.append(c) or {})
        assert r["dry_run"] and r["decision"]["plan"] == ["north"]
        assert calls == []
    finally:
        _restore(old)


def test_idle_no_action():
    world = {"last_state": {"location": "A", "hp_num": {"water": 10, "food": 10}}}
    old = _patch(world, {"think": "发呆", "action": "idle"})
    calls = []
    try:
        r = loop.one_tick(dry_run=False, send=lambda c, timeout=20: calls.append(c) or {})
        assert r["executed"] == []
        assert calls == []
    finally:
        _restore(old)


def test_move_follows_look_and_learns():
    world = {"last_state": {"location": "A", "hp_num": {"water": 10, "food": 10}}}
    old = _patch(world, {"think": "走过去", "action": "mud", "plan": ["north"]})
    old_current = loop.persist.current
    old_learn = loop.learn.record_action
    state = {"loc": "A"}
    calls, learned = [], []
    loop.persist.current = lambda: {"location": state["loc"], "hp_num": {"water": 10, "food": 10}}
    loop.learn.record_action = lambda res, raw=None: learned.append((res.cmd, res.ok, res.known))
    def send(cmd, timeout=20):
        calls.append(cmd)
        if cmd == "north":
            state["loc"] = "B"
        return {"raw": "你往北走。\n> "}
    try:
        r = loop.one_tick(dry_run=False, send=send)
        assert calls == ["north", "look"]
        assert r["executed"][0]["known"] and r["executed"][0]["ok"]
        assert learned and learned[0][0] == "north" and learned[0][1] is True
    finally:
        loop.persist.current = old_current
        loop.learn.record_action = old_learn
        _restore(old)


def test_ask_plan_executes_and_learns_from_no_info():
    world = {"last_state": {"location": "A", "npcs": ["A shu"],
                             "hp_num": {"water": 10, "food": 10}}}
    old = _patch(world, {"think": "问问", "action": "mud", "plan": ["ask A shu about 水"]})
    old_sleep = loop.time.sleep
    loop.time.sleep = lambda s: None
    calls = []
    def send(cmd, timeout=20):
        calls.append(cmd)
        return {"raw": "阿姝说道：嗯....这我可不清楚，你最好问问别人吧。\n>"}
    try:
        r = loop.one_tick(dry_run=False, send=send)
        assert calls == ["ask A shu about 水"]      # 不硬拦，让结果教她
        assert r["executed"][0]["status"] == "no_info"
    finally:
        loop.time.sleep = old_sleep
        _restore(old)


def test_guard_blocks_live_over_budget():
    old_budget, old_sock = loop.Guard.budget, loop.SOCK
    loop.SOCK = __file__
    loop.Guard.budget = lambda self: {"game": 2.0, "total": 2.8, "game_cap": 0.95, "total_cap": 1.0}
    try:
        assert loop.Guard(live=True).stop_reason() == "budget"
        assert loop.Guard(live=False).stop_reason() == ""      # dry-run 不受预算门禁
    finally:
        loop.Guard.budget, loop.SOCK = old_budget, old_sock


def test_guard_failures_and_socket():
    old_sock = loop.SOCK
    loop.SOCK = __file__
    try:
        g = loop.Guard(live=False, max_failures=2)
        g.note_result([{"known": True, "ok": False}])
        assert g.stop_reason() == ""
        g.note_result([{"known": True, "ok": False}])
        assert g.stop_reason() == "max_failures"
    finally:
        loop.SOCK = old_sock
    old_sock = loop.SOCK
    loop.SOCK = "/tmp/definitely_missing_aqi_socket"
    try:
        assert loop.Guard(live=False).stop_reason() == "cli_socket_missing"
    finally:
        loop.SOCK = old_sock


if __name__ == "__main__":
    test_dry_run_no_action(); test_idle_no_action(); test_move_follows_look_and_learns()
    test_ask_plan_executes_and_learns_from_no_info()
    test_guard_blocks_live_over_budget(); test_guard_failures_and_socket()
    print("aqi2 loop tests ok")
