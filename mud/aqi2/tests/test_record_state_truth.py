"""P0-2/P0-3：生产 `_record` 必须把逐命令结果和步后状态传给投影/学习。

来源：用户 10-30 12:23「重新针对这些做一次 M0 找根因」；12:34「翻任务栏/背包」。
现场：
- brain.py:261 `world.pop("turn_results")` 后，:353 又 `world.get("turn_results")`
  → learn_supply 永远拿到 []，水事实退回批次结束房间；
- brain.py:336 用步前 `st` 调 selfstate.tick，:391 才写 `last_state=before`
  → 13:08 selfstate 在缓坡，实际在未明谷。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-rec-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-rec-d-"))
os.environ.setdefault("AQI_MUD_LOG", tempfile.mktemp())
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))


def _run_record(capture_supply=None, capture_tick=None, st=None, before=None):
    import brain
    from aqi.game import learning
    from unittest.mock import patch

    world = {"turn_results": [
        {"cmd": "fill hulu", "ok": True, "loc": "未明谷",
         "raw": "你将葫芦装满清水。",
         "changes": {"location": ["未明谷", "未明谷"]}},
        {"cmd": "north", "ok": True, "loc": "乱石阵",
         "raw": "",
         "changes": {"location": ["未明谷", "乱石阵"]}},
    ], "quest": {}, "last_state": {"location": "旧房间"}}

    def fake_supply(world, st, before, cmds, allout, results=None):
        if capture_supply is not None:
            capture_supply.append(results)
        return {}

    def fake_tick(world, state=None, group=""):
        if capture_tick is not None:
            capture_tick.append(state)
        return {}

    patches = [
        patch.object(learning, "learn_supply", fake_supply),
        patch.object(brain, "_save_world", lambda w: None),
        patch("aqi.game.feedback_learning.learn_results", lambda *a, **k: {}),
        patch("aqi.game.events.remember_results", lambda *a, **k: 0),
        patch("aqi.mind.selfstate.tick", fake_tick),
        patch("aqi.mind.selfstate.brief", lambda *a, **k: ""),
        patch("aqi.mind.inner.mark_action", lambda *a, **k: None),
        patch("aqi.game.learning.learn_action_effects", lambda *a, **k: None),
        patch("aqi.game.learning.learn_move", lambda *a, **k: None),
        patch("aqi.game.learning.learn_appraisal", lambda *a, **k: None),
        patch("aqi.game.context_learning.learn_context", lambda *a, **k: None),
        patch("aqi.game.progress.record_progress", lambda *a, **k: None),
        patch("aqi.game.events.publish_action", lambda *a, **k: None),
        patch("aqi.mind.effects.observe_delta", lambda *a, **k: None),
    ]
    for p in patches:
        p.start()
    try:
        brain._record(world, st or {"location": "未明谷"},
                      before or {"location": "未明谷"}, True, "fill",
                      ["fill hulu", "north"], "你将葫芦装满清水。", None, "")
    finally:
        for p in patches:
            p.stop()


def test_record_passes_turn_results_to_learn_supply():
    cap = []
    _run_record(capture_supply=cap)
    assert cap, "learn_supply 没有被调用"
    got = cap[0]
    assert got and got[0].get("loc") == "未明谷", got
    assert got[-1].get("loc") == "乱石阵", got
    assert [r.get("cmd") for r in got] == ["fill hulu", "north"], got


def test_record_passes_post_turn_state_to_selfstate():
    cap = []
    _run_record(capture_tick=cap, st={"location": "缓坡"},
                before={"location": "未明谷"})
    assert cap, "selfstate.tick 没有被调用"
    assert cap[0].get("location") == "未明谷", cap[0]


def test_selfstate_did_line_prefers_per_command_results():
    from aqi.mind import selfstate
    d = selfstate.tick({
        "last_state": {"location": "未明谷", "hp_num": {}},
        "last_command_results": [
            {"cmd": "drink hulu", "ok": False, "loc": "未明谷"},
        ],
        "log": [{"t": "13:07", "task": "fill hulu", "ok": True}],
    }, {"location": "未明谷", "hp_num": {}})
    did = d["mud"]["刚做"]
    assert "drink hulu" in did and "没成" in did, did
    assert "fill hulu" not in did, did


def test_selfstate_did_line_keeps_unknown_before_success():
    """M19a：最后一条 look 成功，不能把前一条 south 未知吃掉。"""
    from aqi.mind import selfstate
    d = selfstate.tick({
        "last_state": {"location": "集镇小道", "hp_num": {}},
        "last_command_results": [
            {"cmd": "south", "ok": False, "known": False, "loc": "集镇小道"},
            {"cmd": "look", "ok": True, "known": True, "loc": "集镇小道"},
        ],
        "log": [{"t": "14:38", "task": "south → look", "ok": True}],
    }, {"location": "集镇小道", "hp_num": {}})
    did = d["mud"]["刚做"]
    assert "south 结果未知" in did, did
    assert "look 成功" in did, did
    assert "14:38" not in did, did


if __name__ == "__main__":
    test_record_passes_turn_results_to_learn_supply()
    test_record_passes_post_turn_state_to_selfstate()
    test_selfstate_did_line_prefers_per_command_results()
    test_selfstate_did_line_keeps_unknown_before_success()
    print("record state truth tests ok")
