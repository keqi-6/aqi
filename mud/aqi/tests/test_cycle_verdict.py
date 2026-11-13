"""M1b：周期状态三态——真跑过 / 预算暂停（规格内） / 故障。

来源：用户 10-29 15:07「预算只在推进需要真实样本时重置」（预算用尽不是故障）；
      healthcheck 把 budget 记成 MUD周期❌ 并在 09:02:52 发了【自检异常】。
参考：prometheus/client_python@ff9a2d3 metrics.py:299-356（周期内的中间态不是错误）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import presence


def test_ok_when_cycle_really_ran():
    assert presence.cycle_verdict(True, "ok") == "ok"
    assert presence.cycle_verdict(True, "budget") == "ok"


def test_budget_is_paused_not_failed():
    assert presence.cycle_verdict(False, "budget") == "paused"


def test_other_reasons_are_failures():
    for reason in ("rc=4", "rc=1", "no_state", "bad_state:JSONDecodeError", ""):
        assert presence.cycle_verdict(False, reason) == "failed", reason


if __name__ == "__main__":
    test_ok_when_cycle_really_ran()
    test_budget_is_paused_not_failed()
    test_other_reasons_are_failures()
    print("cycle verdict tests ok")
