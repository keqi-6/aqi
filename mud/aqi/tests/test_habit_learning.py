"""P3-D2：成功生存动作要学习惯 cue，多命令也学。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game import action_runner


def test_survival_success_learns_habit():
    calls = []
    from aqi.mind import habits
    old = habits.learn
    habits.learn = lambda cmd, st, w, reward=1.0: calls.append(cmd)
    try:
        before = {"location": "酒铺", "hp_num": {"water": 20, "food": 30},
                  "inventory": ["Jitui"], "exits": ["north"]}
        after = {"location": "酒铺", "hp_num": {"water": 20, "food": 80},
                 "inventory": [], "exits": ["north"]}
        action_runner.run_commands(["eat jitui"], before, {},
                                   lambda c: "你拿起烤鸡腿咬了几口。\n> ",
                                   lambda full=True: (after, ""))
        assert "eat jitui" in calls, calls
    finally:
        habits.learn = old


if __name__ == "__main__":
    test_survival_success_learns_habit()
    print("habit learning tests ok")
