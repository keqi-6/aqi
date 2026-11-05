# mud/aqi/mind/automations.py

> `aqi.mind.automations` · 56 行 · 状态 live · 最后提交 2026-10-29 02:33

自动化触发（airi 的 automation）：静默、时间、观察，产出"通知"而不是直接行动。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `_load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/automations.py:21 check | prod |
| 21 | `check` | `(state, world, now)` | — | mud/aqi/mind/automations.py:16 _load, mud/bus.py:62 recent, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_visibility_inner.py:29 test_automations_ignores_private, mud/aqi/game/refresh.py:5 context | prod |
| 48 | `push` | `(world, notes)` | — | mud/bus.py:51 push | mud/aqi/game/refresh.py:5 context | prod |

## import

- `sys`   (L4)
- `time`   (L4)
- `aqi.core` runtime  (L6)
- `bus`   (L24)
- `bus`   (L54)