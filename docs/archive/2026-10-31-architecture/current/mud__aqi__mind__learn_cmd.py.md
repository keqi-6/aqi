# mud/aqi/mind/learn_cmd.py

> `aqi.mind.learn_cmd` · 53 行 · 状态 live · 最后提交 2026-10-28 02:00

在游戏里学命令：help <topic> → 语义理解 → 存成知识。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/learn_cmd.py:14 next_topic, mud/aqi/mind/learn_cmd.py:20 record, mud/aqi/mind/learn_cmd.py:38 known, mud/aqi/mind/learn_cmd.py:41 syntax, mud/aqi/mind/learn_cmd.py:45 restorative | prod |
| 12 | `save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/mind/learn_cmd.py:20 record | prod |
| 14 | `next_topic` | `()` | — | mud/aqi/mind/learn_cmd.py:11 load | mud/tests/test_core.py:657 test_learn_cmd | test-only |
| 20 | `record` | `(topic, raw)` | — | mud/aqi/mind/understand.py:217 parse, mud/aqi/mind/learn_cmd.py:11 load, mud/aqi/mind/learn_cmd.py:12 save, mud/aqi/memory/knowledge.py:14 add | mud/aqi/game/action_runner.py:55 run_commands, mud/tests/test_core.py:378 test_lessons | prod |
| 38 | `known` | `(topic)` | — | mud/aqi/mind/learn_cmd.py:11 load | mud/aqi/mind/learn_cmd.py:45 restorative | prod |
| 41 | `syntax` | `(topic)` | — | mud/aqi/mind/learn_cmd.py:11 load | — | dead |
| 45 | `restorative` | `()` | help 里明确说恢复/内力/气血的，才考虑用。 | mud/aqi/mind/learn_cmd.py:38 known, mud/aqi/mind/learn_cmd.py:11 load | — | dead |

## import

- `sys`   (L4)
- `time`   (L4)
- `aqi.core` runtime  (L6)
- `aqi.mind` understand  (L24)
- `aqi.memory` knowledge  (L31)