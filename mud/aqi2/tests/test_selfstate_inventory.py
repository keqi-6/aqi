"""M3-1：「此刻的她」必须带上背包；预算用完也必须能说出来。

来源：用户 10-28 04:05「qq 侧对自己状态的记忆与游戏内不相符」；
现场：last_state.inventory 有 Gang jian，QQ 侧 brief/SelfView 都不投影 → 她说「剑还没摸着」。
参考：Voyager@55e45a8 prompts/action_template.txt（observation 固定含 Inventory）；
      generative_agents@fe05a71 .../retrieve.py:132-152（状态/记忆按事件时间取用）。
"""
import json
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-ss-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import selfstate
from aqi.core import presence, runtime


def _world_state():
    state = {
        "location": "集镇小道", "room": "集镇小道",
        "look_at": 1_000_000.0, "observed_at": 1_000_000.0,
        "hp_at": 1_000_000.0, "hp_num": {"water": 58, "food": 49},
        "inventory": ["Hulu", "Bone", "Shaodaozi", "Jitui", "Gang jian"],
        "look_ok": True,
    }
    world = {"last_state": state, "log": [{"t": "08:50", "task": "buy Gang jian → i", "ok": True}],
             "jq_hint": "帮武师去铁匠铺买一把钢剑"}
    return world, state


def test_tick_carries_inventory():
    world, state = _world_state()
    out = selfstate.tick(world, state)
    assert "Gang jian" in (out["mud"].get("带着") or []), out["mud"]


def _no_budget_pause():
    presence.cycle_state = lambda *a, **k: {"ok": True, "age_s": 1, "reason": "ok"}


def test_brief_mentions_what_she_carries():
    world, state = _world_state()
    _no_budget_pause()
    selfstate.tick(world, state)
    text = selfstate.brief("private", "")
    assert "带着" in text and "Gang jian" in text, text


def test_brief_says_body_is_paused_when_budget_spent():
    world, state = _world_state()
    _no_budget_pause()
    selfstate.tick(world, state)
    d = selfstate.load()
    d["mud"]["能动"] = False
    d["mud"]["动不了原因"] = "今日预算已用完"
    runtime.save("selfstate", d)
    text = selfstate.brief("private", "")
    assert "预算" in text and "动" in text, text


if __name__ == "__main__":
    test_tick_carries_inventory()
    test_brief_mentions_what_she_carries()
    test_brief_says_body_is_paused_when_budget_spent()
    print("selfstate inventory tests ok")
