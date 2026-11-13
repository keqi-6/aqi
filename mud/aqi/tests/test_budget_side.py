"""预算归属：QQ 侧的 LLM 调用记 chat，不占 MUD 的游戏额度（M6）。

来源：用户 10-30 11:48「qq 侧调用预算归属 chat」；10-27 05:27「一天给 MUD 一块钱」。
现场：memory_judge_chat / self_note / world_guard / chat_summary / reconcile 等都走
llmcfg → /tmp/token_usage.jsonl → game_cost()，今天 memory_judge_chat 0.0034 元，
按 100 条回复/天 ≈ 0.11 元（占 0.95 游戏额度 11%）。
参考：litellm@369f3cb cost_calculator.py:414/1580（按调用记账）；
prometheus/client_python@ff9a2d3 metrics.py:299-356（计数器不重复计入）。
"""
import json
import os
import sys
import tempfile
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-side-"))
import budget

# 固定时钟：`game_cost()/chat_cost()/total()` 只算「今天」的行，用真实日期会随日历翻红。
NOW = datetime(2026, 10, 30, 23, 0, tzinfo=ZoneInfo("Asia/Shanghai"))


def _log(rows):
    p = os.path.join(tempfile.mkdtemp(prefix="aqi-side-log-"), "token_usage.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return p


def _with(rows, fn, chat_rows=None):
    old_log, old_chat, old_dsh = budget.LOG, budget._chat_rows, budget.DSH_LOG
    try:
        budget.LOG = _log(rows)
        budget._chat_rows = lambda now=None: list(chat_rows or [])
        budget.DSH_LOG = "/nonexistent/dsh.jsonl"
        return fn()
    finally:
        budget.LOG, budget._chat_rows, budget.DSH_LOG = old_log, old_chat, old_dsh


def test_chat_side_rows_do_not_touch_game_cost():
    rows = [
        {"t": "10-30 20:00", "mod": "mind", "in": 1_000_000, "out": 0, "hit": 0},
        {"t": "10-30 20:00", "mod": "memory_judge_chat", "in": 1_000_000,
         "out": 0, "hit": 0, "side": "chat"},
    ]
    g, c = _with(rows, lambda: (budget.game_cost(now=NOW), budget.chat_cost(now=NOW)))
    assert abs(g - 1.0) < 1e-9, g          # 只有游戏侧那条
    assert abs(c - 1.0) < 1e-9, c          # 聊天侧那条进了 chat


def test_legacy_rows_without_side_still_classified_by_module():
    """旧日志没有 side 字段：已知聊天模块按 chat 记，其余按 game。"""
    rows = [
        {"t": "10-30 20:00", "mod": "humanize", "in": 1_000_000, "out": 0, "hit": 0},
        {"t": "10-30 20:00", "mod": "understand", "in": 1_000_000, "out": 0, "hit": 0},
    ]
    g, c = _with(rows, lambda: (budget.game_cost(now=NOW), budget.chat_cost(now=NOW)))
    assert abs(c - 1.0) < 1e-9, c
    assert abs(g - 1.0) < 1e-9, g


def test_total_does_not_double_count():
    rows = [{"t": "10-30 20:00", "mod": "memory_judge_chat", "in": 1_000_000,
             "out": 0, "hit": 0, "side": "chat"}]
    def go():
        g, c, d, spent = budget.total(now=NOW)
        return spent
    assert abs(_with(rows, go) - 1.0) < 1e-9


def test_usage_row_is_tagged_with_side():
    import importlib
    from aqi.core import llmcfg
    p = os.path.join(tempfile.mkdtemp(prefix="aqi-usage-"), "usage.jsonl")
    old = llmcfg.USAGE
    try:
        llmcfg.USAGE = p
        llmcfg.log_usage("memory_judge_chat", {"prompt_tokens": 10, "completion_tokens": 2,
                                              "prompt_cache_hit_tokens": 0}, side="chat")
        row = json.loads(open(p, encoding="utf-8").read().strip())
        assert row["side"] == "chat" and row["mod"] == "memory_judge_chat", row
    finally:
        llmcfg.USAGE = old


if __name__ == "__main__":
    test_chat_side_rows_do_not_touch_game_cost()
    test_legacy_rows_without_side_still_classified_by_module()
    test_total_does_not_double_count()
    test_usage_row_is_tagged_with_side()
    print("budget side tests ok")
