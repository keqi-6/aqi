# mud/aqi/social/people.py

> `aqi.social.people` · 149 行 · 状态 entry · 最后提交 2026-10-30 03:38

人物卡：不只是温度。参考依恋/关系研究，拆成几个维度：

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `_load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/people.py:21 get, mud/aqi/social/people.py:47 add_fact, mud/aqi/social/people.py:87 set_summary, mud/aqi/social/people.py:98 touch, mud/aqi/social/people.py:125 top | prod |
| 15 | `_save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/social/people.py:47 add_fact, mud/aqi/social/people.py:87 set_summary, mud/aqi/social/people.py:98 touch | prod |
| 18 | `_decay` | `(v, dt, half)` | — | — | mud/aqi/social/people.py:21 get, mud/aqi/social/people.py:98 touch | prod |
| 21 | `get` | `(uid)` | — | mud/aqi/social/people.py:12 _load, mud/aqi/social/people.py:18 _decay | mud/aqi/social/people.py:31 display, mud/aqi/social/qq_context.py:38 person_view, mud/aqi/social/people.py:67 facts_for, mud/aqi/social/people.py:94 summary, mud/aqi/social/people.py:125 top, mud/aqi/social/people.py:134 describe, mud/aqi/social/people.py:140 tone, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 31 | `display` | `(uid)` | 对话行/记忆里「谁」的写法：有昵称用昵称，没有退回 id。 | mud/aqi/social/people.py:21 get | mud/aqi2/tests/test_people_display_name.py:21 test_nickname_is_used, mud/aqi2/tests/test_people_display_name.py:26 test_unknown_falls_back_to_id, plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent | prod |
| 47 | `add_fact` | `(uid, text, key, visibility, source, refs)` | 给人卡加一条带作用域的事实；人卡全局，fact 不全局。 | mud/aqi/social/people.py:12 _load, mud/aqi/social/people.py:15 _save | mud/aqi2/tests/test_people_facts_scope.py:16 test_same_person_group_and_private_facts_are_scoped, mud/aqi2/tests/test_people_facts_scope.py:31 test_private_fact_never_in_group_even_with_public_flag_false, mud/aqi2/tests/test_qq_context.py:30 test_person_view_summary_and_facts, mud/aqi/social/chat_summary.py:39 _update | prod |
| 67 | `facts_for` | `(uid, key, include_public)` | 按当前会话取 fact：同 key；可选 public；private 永不进 group。 | mud/aqi/social/people.py:21 get, mud/aqi/mind/plan.py:19 set | mud/aqi2/tests/test_people_facts_scope.py:16 test_same_person_group_and_private_facts_are_scoped, mud/aqi2/tests/test_people_facts_scope.py:31 test_private_fact_never_in_group_even_with_public_flag_false, mud/aqi/social/qq_context.py:38 person_view | prod |
| 87 | `set_summary` | `(uid, summary)` | — | mud/aqi/social/people.py:12 _load, mud/aqi/social/people.py:15 _save | mud/aqi2/tests/test_people_facts_scope.py:40 test_legacy_set_summary_still_readable, mud/tests/test_core.py:540 test_people_summary | test-only |
| 94 | `summary` | `(uid)` | — | mud/aqi/social/people.py:21 get | mud/aqi2/tests/test_people_facts_scope.py:40 test_legacy_set_summary_still_readable, mud/tests/test_core.py:540 test_people_summary | prod |
| 98 | `touch` | `(uid, name, warmth, trust, weight, note, attitude)` | — | mud/aqi/social/people.py:12 _load, mud/aqi/social/people.py:18 _decay, mud/aqi/social/people.py:15 _save | mud/aqi2/tests/test_people_display_name.py:21 test_nickname_is_used, mud/aqi/game/context_learning.py:4 learn_context, mud/tests/test_core.py:224 test_people_v2, mud/reflect3.py:156 main, plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg, mud/tests/test_core.py:1327 test_context | prod |
| 116 | `tier` | `(p)` | — | — | mud/aqi/social/people.py:125 top, mud/aqi/social/people.py:134 describe, mud/aqi/social/people.py:140 tone, mud/tests/test_core.py:224 test_people_v2 | internal |
| 125 | `top` | `(n)` | — | mud/aqi/social/people.py:12 _load, mud/aqi/social/people.py:21 get, mud/aqi/social/people.py:116 tier | mud/aqi/mind/context.py:29 _b_people, mud/aqi/mind/selfstate.py:124 build_view | prod |
| 134 | `describe` | `(uid)` | — | mud/aqi/social/people.py:21 get, mud/aqi/social/people.py:116 tier | mud/tests/test_core.py:224 test_people_v2 | prod |
| 140 | `tone` | `(uid)` | — | mud/aqi/social/people.py:21 get, mud/aqi/social/people.py:116 tier | — | prod |

## import

- `time`   (L7)
- `aqi.core` runtime  (L8)