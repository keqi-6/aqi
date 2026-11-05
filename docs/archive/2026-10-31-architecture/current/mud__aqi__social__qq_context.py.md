# mud/aqi/social/qq_context.py

> `aqi.social.qq_context` · 200 行 · 状态 live · 最后提交 2026-10-30 09:34

QQ 只读 ContextPack：状态锚点/群前情。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `_age_text` | `(age_s)` | — | — | mud/aqi/social/qq_context.py:20 game_anchor | internal |
| 20 | `game_anchor` | `(live_s, fresh, seen, age_s)` | 游戏位置/任务提示/刚做；非 fresh 时明确“未知（最后看到）”。 | mud/aqi/mind/selfstate.py:440 now, mud/aqi/social/qq_context.py:6 _age_text | mud/aqi2/tests/test_qq_context.py:9 test_anchor_fresh_uses_where, mud/aqi2/tests/test_qq_context.py:14 test_anchor_stale_is_explicit, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 38 | `person_view` | `(uid, key, name, text)` | 关于这个人的会话视图；text 非空时显式写 chat_summary（副作用只在这里）。 | mud/aqi/social/chat_summary.py:28 add, mud/aqi/social/chat_summary.py:19 get, mud/aqi/social/people.py:67 facts_for, mud/aqi/social/people.py:21 get | mud/aqi2/tests/test_qq_context.py:30 test_person_view_summary_and_facts, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 57 | `workspace_view` | `(text, addressed)` | QQ 焦点：显式 offer 到 qq 通道，再返回 brief。 | mud/aqi/mind/workspace.py:67 offer, mud/aqi/mind/workspace.py:153 brief | mud/aqi2/tests/test_qq_context.py:41 test_workspace_view_offers_and_reads, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 68 | `other_view` | `(who)` | 他对你的态度视图（只读 mindreading）。 | mud/aqi/social/mindreading.py:45 model, mud/aqi/social/mindreading.py:48 brief | mud/aqi2/tests/test_qq_context.py:46 test_other_view_empty_is_safe, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 78 | `practice_view` | `(message, addressed, group_id, other)` | 这一轮的做法：choose 读 + 非安静时 note_pending 显式写。 | mud/aqi/mind/selfstate.py:353 load, mud/aqi/social/affect.py:32 current, mud/aqi/social/practices.py:50 choose, mud/aqi/social/practices.py:24 note_pending | mud/aqi2/tests/test_qq_context.py:51 test_practice_view_answers_addressed_question, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 101 | `recent_game_view` | `(n)` | — | mud/aqi/mind/selfstate.py:419 recent_game | mud/aqi2/tests/test_qq_context.py:64 test_recent_game_empty_safe, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 109 | `card_view` | `()` | — | mud/aqi/mind/card.py:207 register, mud/aqi/mind/card.py:135 summary, mud/aqi/mind/card.py:211 examples | mud/aqi2/tests/test_qq_context.py:68 test_card_and_style_and_memory_views, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 119 | `style_view` | `(n)` | — | mud/aqi/social/style.py:21 block | mud/aqi2/tests/test_qq_context.py:68 test_card_and_style_and_memory_views, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 127 | `memory_latest` | `(world, n)` | — | mud/aqi/memory/memories.py:9 latest | mud/aqi2/tests/test_qq_context.py:68 test_card_and_style_and_memory_views | prod |
| 135 | `group_note` | `(group_id)` | — | mud/aqi/social/group_memory.py:13 get | mud/aqi2/tests/test_qq_context.py:19 test_group_note_empty_without_summary, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 148 | `selfview_brief` | `(view, d)` | P4b：SelfView 的唯一只读简报；不写状态、不发消息。 | — | mud/aqi2/tests/test_selfview_brief.py:20 test_brief_has_body_mood_plan_social, mud/aqi2/tests/test_qq_freshness.py:23 test_available_scene_with_stale_body_keeps_location, mud/aqi2/tests/test_selfview_brief.py:26 test_empty_view_is_empty, mud/aqi2/tests/test_qq_freshness.py:30 test_unavailable_scene_marks_location_stale, mud/aqi2/tests/test_selfview_brief.py:38 test_missing_fields_do_not_crash, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |

## import

- `aqi.mind` selfstate  (L23)
- `aqi.social` chat_summary  (L42)
- `aqi.social` people  (L49)
- `aqi.mind` workspace  (L60)
- `aqi.social` mindreading  (L71)
- `aqi.social` practices  (L81)
- `aqi.social` affect  (L81)
- `aqi.mind` selfstate  (L82)
- `aqi.mind` selfstate  (L103)
- `aqi.mind` card  (L111)
- `aqi.social` style  (L121)
- `aqi.memory` memories  (L129)
- `aqi.social` group_memory  (L139)