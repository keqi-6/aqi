# mud/brain.py

> `brain` · 459 行 · 状态 entry · 最后提交 2026-10-30 09:43

阿栖 v4：模型读状态 → 动作 → 模型判断因果 → 学习「动作→效果」技能表。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 29 | `load_commands` | `()` | — | — | — | internal |
| 40 | `llm` | `(sys, user, temp, mx)` | — | mud/aqi/core/llmcfg.py:57 ask_system | — | prod |
| 47 | `_log_usage` | `(mod, u)` | — | — | — | dead |
| 57 | `jload` | `(p, d)` | — | mud/aqi/core/runtime.py:50 load | mud/brain.py:416 main | internal |
| 62 | `jsave` | `(p, o)` | — | mud/aqi/core/runtime.py:63 save | mud/brain.py:256 _record | internal |
| 66 | `_ts_state` | `(st)` | — | — | mud/brain.py:74 _merge_world | internal |
| 74 | `_merge_world` | `(cur, fresh)` | brain 只写自己这一回合的字段；不整文件覆盖别的写者。 | mud/brain.py:66 _ts_state | mud/aqi2/tests/test_world_merge.py:11 test_merge_keeps_newer_external_fields, mud/aqi2/tests/test_single_driver.py:24 test_world_merge_preserves_external, mud/brain.py:101 _save_world | internal |
| 101 | `_save_world` | `(world)` | — | mud/aqi/core/runtime.py:76 update, mud/brain.py:74 _merge_world | mud/aqi2/tests/test_world_merge.py:37 test_save_world_does_not_drop_concurrent_update, mud/brain.py:256 _record, mud/brain.py:416 main | internal |
| 105 | `tail` | `(n)` | — | — | — | prod |
| 109 | `send` | `(c)` | — | — | — | prod |
| 114 | `send_wait` | `(cmd, timeout)` | 发命令并等提示符 '>' 出现，确保拿到完整一帧。 | — | mud/brain.py:144 read_jq | prod |
| 127 | `observe` | `(full)` | — | — | mud/brain.py:167 _observe_ctx, mud/brain.py:215 _decide, mud/tests/test_core.py:1915 test_observe_room_isolation | prod |
| 136 | `Skills.record` | `(self, action, effect, ok)` | — | mud/aqi/memory/skills.py:29 record | — | prod |
| 140 | `Skills.d` | `(self)` | — | mud/aqi/memory/skills.py:16 _all | — | hook |
| 144 | `read_jq` | `()` | 游戏自己的任务提示（它会把该做的事写在括号里）。 | mud/brain.py:114 send_wait, mud/aqi/mind/hint.py:8 clean | mud/aqi/game/refresh.py:161 quest | prod |
| 167 | `_observe_ctx` | `(world, skills)` | — | mud/brain.py:127 observe, mud/aqi/game/learning.py:164 confirm_pending, mud/aqi/mind/status.py:27 snapshot, mud/aqi/memory/memory_os.py:38 working | mud/brain.py:416 main | internal |
| 197 | `_refresh` | `(st, world)` | 感知之后、决策之前：体检、探索候选、路线、地图、任务提示。 | mud/aqi/core/loop.py:7 run, mud/aqi/mind/utility.py:30 _social | mud/brain.py:416 main | internal |
| 215 | `_decide` | `(st, world, skills, drv, pending, hint, heard)` | 有惦记的事就先做；否则由她自己决定这一刻。返回 (ok, what, before, cmds, allout)。 | mud/aqi/mind/workspace.py:122 tick, mud/brain.py:127 observe, mud/aqi/mind/habits.py:86 best, mud/aqi/mind/intentions.py:172 current, mud/aqi/mind/behavior.py:61 lookup, mud/aqi/mind/intentions.py:187 touch | mud/brain.py:416 main | internal |
| 256 | `_record` | `(world, st, before, ok, what, cmds, allout, pending, hint)` | 动作之后：记账、学经验、落盘。 | mud/aqi/game/turn.py:5 turn_status, mud/aqi/game/feedback_learning.py:4 learn_results, mud/aqi/mind/effects.py:43 observe_delta, mud/aqi/game/result.py:119 judge, mud/aqi/game/events.py:15 remember_results, mud/aqi/game/learning.py:278 learn_appraisal, mud/aqi/mind/objectives.py:36 pending, mud/aqi/mind/objectives.py:42 close | mud/aqi2/tests/test_record_state_truth.py:20 _run_record, mud/brain.py:416 main | prod |
| 416 | `main` | `(steps)` | — | mud/brain.py:57 jload, mud/bus.py:51 push, mud/aqi/core/runtime.py:50 load, mud/brain.py:167 _observe_ctx, mud/brain.py:197 _refresh, mud/brain.py:215 _decide, mud/brain.py:256 _record, mud/aqi/memory/judge.py:33 reflect_turn | mud/aqi2/cli_brain.py:74 run | prod |

## import

- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `os`   (L9)
- `time`   (L9)
- `json`   (L13)
- `os`   (L13)
- `re`   (L13)
- `sys`   (L13)
- `time`   (L13)
- `datetime`   (L13)
- `aqi.body` body  (L15)
- `aqi.memory` actions  (L16)
- `aqi.memory` skills  (L16)
- `aqi.core` loop  (L17)
- `aqi.memory` memory_os  (L18)
- `aqi.core.registry` Registry  (L19)
- `aqi.core` runtime  (L20)
- `bus`   (L21)
- `aqi.mind` objectives  (L22)
- `aqi.mind` status  (L22)
- `aqi.mind` worldmap  (L22)
- `aqi.core` llmcfg  (L26)
- `aqi.core.num` num  (L27)
- `aqi.game.result` judge  (L28)
- `aqi.game.observer` Observer  (L129)
- `aqi.game.refresh` context  (L204)
- `aqi.game.refresh` quest  (L204)
- `aqi.game.refresh` social  (L204)
- `aqi.game.turn` take  (L252)
- `aqi.game.learning` confirm_pending  (L171)
- `aqi.mind` workspace  (L218)
- `aqi.game.reflexes` run  (L227)
- `aqi.mind` habits  (L235)
- `aqi.game.context` build  (L240)
- `aqi.mind` intentions  (L245)
- `aqi.mind` behavior  (L245)
- `aqi.game.events` remember_results  (L308)
- `aqi.game.learning` learn_appraisal  (L321)
- `aqi.mind` selfstate  (L336)
- `aqi.social` qq_mind  (L337)
- `aqi.mind` inner  (L344)
- `aqi.game.learning` learn_supply  (L353)
- `aqi.game.learning` learn_action_effects  (L360)
- `aqi.game.learning` learn_move  (L367)
- `aqi.game.context_learning` learn_context  (L375)
- `aqi.game.progress` record_progress  (L380)
- `aqi.game.events` publish_action  (L385)
- `aqi.memory` judge  (L442)
- `aqi.mind` hint  (L157)
- `aqi.game.turn` turn_status  (L265)
- `aqi.game.feedback_learning` learn_results  (L274)
- `aqi.mind` effects  (L280)
- `aqi.game.turn` turn_status  (L268)