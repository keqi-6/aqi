# mud/aqi2/learn.py

> `aqi2.learn` · 31 行 · 状态 live · 最后提交 2026-10-28 14:18

动作/help 学习：只写可判定的动作；未知成败不写失败。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `record_action` | `(result, raw)` | — | mud/aqi/memory/actions.py:24 note | mud/aqi2/tests/test_action_learning.py:39 test_learning_only_known, mud/aqi2/loop.py:112 one_tick | prod |
| 18 | `record_help` | `(cmd, raw)` | — | mud/aqi/memory/actions.py:47 learn_help | mud/aqi2/tests/test_action_learning.py:39 test_learning_only_known | test-only |
| 27 | `known_summary` | `(n)` | — | mud/aqi/memory/actions.py:57 brief | — | dead |

## import

- `aqi.memory` actions  (L6)