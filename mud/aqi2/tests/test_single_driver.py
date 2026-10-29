"""T5：单驱动 guard 的静态契约。

真正的并发行为由 cli_service._driver_busy 的测试覆盖；这里锁住
“群聊/试点不得直接驱动游戏动作”的入口，防止以后又被改回来。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))


def test_pilot_prompt_does_not_act():
    import pilot_run
    assert "不要调用 mud_act" in pilot_run.PROMpt
    assert "不要替她做 fill/drink/get/eat" in pilot_run.PROMpt


def test_wander_is_off_by_default():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                     "plugins", "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert 'os.environ.get("AQI_ALLOW_WANDER")' in src
    assert "现在先不出去" in src


def test_world_merge_preserves_external():
    import brain
    cur = {"last_observed_at": 200.0, "last_proactive_ts": 300.0,
           "last_state": {"look_at": 200.0, "water": 1}}
    fresh = {"last_observed_at": 100.0, "last_state": {"look_at": 100.0, "water": 2}}
    m = brain._merge_world(cur, fresh)
    assert m["last_observed_at"] == 200.0
    assert m["last_proactive_ts"] == 300.0
    assert m["last_state"]["water"] == 1


if __name__ == "__main__":
    test_pilot_prompt_does_not_act()
    test_wander_is_off_by_default()
    test_world_merge_preserves_external()
    print("single driver tests ok")
