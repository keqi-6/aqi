# mud/aqi/game/turn.py

> `aqi.game.turn` · 144 行 · 状态 live · 最后提交 2026-10-30 09:31

一回合：LLM 选择 → 清理命令 → 建立计划 → 执行 → 判定。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 5 | `turn_status` | `(results)` | 整轮是否“没有已知失败” + 是否至少有一动作被证实推进。 | — | mud/aqi2/tests/test_turn_status.py:7 test_two_level_status, mud/aqi2/tests/test_turn_status.py:14 test_all_fail_and_all_ok, mud/aqi2/tests/test_turn_status.py:21 test_unknown_is_not_failure, mud/aqi/game/turn.py:20 take, mud/brain.py:256 _record | prod |
| 20 | `take` | `(st, world, drv, pending, hint, heard, pathmem, send, observe)` | — | mud/aqi/mind/plan.py:63 clear, mud/aqi/mind/plan.py:44 active, mud/aqi/mind/plan.py:32 valid, mud/aqi/mind/plan.py:48 next_step, mud/aqi/world/map.py:103 step_usable, mud/aqi/world/map.py:24 load, mud/aqi/mind/mind.py:205 decide, mud/aqi2/context.py:32 _route | mud/aqi2/tests/test_plan_turn.py:8 test_plan_skips_llm_and_advances, mud/aqi2/tests/test_plan_origin.py:21 test_turn_does_not_execute_cross_location_plan, mud/aqi2/tests/test_plan_turn.py:25 test_bad_exit_clears_plan, mud/aqi2/tests/test_quest_route.py:28 test_turn_creates_plan_only_after_choice, mud/aqi2/tests/test_plan_turn.py:39 test_plan_continues_across_rooms, mud/aqi2/tests/test_plan_authority.py:41 test_turn_clears_program_plan, mud/aqi2/tests/test_plan_turn.py:56 test_dest_plan_survives_unknown_result_if_moved, mud/aqi2/tests/test_plan_authority.py:58 test_turn_dest_creates_mind_plan | prod |
| 69 | `_drop` | `(kind, text)` | — | — | mud/aqi/game/turn.py:20 take | prod |

## import

- `re`   (L2)
- `time`   (L2)
- `aqi.mind` mind  (L21)
- `aqi.mind` plan  (L21)
- `aqi.game.commands` sanitize  (L22)
- `aqi.game.action_runner` run_commands  (L23)
- `aqi.game.result` judge  (L24)
- `bus`   (L25)
- `aqi.core.envelope` Envelope  (L66)
- `aqi.core.router` route  (L67)
- `aqi.world` map  (L37)
- `aqi.mind` route  (L87)