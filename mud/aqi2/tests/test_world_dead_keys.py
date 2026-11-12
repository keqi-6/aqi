"""R#14：world 只留有人读的键。

world.json 的唯一写者是 brain._save_world，_merge_world 是合并语义
（out.update(fresh)，brain.py:86），键一旦落盘就删不掉。所以「算一遍、
写进 world、落盘、没人读」的中间量会永久沉积，每回合白序列化一次。

判据沿用 R#13（f8d5953）：
- 副作用才是产出时，保留调用、只删赋值；
- 测试断言的算契约，不碰（affordances/plans_draft/last_result/memory_judge）；
- 部署侧有读者的不碰（chat_availability → linxi/main.py:2486）。

这里只断言「没人读的键不再被写」，并同时断言被保留的真产出还在。
"""
import importlib.util
import os
import sys
import tempfile
from unittest.mock import MagicMock, patch

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r14-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r14-data-"))
os.environ.setdefault("AQI_MUD_CLI", "0")
ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, ROOT)


def _plugin(name):
    p = os.path.join(ROOT, "plugins", name, "main.py")
    spec = importlib.util.spec_from_file_location(name + "_r14", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_predict_keeps_surprise_but_not_its_running_total():
    """surprise_stats 是累加计数器，全库没有读者；last_surprise* 有读者。"""
    from aqi.mind import predict
    w = {}
    s, why = predict.update(w, "north", {"location": "甲"}, {"location": "乙"})
    assert "surprise_stats" not in w, w
    assert w["last_surprise"] == round(s, 2)
    assert w["last_surprise_why"] == why
    assert "last_surprise_ts" in w
    # 意外值本身仍然是读者要的（drives.py:78、mind.py:255、appraise.py:28）
    assert 0.0 <= w["last_surprise"] <= 1.0


def test_drives_policy_writes_aims_not_means():
    """means 是 chain.means 的返回值，全库没有读者；aims 有（context.py:121,131）。"""
    m = _plugin("drives_policy")
    w = {}
    st = {"location": "未明谷", "exits": ["north"], "inventory": ["Hulu"],
          "hp_num": {"water": 0, "max_water": 300, "food": 300, "max_food": 300},
          "room_items": [], "npcs": []}
    m.on_observe({}, st, w)
    assert "means" not in w, w
    assert "aims" in w and isinstance(w["aims"], list), w
    assert "drives" in w and isinstance(w["drives"], dict), w


def test_observe_ctx_keeps_confirm_pending_but_not_its_return_value():
    """confirmed 是 confirm_pending 的返回值，全库没有读者。

    真产出是它内部的副作用：remember_action / actions.note / pending_confirm 墓碑。
    所以断言「调用还在、world 不再多一个键」。
    """
    import brain
    st = {"location": "未明谷", "exits": ["north"], "inventory": ["Hulu"],
          "hp_num": {"water": 100, "food": 100}, "look_ok": True, "body_fresh": True}
    world = {}
    with patch.object(brain, "observe", return_value=(dict(st), "")), \
            patch("aqi.game.events.remember_observation"), \
            patch.object(brain.REG, "dispatch", return_value=[]), \
            patch("aqi.memory.memory_os.working", return_value=[]), \
            patch("aqi.game.learning.confirm_pending", return_value=[]) as confirm:
        brain._observe_ctx(world, MagicMock())
    confirm.assert_called_once()
    assert "confirmed" not in world, world


def test_decide_keeps_workspace_tick_but_not_its_return_value():
    """workspace 是 workspace.tick 的返回值，全库没有读者。

    真产出是 tick 内部落的 workspace.json（context.py:160、selfstate.py:399
    都是直接读模块，不读 world）。
    """
    import brain
    st = {"location": "未明谷", "exits": ["north"], "inventory": [], "hp_num": {}}
    world = {}
    sentinel = (False, "原地不动", st, [], "")
    with patch("aqi.mind.workspace.tick", return_value={"channels": {}}) as tick, \
            patch("aqi.game.reflexes.run", return_value=None), \
            patch("aqi.mind.habits.best", return_value=None), \
            patch("aqi.game.context.build", return_value=""), \
            patch("aqi.mind.intentions.current", return_value=None), \
            patch("aqi.game.turn.take", return_value=sentinel):
        out = brain._decide(st, world, MagicMock(), {}, "", "", "")
    tick.assert_called_once()
    assert out == sentinel
    assert "workspace" not in world, world


if __name__ == "__main__":
    test_predict_keeps_surprise_but_not_its_running_total()
    test_drives_policy_writes_aims_not_means()
    test_observe_ctx_keeps_confirm_pending_but_not_its_return_value()
    test_decide_keeps_workspace_tick_but_not_its_return_value()
    print("world dead-key tests ok")
