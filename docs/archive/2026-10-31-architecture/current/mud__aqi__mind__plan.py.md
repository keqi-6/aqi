# mud/aqi/mind/plan.py

> `aqi.mind.plan` · 65 行 · 状态 live · 最后提交 2026-10-29 12:24

执行计划：选定一条已知路线后，按步骤走完，不再每步重新决策。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `_route_version` | `()` | 地图边的稳定版本；用于判断 plan 建立后路线是否已变。 | mud/aqi/world/map.py:24 load | mud/aqi/mind/plan.py:19 set | internal |
| 19 | `set` | `(world, steps, goal, need, target, origin, route_version, source)` | — | mud/aqi/mind/plan.py:63 clear, mud/aqi/mind/plan.py:9 _route_version | mud/aqi2/help.py:4 topics, mud/archive/memories_file.bak.py:7 _tok, mud/aqi/mind/frontier.py:4 exits, mud/aqi/mind/appraise.py:10 _rel, mud/aqi/body/effects.py:5 diff, mud/aqi/mind/route.py:13 _graph, mud/aqi2/tests/test_plan_authority.py:14 test_plan_set_marks_source, mud/aqi2/tests/test_chat_summary_scope.py:8 test_same_uid_two_keys_have_separate_buffers | prod |
| 32 | `valid` | `(world, location, map_version)` | plan 必须属于建立时的房间；旧 plan 无 origin 时保持兼容。 | mud/aqi/mind/plan.py:44 active | mud/aqi2/tests/test_plan_origin.py:8 test_plan_set_records_origin, mud/aqi2/tests/test_plan_origin.py:15 test_plan_invalid_after_location_change, mud/aqi/game/turn.py:20 take, mud/aqi2/tests/test_plan_authority.py:26 test_plan_advance_updates_origin, mud/aqi2/tests/test_plan_authority.py:35 test_plan_survives_map_growth, mud/aqi/game/reflexes.py:47 plan | prod |
| 44 | `active` | `(world)` | — | — | mud/aqi/game/turn.py:20 take, mud/aqi2/tests/test_plan_origin.py:21 test_turn_does_not_execute_cross_location_plan, mud/aqi/mind/plan.py:32 valid, mud/aqi2/tests/test_plan_turn.py:25 test_bad_exit_clears_plan, mud/aqi/game/reflexes.py:47 plan, mud/aqi2/tests/test_plan_authority.py:41 test_turn_clears_program_plan, mud/aqi/mind/workspace.py:96 _mud_candidates | prod |
| 48 | `next_step` | `(world)` | — | — | mud/aqi2/tests/test_plan_turn.py:8 test_plan_skips_llm_and_advances, mud/aqi2/tests/test_plan_authority.py:26 test_plan_advance_updates_origin, mud/aqi/game/turn.py:20 take, mud/aqi2/tests/test_plan_turn.py:39 test_plan_continues_across_rooms, mud/aqi/game/reflexes.py:47 plan, mud/aqi2/tests/test_plan_turn.py:70 test_dest_creates_plan_after_choice | prod |
| 53 | `advance` | `(world, location)` | — | mud/aqi/mind/plan.py:63 clear | mud/aqi2/tests/test_plan_authority.py:26 test_plan_advance_updates_origin, mud/aqi/game/reflexes.py:47 plan, mud/aqi/game/turn.py:20 take | prod |
| 63 | `clear` | `(world)` | — | — | mud/aqi/mind/plan.py:19 set, mud/aqi2/tests/test_plan_authority.py:20 test_plan_clear_is_tombstone, mud/aqi/mind/growth.py:19 note, mud/aqi/game/turn.py:20 take, mud/aqi/game/reflexes.py:47 plan, mud/aqi/mind/plan.py:53 advance | prod |

## import

- `hashlib`   (L6)
- `os`   (L6)
- `time`   (L6)
- `aqi.world` map  (L12)