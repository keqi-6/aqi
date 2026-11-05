# mud/aqi/game/learning.py

> `aqi.game.learning` · 400 行 · 状态 live · 最后提交 2026-10-30 09:43

动作后的学习：只把可观测结果写回世界/技能，不做决策。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `supply_evidence` | `(cmds, allout)` | 按游戏显式文本给 fill/drink 三态：ok / not_water / unknown / none。 | — | mud/aqi/game/learning.py:49 learn_supply | internal |
| 35 | `_cmd_loc` | `(results, cmds, cmd_name, fallback)` | R1：找 cmd_name 那次执行后的房间；没有逐命令信息就退回 fallback。 | — | mud/aqi/game/learning.py:49 learn_supply | internal |
| 49 | `learn_supply` | `(world, st, before, cmds, allout, results)` | 从 fill/drink/get 的真实结果学习水源、食物点；unknown 不改事实。 | mud/aqi/game/learning.py:11 supply_evidence, mud/aqi/game/learning.py:35 _cmd_loc, mud/aqi/body/containers.py:56 mark_empty, mud/aqi/world/places.py:238 clear_here, mud/aqi/world/places.py:160 mark_fill_failed, mud/aqi/mind/info.py:39 reset, mud/aqi/world/places.py:233 set_here, mud/aqi/world/places.py:93 learn | mud/aqi2/tests/test_supply_learning.py:21 _run, mud/aqi2/tests/test_per_command_loc.py:39 test_learn_supply_credits_the_fill_room_not_batch_end, mud/aqi2/tests/test_per_command_loc.py:76 test_learn_supply_falls_back_without_results, mud/aqi2/tests/test_water_facts.py:130 test_both_writers_fill_failure_keeps_fact, mud/brain.py:256 _record, mud/tests/test_core.py:1824 test_learn_supply | prod |
| 109 | `learn_trade` | `(world, before, after, cmd)` | 只记录可观察的现金前后差；没有变化/不可解析就不写。 | mud/aqi/body/parse.py:110 cash_value | mud/aqi2/tests/test_trade.py:14 test_learn_trade_delta, mud/aqi/game/action_runner.py:55 run_commands | prod |
| 137 | `effect_field` | `(cmd)` | 这条命令影响身体哪个字段；只认喝/吃，不猜别的。 | — | mud/aqi/game/action_runner.py:55 run_commands, mud/aqi/game/learning.py:143 queue_confirm | prod |
| 143 | `queue_confirm` | `(world, cmd, before, now)` | 当轮没有可判 delta：记下动作前的字段值，等下一帧新鲜观测。 | mud/aqi/game/learning.py:137 effect_field | mud/aqi/game/action_runner.py:55 run_commands, mud/aqi2/tests/test_pending_confirm.py:164 test_next_fresh_observation_confirms_and_learns_once, mud/aqi2/tests/test_pending_confirm.py:188 test_fresh_body_without_delta_stays_unknown, mud/aqi2/tests/test_pending_confirm.py:200 test_expired_pending_is_dropped, mud/aqi2/tests/test_pending_confirm.py:212 test_same_field_keeps_latest_pending | prod |
| 164 | `confirm_pending` | `(world, st, now)` | 下一帧新鲜观测到了：按字段 delta 确认 pending；不写假成功。 | mud/aqi/memory/actions.py:24 note, mud/aqi/memory/facade.py:119 remember_action | mud/aqi/game/action_runner.py:55 run_commands, mud/aqi2/tests/test_pending_confirm.py:164 test_next_fresh_observation_confirms_and_learns_once, mud/brain.py:167 _observe_ctx, mud/aqi2/tests/test_pending_confirm.py:188 test_fresh_body_without_delta_stays_unknown, mud/aqi2/tests/test_pending_confirm.py:200 test_expired_pending_is_dropped, mud/aqi2/tests/test_pending_confirm.py:212 test_same_field_keeps_latest_pending | prod |
| 219 | `_consume_pending_move` | `(world, loc, now)` | 上一轮没等到落地的特殊移动（climb 有 busy 延迟），这一轮观测到换房才落边。 | — | mud/aqi/game/learning.py:246 learn_move | internal |
| 246 | `learn_move` | `(world, st, before, cmds)` | 从一次真实移动学习房间/方向/地图边。 | mud/aqi/game/learning.py:219 _consume_pending_move, mud/aqi/body/canon.py:17 canon | mud/aqi2/tests/test_special_exit.py:22 test_learn_move_records_full_special_command, mud/aqi2/tests/test_learn_move_pending.py:30 test_delayed_climb_records_pending_not_edge, mud/aqi2/tests/test_learn_move_pending.py:44 test_pending_consumed_when_next_observation_moves, mud/aqi2/tests/test_learn_move_pending.py:58 test_pending_expires_without_moving, mud/aqi2/tests/test_learn_move_pending.py:71 test_non_move_does_not_create_pending, mud/brain.py:256 _record | prod |
| 278 | `learn_appraisal` | `(world, results, turn_ok, progress_ok)` | 动作结果→情绪：只按 outcome，不按具体命令/词表。 | mud/aqi/social/affect.py:50 feel | mud/aqi2/tests/test_needs_appraisal.py:29 test_appraisal_outcome_only, mud/brain.py:256 _record | prod |
| 296 | `_verb` | `(c)` | — | — | mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 299 | `learn_action_effects` | `(world, st, before, ok, cmds, allout, progress_ok, results)` | 成功/失败带来的行为、教训、意图进展、饱足、饮水收益。 | mud/aqi/mind/intentions.py:172 current, mud/aqi/mind/behavior.py:41 record, mud/aqi/memory/lessons.py:19 record, mud/aqi/game/learning.py:296 _verb, mud/aqi/mind/intentions.py:213 fail, mud/aqi/mind/outcome.py:18 learn_food, mud/aqi/mind/outcome.py:59 progress_toward, mud/aqi/mind/intentions.py:187 touch | mud/aqi2/tests/test_learn_unknown_drink.py:17 _run, mud/aqi2/tests/test_needs_appraisal.py:47 test_fill_does_not_satisfy_body_water, mud/brain.py:256 _record, mud/tests/test_core.py:789 test_multi_command_no_effect | prod |

## import

- `re`   (L2)
- `time`   (L3)
- `aqi.memory` facade  (L4)
- `aqi.body` canon  (L248)
- `aqi.mind` worldmap  (L249)
- `aqi.world` places  (L72)
- `aqi.world` places  (L99)
- `aqi.body` parse  (L112)
- `aqi.mind` worldmap  (L239)
- `aqi.social` affect  (L281)
- `aqi.mind` intentions  (L336)
- `aqi.mind` outcome  (L336)
- `aqi.mind` needs  (L353)
- `aqi.mind` explore  (L397)
- `aqi.body` containers  (L66)
- `aqi.mind` info  (L82)
- `aqi.world` places  (L88)
- `aqi.memory` actions  (L201)
- `aqi.mind` behavior  (L310)
- `aqi.mind` intentions  (L310)
- `aqi.memory` lessons  (L319)
- `aqi.mind` intentions  (L321)
- `aqi.mind` outcome  (L331)
- `aqi.body` containers  (L383)
- `aqi.mind` effects  (L392)
- `aqi.mind` info  (L92)