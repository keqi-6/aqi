# mud/aqi/mind/follow.py

> `aqi.mind.follow` · 28 行 · 状态 live · 最后提交 2026-10-28 03:18

持续动作：跟随某人时，她处于"跟着走"状态。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `active` | `(world)` | — | — | mud/aqi/game/reflexes.py:8 follow, mud/aqi/mind/follow.py:22 should_stop, mud/tests/test_core.py:1243 test_follow_state | prod |
| 14 | `start` | `(world, target)` | — | — | mud/aqi/game/progress.py:4 record_progress, mud/tests/test_core.py:1243 test_follow_state | prod |
| 18 | `stop` | `(world, why)` | — | — | mud/aqi/game/reflexes.py:8 follow, mud/aqi/mind/growth.py:19 note, mud/tests/test_core.py:1243 test_follow_state | prod |
| 22 | `should_stop` | `(world, quest)` | — | mud/aqi/mind/follow.py:10 active | mud/aqi/game/reflexes.py:8 follow, mud/tests/test_core.py:1243 test_follow_state | prod |

## import

- `sys`   (L5)
- `time`   (L5)