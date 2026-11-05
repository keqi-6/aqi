# mud/aqi/mind/drives.py

> `aqi.mind.drives` · 128 行 · 状态 live · 最后提交 2026-10-28 04:21

她的内在需求：曲线按"人的感受"设计，不是线性。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `_logistic` | `(x, mid, k)` | — | — | mud/aqi/mind/drives.py:16 compute | internal |
| 14 | `_clamp` | `(x)` | — | — | mud/aqi/mind/drives.py:16 compute | prod |
| 16 | `compute` | `(state, world, now)` | — | mud/aqi/mind/drives.py:14 _clamp, mud/aqi/mind/drives.py:11 _logistic, mud/aqi/memory/skills.py:16 _all, mud/aqi/core/runtime.py:50 load, mud/bus.py:62 recent | mud/plugins/drives_policy/main.py:3 on_observe, mud/aqi2/loop.py:112 one_tick, mud/tests/test_core.py:191 test_drives_curiosity, mud/tests/test_core.py:200 test_drives, mud/tests/test_core.py:1373 test_social_bridge | prod |

## import

- `math`   (L7)
- `time`   (L7)
- `datetime` datetime  (L8)
- `zoneinfo` ZoneInfo  (L9)
- `aqi.memory` skills  (L52)
- `aqi.core` runtime  (L61)
- `aqi.core` runtime  (L99)
- `bus`   (L68)
- `bus`   (L106)