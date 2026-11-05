# mud/aqi/mind/belief.py

> `aqi.mind.belief` · 129 行 · 状态 live · 最后提交 2026-10-29 12:10

信念：带置信度和时间的记忆（统一走 store，不再单独维护 belief.json）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 19 | `_row` | `(text)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi/mind/belief.py:38 observe, mud/aqi/mind/belief.py:53 info, mud/aqi/mind/belief.py:70 landmark, mud/aqi/mind/belief.py:75 note_landmark | internal |
| 33 | `_decay` | `(ts, half_days)` | — | — | mud/aqi/mind/belief.py:53 info | prod |
| 38 | `observe` | `(kind, key, n)` | — | mud/aqi/mind/belief.py:19 _row, mud/aqi/core/store.py:184 set_meta, mud/aqi/memory/facade.py:74 put | mud/plugins/worldmap_memory/main.py:3 on_observe, mud/aqi2/tests/test_belief_store.py:11 test_observe_accumulates_and_info_decays, mud/aqi/game/refresh.py:5 context, mud/aqi/mind/worldmap.py:152 see_room, mud/tests/test_core.py:726 test_belief | prod |
| 53 | `info` | `(kind, key)` | — | mud/aqi/mind/belief.py:19 _row, mud/aqi/mind/belief.py:33 _decay | mud/aqi2/tests/test_belief_store.py:11 test_observe_accumulates_and_info_decays, mud/aqi/mind/belief.py:65 stale, mud/aqi/mind/navigation.py:81 places, mud/aqi/mind/belief.py:107 scent, mud/tests/test_core.py:726 test_belief | prod |
| 65 | `stale` | `(kind, key, hours)` | — | mud/aqi/mind/belief.py:53 info | mud/tests/test_core.py:726 test_belief | test-only |
| 70 | `landmark` | `()` | — | mud/aqi/mind/belief.py:19 _row | mud/aqi2/tests/test_belief_store.py:19 test_landmark_roundtrip | test-only |
| 75 | `note_landmark` | `(room)` | — | mud/aqi/mind/belief.py:19 _row, mud/aqi/core/store.py:184 set_meta, mud/aqi/memory/facade.py:74 put | mud/aqi2/tests/test_belief_store.py:19 test_landmark_roundtrip, mud/aqi/mind/worldmap.py:152 see_room | prod |
| 88 | `_load` | `()` | 兼容旧调用：返回 {key: {n, ts}}（含 landmark）。低频，不用于热路径。 | mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_belief_store.py:24 test_load_compat_shape | prod |
| 102 | `_save` | `(_d)` | 兼容旧调用：信念逐条写 store，不再整表保存。 | — | — | prod |
| 107 | `scent` | `(state, world)` | 给当前未知方向打"信息气味"分：目的地像不像我要找的地方。 | mud/aqi/world/map.py:24 load, mud/aqi/mind/belief.py:53 info | mud/aqi/mind/info.py:112 choose | prod |

## import

- `json`   (L7)
- `sys`   (L8)
- `time`   (L9)
- `aqi.core` store  (L12)
- `aqi.memory` facade  (L13)
- `aqi.world` map  (L109)