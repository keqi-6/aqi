"""整轮 vs 逐动作：失败不冒充整轮成功，成功不被一个失败吃掉。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game.turn import turn_status


def test_two_level_status():
    s = turn_status([{"cmd": "drink hulu", "ok": False},
                     {"cmd": "eat ye guo", "ok": True}])
    assert s["turn_ok"] is False      # 计划没有全成功
    assert s["progress_ok"] is True   # 但 eat 真有推进


def test_all_fail_and_all_ok():
    assert turn_status([{"ok": False}, {"ok": False}])["progress_ok"] is False
    assert turn_status([{"ok": True}, {"ok": True}])["turn_ok"] is True
    s = turn_status([])
    assert s["turn_ok"] is False and s["progress_ok"] is False


def test_unknown_is_not_failure():
    s = turn_status([{"cmd": "eat jitui", "ok": False, "known": False}])
    assert s["turn_ok"] is True, s       # 没有已知失败
    assert s["progress_ok"] is False, s  # 也没有被证实推进
    assert s["unknown"] == 1 and s["failures"] == 0, s
    s2 = turn_status([{"cmd": "eat jitui", "ok": False, "known": True}])
    assert s2["turn_ok"] is False and s2["failures"] == 1 and s2["unknown"] == 0


if __name__ == "__main__":
    test_two_level_status(); test_all_fail_and_all_ok(); test_unknown_is_not_failure()
    print("turn status tests ok")
