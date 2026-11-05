# mud/aqi/mind/outcome.py

> `aqi.mind.outcome` · 82 行 · 状态 live · 最后提交 2026-10-28 07:54

预期结果：做这个动作，世界大概会变成什么样；离目标更近多少。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `_r` | `(state, k)` | — | — | mud/aqi/mind/outcome.py:52 deficit | prod |
| 14 | `food_gain` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/outcome.py:28 predict | internal |
| 18 | `learn_food` | `(before, after, n)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 28 | `predict` | `(cmd, state, world)` | — | mud/aqi/body/containers.py:90 sip_gain, mud/aqi/mind/outcome.py:14 food_gain, mud/aqi/world/map.py:24 load | mud/aqi/mind/outcome.py:59 progress_toward | prod |
| 52 | `deficit` | `(state, world)` | — | mud/aqi/mind/outcome.py:9 _r | mud/aqi/mind/outcome.py:59 progress_toward | internal |
| 59 | `progress_toward` | `(cmd, state, world, intention)` | 预估这一步让"缺口/距离目标"改善多少（0~1）。 | mud/aqi/mind/outcome.py:28 predict, mud/aqi/mind/outcome.py:52 deficit, mud/aqi/mind/route.py:33 path | mud/aqi/mind/utility.py:88 considerations, mud/aqi/game/learning.py:299 learn_action_effects, mud/tests/test_core.py:986 test_intentions | prod |

## import

- `sys`   (L4)
- `aqi.core` runtime  (L6)
- `aqi.world` map  (L7)
- `aqi.body` containers  (L33)
- `aqi.mind` route  (L73)
- `json`   (L45)
- `os`   (L45)