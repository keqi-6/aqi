# mud/aqi/game/feedback_learning.py

> `aqi.game.feedback_learning` · 27 行 · 状态 live · 最后提交 2026-10-30 05:22

从逐条命令回显学习房间能力/睡眠事实；不推断源码规则。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `learn_results` | `(world, results, loc)` | — | mud/aqi/world/places.py:233 set_here, mud/aqi/world/places.py:93 learn, mud/aqi/world/places.py:238 clear_here, mud/aqi/world/places.py:175 forget | mud/aqi2/tests/test_water_facts.py:114 test_feedback_learning_fill_failure_does_not_invalidate_the_fact, mud/aqi2/tests/test_water_facts.py:130 test_both_writers_fill_failure_keeps_fact, mud/brain.py:256 _record, mud/tests/test_core.py:804 test_feedback_learning | prod |

## import

- `time`   (L2)
- `aqi.world` places  (L7)