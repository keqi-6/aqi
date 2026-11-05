# mud/aqi/mind/explore.py

> `aqi.mind.explore` · 84 行 · 状态 live · 最后提交 2026-10-30 09:36

探索：已知的地方解决不了问题时，向未知走。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `load_map` | `()` | — | — | mud/aqi/mind/mapview.py:8 load, mud/aqi/mind/utility.py:88 considerations | prod |
| 19 | `visits` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/explore.py:22 visit, mud/aqi/mind/mapview.py:27 text, mud/aqi/mind/explore.py:35 novel_direction, mud/aqi/mind/utility.py:88 considerations | prod |
| 22 | `visit` | `(loc)` | — | mud/aqi/mind/explore.py:19 visits, mud/aqi/core/runtime.py:63 save | mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 28 | `unexplored` | `(map_data, loc)` | — | — | mud/aqi/mind/utility.py:88 considerations | prod |
| 35 | `novel_direction` | `(state, map_data)` | 没有未探索出口时：去最少去的相邻房间（新鲜感）。 | mud/aqi/mind/explore.py:19 visits | — | dead |
| 47 | `known_places` | `(kind)` | — | mud/aqi/world/places.py:78 load | mud/aqi2/tests/test_explore_places.py:12 test_known_places_reads_store, mud/aqi/mind/explore.py:66 search_needs | internal |
| 55 | `_reachable` | `(loc, places)` | 已知地点里，至少有一个从当前房间能规划出路线（不是“名字存在”）。 | mud/aqi/mind/route.py:53 steps | mud/aqi/mind/explore.py:66 search_needs | internal |
| 66 | `search_needs` | `(state, world)` | 哪件事"已知的地方解决不了"：只列具体缺的东西。 | mud/aqi/mind/explore.py:47 known_places, mud/aqi/mind/explore.py:55 _reachable | mud/aqi2/tests/test_explore_places.py:17 test_search_needs_does_not_ask_when_place_known, mud/aqi2/tests/test_explore_unreachable_bed.py:24 test_known_but_unreachable_bed_is_a_need, mud/aqi2/tests/test_explore_unreachable_bed.py:35 test_known_reachable_bed_is_not_a_need, mud/aqi/mind/explore.py:83 stuck | internal |
| 83 | `stuck` | `(state, world)` | — | mud/aqi/mind/explore.py:66 search_needs | mud/aqi/mind/utility.py:88 considerations, mud/tests/test_core.py:1017 test_stuck_need_aware, mud/tests/test_core.py:1039 test_explore | prod |

## import

- `sys`   (L6)
- `json`   (L6)
- `os`   (L6)
- `aqi.core` runtime  (L8)
- `aqi.core.num` num  (L9)
- `aqi.core.paths` rt  (L12)
- `aqi.world` places  (L50)
- `aqi.mind` route  (L60)