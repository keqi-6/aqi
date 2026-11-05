# mud/behavior_metrics.py

> `behavior_metrics` · 62 行 · 状态 entry · 最后提交 2026-10-30 04:50

行为评估：不靠感觉，给几个"像人"的指标。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `_rt` | `(name)` | — | — | mud/behavior_metrics.py:12 _rows | dead |
| 12 | `_rows` | `(n)` | — | mud/behavior_metrics.py:10 _rt | mud/behavior_metrics.py:18 compute | prod |
| 18 | `compute` | `()` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/world/map.py:24 load, mud/behavior_metrics.py:12 _rows, mud/aqi/mind/interview.py:7 snapshot | mud/behavior_metrics.py:56 report, mud/tests/test_core.py:941 test_metrics | prod |
| 56 | `report` | `()` | — | mud/behavior_metrics.py:18 compute | — | prod |

## import

- `sys`   (L4)
- `json`   (L4)
- `collections`   (L4)
- `aqi.core.paths` MUD  (L7)
- `aqi.core.paths` rt  (L7)
- `aqi.core` runtime  (L19)
- `aqi.world` map  (L28)
- `aqi.mind` interview  (L35)