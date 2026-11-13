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


def test_world_save_keeps_only_what_the_single_writer_holds():
    """R#15：world 单写者，内存即真相。

    这条原本叫 test_world_merge_preserves_external，断言“磁盘上更新的
    last_observed_at / last_proactive_ts 要压过内存”。它保护的第二写者是
    aqi2/persist.py，已在 ad27ec9 删掉；last_proactive_ts 更是被
    test_single_world_writer.py:36 明令禁止再出现的键。前提消失后，那条断言
    等价于“允许磁盘旧值盖掉刚观测到的新帧”，所以改成单写者正命题。
    """
    import brain
    disk = {"last_observed_at": 200.0, "last_state": {"look_at": 200.0, "water": 1}}
    fresh = {"last_observed_at": 100.0, "last_state": {"look_at": 100.0, "water": 2}}
    m = brain._merge_world(disk, fresh)
    assert m["last_observed_at"] == 100.0, "内存里这一帧就是真相，旧盘不许赢"
    assert m["last_state"]["water"] == 2


if __name__ == "__main__":
    test_pilot_prompt_does_not_act()
    test_wander_is_off_by_default()
    test_world_save_keeps_only_what_the_single_writer_holds()
    print("single driver tests ok")
