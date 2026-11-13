"""M1：预算按「每次调用的时刻」计价，不按「现在几点」给全天重定价。

来源：用户 10-27 05:27「一天给 MUD 一块钱左右」；10-29 15:07「预算只在推进需要真实样本时重置」。
现场：08:51 game=0.519233（空闲价），09:00 进入高峰后同一批 token 被算成 1.058677，
      delta_total=0（没有任何新增调用）→ 身体被冻结。
参考：litellm@369f3cb cost_calculator.py:414/1580（一次调用结算一次）；
      prometheus/client_python@ff9a2d3 metrics.py:299-356（Counter 周期内只增不减）。
"""
import json
import os
import sys
import tempfile
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-bp-"))
import budget

# 固定时钟：`game_cost()` 只算「今天」的行，用真实日期会让测试随日历翻红。
# 测试要断言的是「按每条明细自己的时刻计价」，与哪天跑无关。
NOW = datetime(2026, 10, 30, 23, 0, tzinfo=ZoneInfo("Asia/Shanghai"))


def _log(rows):
    p = os.path.join(tempfile.mkdtemp(prefix="aqi-bp-log-"), "token_usage.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    return p


def _price_at(inp, hit, out, peak):
    p_hit = 0.04 if peak else 0.02
    p_miss = 2.0 if peak else 1.0
    p_out = 8.0 if peak else 4.0
    return (hit * p_hit + max(0, inp - hit) * p_miss + out * p_out) / 1e6


def test_each_row_priced_at_its_own_hour():
    """10:00 那条按高峰价、20:00 那条按空闲价，而不是两条都按「现在」。"""
    old = budget.LOG
    try:
        budget.LOG = _log([
            {"t": "10-30 10:00", "mod": "x", "in": 1_000_000, "out": 0, "hit": 0},
            {"t": "10-30 20:00", "mod": "x", "in": 1_000_000, "out": 0, "hit": 0},
        ])
        cost = budget.game_cost(now=NOW)
        want = _price_at(1_000_000, 0, 0, True) + _price_at(1_000_000, 0, 0, False)
        assert abs(cost - want) < 1e-9, (cost, want)
        # 反例：若按「现在」重定价，全天的钱会随钟点翻倍/减半
        assert abs(want - 3.0) < 1e-9, want
    finally:
        budget.LOG = old


def test_day_total_does_not_move_when_clock_moves():
    """同一批 token，在高峰和空闲两个时刻读出来必须一样（只由明细决定）。"""
    old = budget.LOG
    try:
        budget.LOG = _log([
            {"t": "10-30 08:00", "mod": "x", "in": 500_000, "out": 1000, "hit": 100_000},
            {"t": "10-30 15:00", "mod": "x", "in": 500_000, "out": 1000, "hit": 100_000},
        ])
        tz = NOW.tzinfo
        morning = budget.game_cost(now=datetime(2026, 10, 30, 10, 0, tzinfo=tz))
        night = budget.game_cost(now=datetime(2026, 10, 30, 22, 0, tzinfo=tz))
        assert abs(morning - night) < 1e-9, (morning, night)
        # 08:00 那条按空闲价、15:00 那条按高峰价
        want = _price_at(500_000, 100_000, 1000, False) + _price_at(500_000, 100_000, 1000, True)
        assert abs(morning - want) < 1e-9, (morning, want)
    finally:
        budget.LOG = old


def test_other_days_are_ignored():
    old = budget.LOG
    try:
        budget.LOG = _log([
            {"t": "01-01 10:00", "mod": "x", "in": 9_000_000, "out": 0, "hit": 0},
        ])
        # 固定时钟：否则 1 月 1 日当天跑会翻红（同一类日历炸弹）
        assert budget.game_cost(now=NOW) == 0.0
    finally:
        budget.LOG = old


if __name__ == "__main__":
    test_each_row_priced_at_its_own_hour()
    test_day_total_does_not_move_when_clock_moves()
    test_other_days_are_ignored()
    print("budget pricing tests ok")
