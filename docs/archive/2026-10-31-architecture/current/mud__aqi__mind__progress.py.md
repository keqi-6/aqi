# mud/aqi/mind/progress.py

> `aqi.mind.progress` · 48 行 · 状态 live · 最后提交 2026-10-29 07:41

成长：先看清自己，再找师父；只在被攻击时自卫。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `_load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/progress.py:14 scan_due, mud/aqi/mind/progress.py:18 mark_scan | prod |
| 12 | `_save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/mind/progress.py:18 mark_scan | prod |
| 14 | `scan_due` | `()` | — | mud/aqi/mind/progress.py:11 _load | mud/aqi/mind/progress.py:25 opportunities | internal |
| 18 | `mark_scan` | `()` | — | mud/aqi/mind/progress.py:11 _load, mud/aqi/mind/progress.py:12 _save | mud/aqi/game/action_runner.py:55 run_commands | prod |
| 21 | `fighting` | `(state)` | — | — | mud/aqi/mind/progress.py:25 opportunities | internal |
| 25 | `opportunities` | `(state, world)` | — | mud/aqi/mind/progress.py:21 fighting, mud/aqi/mind/progress.py:14 scan_due, mud/aqi/social/npc_ask.py:90 tried | mud/aqi2/tests/test_progress_no_guess_attacker.py:9 test_fighting_does_not_kill_first_npc | prod |

## import

- `sys`   (L4)
- `time`   (L4)
- `aqi.core` runtime  (L6)
- `aqi.core.num` num  (L7)
- `aqi.social` npc_ask  (L40)