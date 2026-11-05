# mud/aqi/mind/mind.py

> `aqi.mind.mind` · 299 行 · 状态 live · 最后提交 2026-10-30 06:50

一个脑子：把所有处境交给同一个模型，由她决定这一刻做什么。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 60 | `_urgent` | `(state, world)` | 只描述身体信号，不替她下命令。 | mud/aqi/mind/mind.py:76 _gap_text | mud/aqi/mind/mind.py:205 decide, mud/tests/test_core.py:858 test_no_must_prompt | internal |
| 76 | `_gap_text` | `(state)` | 她还差多少才"吃饱喝足"（游戏要求八成）。 | — | mud/aqi/mind/mind.py:60 _urgent, mud/aqi/mind/mind.py:205 decide | internal |
| 90 | `_help_brief` | `(world)` | 游戏 help 学到的东西：主题索引 + 最近几条说明。 | — | mud/aqi/mind/mind.py:205 decide | internal |
| 109 | `_cmd_log_brief` | `(world)` | 她实际敲过的命令：只给次数/解析状态，不把 raw 全灌进 prompt。 | — | mud/aqi/mind/mind.py:205 decide | internal |
| 117 | `_action_brief` | `()` | — | mud/aqi/memory/actions.py:57 brief | mud/aqi/mind/mind.py:205 decide | internal |
| 125 | `_ql_goal` | `(world)` | — | — | — | dead |
| 136 | `_hp_age` | `(state)` | — | — | mud/aqi/mind/mind.py:205 decide | internal |
| 145 | `_hp_text` | `(state)` | — | mud/aqi/mind/mind.py:147 pair | mud/aqi/mind/mind.py:205 decide | internal |
| 147 | `pair` | `(k)` | — | — | mud/aqi/mind/mind.py:145 _hp_text | prod |
| 153 | `_inv_text` | `(state)` | 背包渲染成「名字×N」；数量 1 不写 ×1（R2：MUD 决策面也要看到数量）。 | — | mud/aqi2/tests/test_mind_task_facts.py:21 test_inventory_shows_counts, mud/aqi/mind/mind.py:205 decide | internal |
| 167 | `_task_facts` | `(world)` | 任务的事实：要求原文 + 游戏是否确认完成（不推断能不能交差）。 | — | mud/aqi2/tests/test_mind_task_facts.py:28 test_task_facts_say_game_has_not_confirmed, mud/aqi2/tests/test_mind_task_facts.py:36 test_task_facts_finished_only_from_game, mud/aqi/mind/mind.py:205 decide | internal |
| 179 | `_commit_text` | `()` | 答应过的事：只给事实，不强制；由同一个 mind 自己决定做不做。 | mud/aqi/social/commitments.py:58 open_items | mud/aqi2/tests/test_mind_task_facts.py:78 test_commit_text_is_open_commitments_only, mud/aqi/mind/mind.py:205 decide | internal |
| 188 | `_did_text` | `(world, n)` | 最近逐命令结果：成功/没成/结果未知都算事实，不隐藏失败。 | mud/aqi/game/result.py:47 status_word | mud/aqi2/tests/test_mind_task_facts.py:43 test_did_text_lists_real_successes_with_location, mud/aqi2/tests/test_mind_task_facts.py:57 test_did_text_reports_unknown_after_failure, mud/aqi/mind/mind.py:205 decide | internal |
| 205 | `decide` | `(state, world, drv, memory, recent, heard)` | — | mud/aqi/mind/context.py:217 select, mud/aqi/social/qq_event.py:33 view, mud/aqi/mind/mind.py:215 _qq_view, mud/aqi/mind/mind.py:153 _inv_text, mud/aqi/mind/mind.py:167 _task_facts, mud/aqi/mind/mind.py:179 _commit_text, mud/aqi/mind/mind.py:188 _did_text, mud/aqi/mind/mind.py:145 _hp_text | mud/aqi2/tests/test_llm_context_fidelity.py:7 _capture, mud/aqi2/tests/test_needs_appraisal.py:8 test_needs_in_decide_context, mud/aqi2/tests/test_container_context.py:25 test_decide_context_has_hulu, mud/aqi/game/turn.py:20 take, mud/aqi2/loop.py:112 one_tick, mud/tests/test_core.py:1654 test_mind_ctx, mud/tests/test_core.py:1680 test_mind_learning_ctx | prod |
| 215 | `_qq_view` | `(items)` | — | — | mud/aqi/mind/mind.py:205 decide | internal |

## import

- `os`   (L4)
- `sys`   (L4)
- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `json`   (L9)
- `aqi.core` llmcfg  (L10)
- `aqi.game.result` status_word  (L11)
- `aqi.core` worlds  (L206)
- `aqi.memory` actions  (L119)
- `aqi.social` commitments  (L182)
- `aqi.mind` context  (L208)
- `aqi.social` qq_event  (L216)