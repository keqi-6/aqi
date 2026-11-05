# mud/aqi/mind/chain.py

> `aqi.mind.chain` · 99 行 · 状态 entry · 最后提交 2026-10-30 04:50

资源链推理：目标 → 需要什么 → 有什么办法。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `_map` | `()` | — | mud/aqi/world/map.py:24 load | mud/aqi/mind/chain.py:22 _rooms_with | internal |
| 16 | `_kb` | `(q, k)` | — | mud/aqi/memory/knowledge.py:22 search | — | dead |
| 22 | `_rooms_with` | `(word)` | 她走过的、地上有某样东西的房间。 | mud/aqi/mind/chain.py:12 _map | mud/aqi/mind/chain.py:31 means | internal |
| 31 | `means` | `(goal, world)` | 返回 [{how, where, why, ready}]，按可行性排序。 | mud/aqi/mind/chain.py:22 _rooms_with, mud/aqi/world/places.py:209 known, mud/aqi/world/places.py:223 info | mud/plugins/drives_policy/main.py:3 on_observe, mud/aqi2/tests/test_chain_places.py:10 test_water_uses_places_not_hardcoded, mud/aqi2/tests/test_chain_places.py:20 test_sleep_uses_places, mud/aqi/mind/chain.py:85 describe, mud/tests/test_core.py:107 test_chain | prod |
| 85 | `describe` | `(goal, world)` | — | mud/aqi/mind/chain.py:31 means | mud/tests/test_core.py:107 test_chain | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `json`   (L9)
- `aqi.world` map  (L10)
- `aqi.core.paths` rt  (L96)
- `aqi.memory` knowledge  (L18)
- `aqi.world` places  (L55)
- `aqi.world` places  (L77)