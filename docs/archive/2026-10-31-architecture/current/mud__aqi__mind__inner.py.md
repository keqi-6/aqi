# mud/aqi/mind/inner.py

> `aqi.mind.inner` · 83 行 · 状态 entry · 最后提交 2026-10-29 02:33

内心 tick：不调模型，把"时间感/惦记/状态变化"写成连续的想法。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/inner.py:13 recent, mud/aqi/mind/inner.py:29 tick, mud/aqi/mind/inner.py:79 mark_action | prod |
| 13 | `recent` | `(n)` | — | mud/aqi/mind/inner.py:10 load | mud/aqi/game/refresh.py:5 context, mud/aqi/mind/selfstate.py:235 tick, mud/tests/test_core.py:387 test_inner | prod |
| 16 | `_push` | `(d, text, min_gap)` | — | — | mud/aqi/mind/inner.py:29 tick | internal |
| 24 | `_ratio` | `(st, k)` | — | — | mud/aqi/mind/inner.py:29 tick | prod |
| 29 | `tick` | `(state, world)` | — | mud/aqi/mind/inner.py:10 load, mud/aqi/mind/inner.py:16 _push, mud/aqi/mind/inner.py:24 _ratio, mud/aqi/mind/intentions.py:172 current, mud/bus.py:62 recent, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_visibility_inner.py:16 test_inner_ignores_private, mud/tests/test_core.py:387 test_inner | prod |
| 79 | `mark_action` | `()` | — | mud/aqi/mind/inner.py:10 load, mud/aqi/core/runtime.py:63 save | mud/brain.py:256 _record | prod |

## import

- `sys`   (L4)
- `time`   (L4)
- `aqi.core` runtime  (L6)
- `aqi.mind` intentions  (L53)
- `bus`   (L64)