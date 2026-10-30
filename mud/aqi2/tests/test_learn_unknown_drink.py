"""M20i：批次成功不能替 unknown 的 drink 作证。

真实现场（2026-10-30 16:35）：fill 成功、drink unknown、progress_ok=True；
learn_action_effects 仍给 drink 记 needs.satisfy('water')。这是 M19a 只改
投影、没改学习口径的遗留。
参考：Voyager action.py 逐轮 Execution error、genagents event/thought
分开、systemd 每个 service 独立状态。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game import learning
from aqi.mind import needs


def _run(results):
    calls = []
    old = needs.satisfy
    needs.satisfy = lambda key, amount=0.6: calls.append((key, amount))
    try:
        learning.learn_action_effects(
            {}, {"hp_num": {}}, {"hp_num": {}}, True,
            ["fill hulu", "drink hulu"], "你将葫芦装满清水。\n> ",
            progress_ok=True, results=results)
    finally:
        needs.satisfy = old
    return calls


def test_unknown_drink_is_not_satisfied():
    calls = _run([
        {"cmd": "fill hulu", "ok": True, "known": True},
        {"cmd": "drink hulu", "ok": False, "known": False},
    ])
    assert not [x for x in calls if x[0] == "water"], calls


def test_known_drink_is_satisfied():
    calls = _run([
        {"cmd": "fill hulu", "ok": True, "known": True},
        {"cmd": "drink hulu", "ok": True, "known": True},
    ])
    assert [x for x in calls if x[0] == "water"], calls


if __name__ == "__main__":
    test_unknown_drink_is_not_satisfied()
    test_known_drink_is_satisfied()
    print("learn unknown drink tests ok")
