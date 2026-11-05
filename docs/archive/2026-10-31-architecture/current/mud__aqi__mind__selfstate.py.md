# mud/aqi/mind/selfstate.py

> `aqi.mind.selfstate` · 451 行 · 状态 entry · 最后提交 2026-10-30 09:34

统一的"此刻的她"：一个心智，两个界面（江湖 / 群聊）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `_age_s` | `(ts, now)` | — | — | mud/aqi/mind/selfstate.py:96 body_view | prod |
| 25 | `_water_line` | `(world, loc)` | 「水在哪」的唯一投影：亲见/亲手/听说三态分开，缺信息就承认缺。 | mud/aqi/mind/info.py:67 water_places, mud/aqi/mind/info.py:63 known_water | mud/aqi/mind/selfstate.py:124 build_view, mud/aqi2/tests/test_water_facts.py:158 test_water_line_prefers_current_room, mud/aqi/mind/selfstate.py:235 tick | internal |
| 51 | `_rank` | `(r)` | — | — | — | internal |
| 83 | `_fmt_items` | `(items, counts)` | 把背包渲染成「名字×N」；数量 1 不写 ×1（不编数量）。 | — | mud/aqi/mind/selfstate.py:124 build_view, mud/aqi/mind/selfstate.py:235 tick | internal |
| 96 | `body_view` | `(world, state, now)` | 身体/场景的唯一新鲜度真相。 | mud/aqi/mind/selfstate.py:15 _age_s | mud/aqi2/tests/test_body_view.py:12 test_fresh_body_view, mud/aqi2/tests/test_body_view.py:21 test_stale_scene_is_not_current, mud/aqi2/tests/test_body_view.py:30 test_old_hp_is_stale_even_if_scene_fresh, mud/aqi2/tests/test_body_view.py:37 test_missing_location_is_unavailable, mud/aqi2/tests/test_body_view.py:45 test_look_ok_false_is_unavailable, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject, mud/aqi/mind/selfstate.py:124 build_view, mud/aqi/mind/selfstate.py:235 tick | prod |
| 124 | `build_view` | `(world, state, group, surface, now)` | SelfView：一个只读模型，身体/场景/社交/承诺都带年龄。 | mud/aqi/mind/selfstate.py:135 _age_min, mud/aqi/body/containers.py:62 peek, mud/aqi/mind/selfstate.py:25 _water_line, mud/aqi/mind/selfstate.py:96 body_view, mud/aqi/mind/selfstate.py:83 _fmt_items, mud/aqi/social/commitments.py:58 open_items, mud/aqi/social/qq_mind.py:116 summary, mud/aqi/social/people.py:125 top | mud/aqi2/tests/test_selfview.py:9 _view, mud/aqi2/tests/test_body_observation.py:42 test_throttle_is_not_fresh, mud/aqi2/tests/test_body_view.py:51 test_build_view_exposes_same_freshness, mud/aqi/mind/selfstate.py:235 tick | internal |
| 135 | `_age_min` | `(ts)` | — | — | mud/aqi/mind/selfstate.py:124 build_view | internal |
| 212 | `_did_line` | `(world, n)` | 「刚做」只读逐命令结果；没有结果时才退回旧 log（兼容旧测试/旧数据）。 | mud/aqi/game/result.py:47 status_word | mud/aqi/mind/selfstate.py:235 tick | internal |
| 235 | `tick` | `(world, state, group)` | — | mud/aqi/body/containers.py:62 peek, mud/aqi/mind/selfstate.py:25 _water_line, mud/aqi/mind/selfstate.py:212 _did_line, mud/aqi/mind/selfstate.py:83 _fmt_items, mud/aqi/mind/selfstate.py:96 body_view, mud/aqi/core/presence.py:28 cycle_state, mud/aqi/core/presence.py:46 cycle_verdict, mud/aqi/social/qq_mind.py:116 summary | mud/aqi2/tests/test_scope_privacy.py:32 test_selfstate_no_default_group, mud/aqi2/tests/test_selfstate_inventory.py:32 test_tick_carries_inventory, mud/aqi2/tests/test_task_facts.py:40 test_task_facts_side_by_side, mud/aqi2/tests/test_selfstate_inventory.py:42 test_brief_mentions_what_she_carries, mud/spontaneous.py:40 compose, mud/aqi2/tests/test_selfstate_inventory.py:50 test_brief_says_body_is_paused_when_budget_spent, mud/aqi2/tests/test_inventory_counts.py:49 test_brief_renders_counts, mud/aqi2/tests/test_selfview.py:58 test_tick_uses_group_and_private_profiles | prod |
| 353 | `load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi2/tests/test_selfstate_inventory.py:50 test_brief_says_body_is_paused_when_budget_spent, mud/aqi/social/qq_context.py:78 practice_view, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject, mud/aqi/mind/selfstate.py:235 tick, mud/aqi/mind/selfstate.py:356 brief, mud/aqi/mind/selfstate.py:440 now, mud/tests/test_core.py:1572 test_selfstate_private_key | prod |
| 356 | `brief` | `(surface, group)` | — | mud/aqi/mind/selfstate.py:353 load, mud/aqi/mind/narrative.py:133 brief, mud/aqi/mind/workspace.py:85 broadcast, mud/aqi/mind/jqexp.py:38 note | mud/aqi2/tests/test_selfstate_intent.py:10 test_brief_shows_current_intent, mud/aqi2/tests/test_selfstate_intent.py:17 test_brief_without_intent_has_no_line, mud/aqi2/tests/test_selfstate_inventory.py:42 test_brief_mentions_what_she_carries, mud/aqi2/tests/test_task_facts.py:40 test_task_facts_side_by_side, mud/spontaneous.py:40 compose, mud/aqi2/tests/test_task_facts.py:53 test_never_asserts_completion_from_inventory, mud/aqi2/tests/test_selfstate_inventory.py:50 test_brief_says_body_is_paused_when_budget_spent, mud/aqi2/tests/test_inventory_counts.py:49 test_brief_renders_counts | prod |
| 419 | `recent_game` | `(n, seconds)` | 游戏侧刚发生的事：给 QQ 侧回答“近况”用。 | mud/bus.py:62 recent, mud/aqi/mind/plan.py:19 set | mud/aqi/mind/interview.py:7 snapshot, mud/aqi/social/qq_context.py:101 recent_game_view, mud/tests/test_core.py:1447 test_recent_game | prod |
| 440 | `now` | `()` | 当前自我（给访谈/评估用）：只读，不写。 | mud/aqi/mind/selfstate.py:353 load | mud/aqi/mind/interview.py:7 snapshot, mud/aqi/social/qq_context.py:20 game_anchor, mud/tests/test_core.py:1580 test_selfstate_commitments | prod |

## import

- `sys`   (L5)
- `time`   (L5)
- `aqi.core` runtime  (L7)
- `aqi.game.result` status_word  (L8)
- `aqi.mind` info  (L35)
- `aqi.body` containers  (L147)
- `aqi.social` commitments  (L170)
- `aqi.mind` intentions  (L193)
- `aqi.social` affect  (L199)
- `aqi.body` containers  (L244)
- `aqi.core` presence  (L289)
- `aqi.social` affect  (L314)
- `aqi.mind` inner  (L319)
- `aqi.mind` intentions  (L324)
- `aqi.social` commitments  (L330)
- `aqi.mind` narrative  (L394)
- `aqi.mind` workspace  (L400)
- `aqi.mind` jqexp  (L409)
- `bus`   (L422)
- `aqi.mind` info  (L44)
- `aqi.social` qq_mind  (L181)
- `aqi.social` people  (L188)
- `aqi.social` qq_mind  (L300)