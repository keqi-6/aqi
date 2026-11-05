# mud/aqi2/persist.py

> `aqi2.persist` · 243 行 · 状态 live · 最后提交 2026-10-30 04:00

Observation → `world.last_state` 的持久化。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 20 | `_ints` | `(parsed, keys)` | — | — | mud/aqi2/persist.py:29 _merge_last_state, mud/aqi2/persist.py:153 _success | internal |
| 29 | `_merge_last_state` | `(st, obs)` | 把一条 Observation 合并进 last_state；返回新 dict。 | mud/aqi2/persist.py:20 _ints, mud/aqi2/persist.py:172 _status, mud/aqi2/persist.py:153 _success, mud/aqi/body/state.py:10 stamp | mud/aqi2/tests/test_inventory_counts.py:37 test_merge_keeps_counts_in_last_state, mud/aqi2/persist.py:191 record | internal |
| 153 | `_success` | `(cmd, p, obs, status, raw)` | 一次观测是否足以称为“看到了”。空 raw / 只有噪声都不算。 | mud/aqi2/persist.py:20 _ints | mud/aqi2/persist.py:29 _merge_last_state | internal |
| 172 | `_status` | `(obs)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi2/persist.py:29 _merge_last_state | prod |
| 183 | `current` | `()` | 当前 world.last_state（只读）；动作前后对比用。 | mud/aqi/core/runtime.py:50 load | mud/aqi2/loop.py:108 current | prod |
| 191 | `record` | `(obs, source, merge_map)` | 把一条 Observation 写入 world；返回更新后的 world。 | mud/aqi2/persist.py:29 _merge_last_state, mud/aqi/world/map.py:460 merge_localmap, mud/aqi/core/runtime.py:76 update | mud/aqi2/tests/test_persist.py:34 test_look, mud/aqi2/tests/test_persist.py:48 test_hp_and_inventory, mud/aqi2/tests/test_persist.py:62 test_jq_score_time, mud/aqi2/tests/test_persist.py:80 test_jq_does_not_refresh_body_age, mud/aqi2/tests/test_observe_full.py:83 test_parse_status_and_raw, mud/aqi2/tests/test_persist.py:94 test_help_cache_and_command_log, mud/aqi2/tests/test_persist.py:108 test_error_does_not_clear, mud/aqi2/tests/test_persist.py:131 test_empty_look_does_not_refresh_observed_at | prod |
| 201 | `_fn` | `(world)` | — | — | — | internal |

## import

- `time`   (L8)
- `aqi.core` runtime  (L10)
- `aqi.body` state  (L11)
- `aqi.world.map` merge_localmap  (L237)