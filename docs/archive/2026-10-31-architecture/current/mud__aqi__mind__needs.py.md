# mud/aqi/mind/needs.py

> `aqi.mind.needs` · 89 行 · 状态 live · 最后提交 2026-10-28 06:46

需求层级：马斯洛 + 这个游戏的补丁。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 21 | `_clamp` | `(x)` | — | — | mud/aqi/mind/needs.py:23 assess | prod |
| 23 | `assess` | `(world, state)` | — | mud/aqi/mind/needs.py:21 _clamp | mud/aqi/game/refresh.py:5 context, mud/aqi/mind/needs.py:76 weight_for, mud/tests/test_core.py:863 test_needs | prod |
| 55 | `satisfy` | `(key, amount)` | 记录一次满足；同类需求短时间内的边际效用会下降。 | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 68 | `satiation` | `(key)` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/utility.py:20 _sat | prod |
| 76 | `weight_for` | `(cons, world, state)` | 给效用里的需求项乘层级权重（只压非主导层，不硬删）。 | mud/aqi/mind/needs.py:23 assess | mud/aqi/mind/utility.py:88 considerations | prod |

## import

- `sys`   (L9)
- `aqi.core.num` num  (L10)
- `aqi.core` runtime  (L57)
- `time`   (L58)
- `aqi.core` runtime  (L69)
- `time`   (L70)