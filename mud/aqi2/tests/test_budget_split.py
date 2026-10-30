"""OPS：MUD 门禁只看 game cap；聊天超总帽不拦 MUD。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-budget-"))
from aqi2 import cli_brain
import budget


def _with_budget(fn):
    old_total, old_game_cost = budget.total, budget.game_cost
    try:
        return fn()
    finally:
        budget.total, budget.game_cost = old_total, old_game_cost


def test_chat_over_total_does_not_block_mud():
    def go():
        g = {"in": 0, "out": 0, "hit": 0, "calls": 1}
        c = {"in": 0, "out": 0, "hit": 0, "calls": 1}
        d = {"in": 0, "out": 0, "hit": 0, "calls": 0}
        budget.total = lambda: (g, c, d, 2.0)
        budget.game_cost = lambda: 0.5
        assert cli_brain._budget_ok() is True
    _with_budget(go)


def test_game_over_cap_blocks():
    def go():
        g = {"in": 0, "out": 0, "hit": 0, "calls": 1}
        budget.total = lambda: (g, {}, {}, 2.0)
        budget.game_cost = lambda: 1.0
        assert cli_brain._budget_ok() is False
    _with_budget(go)


if __name__ == "__main__":
    test_chat_over_total_does_not_block_mud()
    test_game_over_cap_blocks()
    print("budget split tests ok")
