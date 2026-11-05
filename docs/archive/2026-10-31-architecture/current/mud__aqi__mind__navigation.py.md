# mud/aqi/mind/navigation.py

> `aqi.mind.navigation` · 182 行 · 状态 live · 最后提交 2026-10-30 06:53

看地图的时机：当前地点满足不了需求时，才找地点 + 规划路线。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `learned` | `()` | — | mud/aqi/world/places.py:78 load | mud/aqi/mind/navigation.py:81 places | prod |
| 16 | `learn` | `(kind, room)` | — | mud/aqi/world/places.py:93 learn | mud/aqi/mind/info.py:96 learn_bed, mud/aqi/game/action_runner.py:55 run_commands | prod |
| 20 | `find_item` | `(item, start, map_data)` | 记忆里哪间房地上有过这个物品，返回第一步路线。 | mud/aqi/world/map.py:24 load, mud/aqi/mind/route.py:53 steps, mud/aqi/mind/route.py:108 describe_steps | — | test-only |
| 44 | `norm_name` | `(x)` | — | — | mud/aqi/mind/navigation.py:47 find_npc | internal |
| 47 | `find_npc` | `(npc, start, map_data, world, fresh_only)` | 去记忆里上次见到这个 NPC 的房间；fresh_only 只认近期 observed。 | mud/aqi/world/map.py:24 load, mud/aqi/mind/route.py:53 steps, mud/aqi/mind/route.py:108 describe_steps, mud/aqi/mind/navigation.py:44 norm_name | mud/aqi2/tests/test_npc_provenance.py:15 test_fresh_npc_only | test-only |
| 81 | `places` | `(kind, start, map_data)` | 只认有证据的地点（fill 验证 / LLM 感知），不按房间名字猜。 | mud/aqi/world/map.py:24 load, mud/aqi/mind/plan.py:19 set, mud/aqi/mind/navigation.py:12 learned, mud/aqi/mind/route.py:53 steps, mud/aqi/mind/belief.py:53 info, mud/aqi/world/places.py:223 info, mud/aqi/mind/route.py:108 describe_steps | mud/aqi/mind/ops.py:36 _resolve, mud/aqi2/tests/test_place_sense.py:113 test_navigation_ignores_name_only_rooms, mud/aqi/mind/navigation.py:127 advise | prod |
| 112 | `_here_water_action` | `(how)` | 当前就在水源：fill 型水源要落到 hulu，不能裸喝（可能先喝到酒）。 | mud/aqi/body/containers.py:62 peek | mud/aqi/mind/navigation.py:127 advise | internal |
| 127 | `advise` | `(state, world)` | — | mud/aqi/mind/homeostasis.py:61 choose_need, mud/aqi/mind/info.py:63 known_water, mud/aqi/world/places.py:223 info, mud/aqi/mind/navigation.py:112 _here_water_action, mud/aqi/mind/navigation.py:81 places | mud/aqi2/tests/test_survival_local_water.py:11 test_local_water_source_is_visible, mud/aqi2/tests/test_needs_engine.py:15 _advise, mud/aqi2/tests/test_survival_local_water.py:29 _advise_at_fill_water, mud/aqi/game/refresh.py:5 context | prod |
| 159 | `_opt_text` | `(o)` | — | — | mud/aqi/mind/navigation.py:177 describe | internal |
| 177 | `describe` | `(adv)` | — | mud/aqi/mind/navigation.py:159 _opt_text | mud/aqi/game/refresh.py:5 context | prod |

## import

- `sys`   (L4)
- `time`   (L5)
- `aqi.core` runtime  (L7)
- `aqi.core.paths` MUD  (L8)
- `aqi.world` map  (L9)
- `aqi.world` places  (L13)
- `aqi.world` places  (L17)
- `aqi.mind` route  (L22)
- `aqi.mind` route  (L49)
- `aqi.mind` route  (L83)
- `aqi.mind` homeostasis  (L128)
- `json`   (L24)
- `aqi.body` containers  (L118)
- `aqi.mind` info  (L134)
- `aqi.mind` belief  (L96)
- `aqi.world` places  (L102)
- `aqi.world` places  (L136)