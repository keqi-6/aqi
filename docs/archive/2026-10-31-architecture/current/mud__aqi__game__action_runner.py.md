# mud/aqi/game/action_runner.py

> `aqi.game.action_runner` · 233 行 · 状态 live · 最后提交 2026-10-30 04:30

执行一批命令：只负责发送、解析回显副作用、观察结束状态。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `_record_npc_hint` | `(world, nu, place)` | NPC 的回答是“听说”，不是地图事实；只记候选，不写 places。 | — | mud/aqi2/tests/test_npc_water_hint.py:18 test_npc_water_answer_does_not_write_place, mud/aqi2/tests/test_npc_water_hint.py:28 test_npc_hint_keeps_place_empty_when_missing, mud/aqi2/tests/test_npc_water_hint.py:34 test_npc_non_water_answer_ignored, mud/aqi/game/action_runner.py:55 run_commands | internal |
| 20 | `_needs_full` | `(cmd)` | — | — | mud/aqi/game/action_runner.py:55 run_commands | internal |
| 24 | `_apply_confirmed` | `(results, conf)` | 把已确认的结果贴回同一回合里对应的 pending 条目（按字段+时间）。 | — | mud/aqi/game/action_runner.py:55 run_commands | internal |
| 39 | `_baseline_with_confirmed` | `(prev, conf)` | 后一条命令的 judge 基线要补上已确认的效果，避免抢前一条的 delta。 | — | mud/aqi/game/action_runner.py:55 run_commands | internal |
| 55 | `run_commands` | `(cmds, st, world, send, observe)` | — | mud/aqi/game/action_runner.py:20 _needs_full, mud/aqi/game/learning.py:164 confirm_pending, mud/aqi/game/action_runner.py:24 _apply_confirmed, mud/aqi/game/action_runner.py:39 _baseline_with_confirmed, mud/aqi/game/result.py:119 judge, mud/aqi/game/learning.py:137 effect_field, mud/aqi/game/learning.py:143 queue_confirm, mud/aqi/game/learning.py:109 learn_trade | mud/aqi2/tests/test_action_runner.py:7 test_absent_ask_stops_following, mud/aqi2/tests/test_habit_learning.py:7 test_survival_success_learns_habit, mud/aqi2/tests/test_action_runner.py:20 test_open_gate_writes_ttl, mud/aqi2/tests/test_habit_plain_drink.py:28 test_successful_plain_drink_learns, mud/aqi2/tests/test_action_runner.py:36 test_move_observation_not_full_drink_full, mud/aqi2/tests/test_memory_write.py:43 test_action_runner_keeps_known, mud/aqi2/tests/test_per_command_loc.py:56 test_run_commands_attaches_per_command_loc, mud/aqi2/tests/test_pending_confirm.py:59 test_run_commands_marks_pending_when_body_not_fresh | prod |

## import

- `re`   (L2)
- `aqi.game.result` judge  (L56)
- `aqi.game.learning` confirm_pending  (L68)
- `aqi.game.learning` learn_trade  (L91)
- `aqi.body` containers  (L190)
- `aqi.game.learning` confirm_pending  (L210)
- `aqi.game.learning` effect_field  (L82)
- `aqi.game.learning` queue_confirm  (L82)
- `aqi.mind` habits  (L98)
- `aqi.world` map  (L114)
- `aqi.mind` jqexp  (L126)
- `aqi.mind` learn_cmd  (L132)
- `aqi.mind` progress  (L135)
- `aqi.social` npc_ask  (L146)
- `aqi.memory` actions  (L201)
- `aqi.game.learning` PENDING_CONFIRM  (L224)
- `aqi.mind` guidance  (L150)
- `aqi.mind` understand  (L157)
- `aqi.mind` navigation  (L157)
- `aqi.mind` info  (L168)
- `aqi.mind` info  (L181)