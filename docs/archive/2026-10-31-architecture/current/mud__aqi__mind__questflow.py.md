# mud/aqi/mind/questflow.py

> `aqi.mind.questflow` · 20 行 · 状态 live · 最后提交 2026-10-28 04:27

任务推进：jq 一步做完后，先回 jq 看下一步/复命，而不是重复做同一步。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 5 | `pending` | `(world)` | — | — | mud/tests/test_core.py:1287 test_questflow | prod |
| 8 | `note_action` | `(world, action)` | — | — | mud/aqi/game/progress.py:4 record_progress, mud/tests/test_core.py:1287 test_questflow | prod |
| 14 | `clear` | `(world)` | — | — | mud/aqi/game/refresh.py:161 quest, mud/tests/test_core.py:1287 test_questflow | prod |
| 19 | `same` | `(a, b)` | — | — | mud/aqi/game/progress.py:4 record_progress, mud/aqi/game/refresh.py:161 quest, mud/tests/test_core.py:1287 test_questflow | prod |

## import

- `sys`   (L2)
- `time`   (L2)