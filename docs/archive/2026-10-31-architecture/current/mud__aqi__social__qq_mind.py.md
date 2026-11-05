# mud/aqi/social/qq_mind.py

> `aqi.social.qq_mind` · 136 行 · 状态 entry · 最后提交 2026-10-30 09:45

群聊心智：持续读群，而不是只在被叫到时看一眼前 6 条。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `_load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/qq_mind.py:53 ingest, mud/aqi/social/qq_mind.py:89 her_said, mud/aqi/social/qq_mind.py:101 expire, mud/aqi/social/qq_mind.py:116 summary | prod |
| 18 | `_save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/social/qq_mind.py:53 ingest, mud/aqi/social/qq_mind.py:89 her_said, mud/aqi/social/qq_mind.py:101 expire | prod |
| 22 | `scope` | `(group_id, private, who)` | QQ 事件的唯一桶键：群用 group_id，私聊用 private:<who>。 | — | mud/aqi2/tests/test_scope_privacy.py:15 test_scope_helpers | prod |
| 32 | `latest_group` | `(seconds)` | 最近一个公开群号；只从 bus 的显式 group_id/visibility 取，不猜。 | mud/bus.py:62 recent | mud/spontaneous.py:40 compose, mud/aqi/game/refresh.py:5 context, mud/reflect3.py:156 main, mud/brain.py:256 _record | prod |
| 43 | `_topic` | `(text)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi/social/qq_mind.py:53 ingest | prod |
| 53 | `ingest` | `(group_id, who, text, ts)` | — | mud/aqi/social/qq_mind.py:15 _load, mud/aqi/social/qq_mind.py:43 _topic, mud/aqi/social/qq_mind.py:18 _save | mud/aqi2/tests/test_qq_mind_mood.py:9 test_one_laugh_does_not_flip_group_mood, mud/aqi2/tests/test_qq_mind_mood.py:17 test_enough_signals_do_shift_mood, mud/aqi2/tests/test_scope_privacy.py:21 test_private_not_in_group_summary, mud/aqi2/tests/test_qq_mind_mood.py:23 test_negative_shift, mud/aqi2/tests/test_qq_pending_close.py:30 test_reply_closes_latest_pending_question, plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg, mud/tests/test_core.py:1627 test_qq_mind | prod |
| 89 | `her_said` | `(group_id, text, ts)` | — | mud/aqi/social/qq_mind.py:15 _load, mud/aqi/social/qq_mind.py:18 _save | mud/aqi2/tests/test_qq_pending_close.py:30 test_reply_closes_latest_pending_question, mud/aqi2/tests/test_qq_pending_close.py:42 test_reply_without_question_is_safe, plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent | prod |
| 101 | `expire` | `(group_id, mins)` | — | mud/aqi/social/qq_mind.py:15 _load, mud/aqi/social/qq_mind.py:18 _save | mud/aqi/social/qq_mind.py:116 summary | prod |
| 109 | `_age` | `(ts)` | — | — | mud/aqi/social/qq_mind.py:116 summary | prod |
| 116 | `summary` | `(group_id)` | — | mud/aqi/social/qq_mind.py:15 _load, mud/aqi/social/qq_mind.py:101 expire, mud/aqi/social/qq_mind.py:109 _age | mud/aqi2/tests/test_qq_mind_mood.py:9 test_one_laugh_does_not_flip_group_mood, mud/aqi2/tests/test_qq_mind_mood.py:17 test_enough_signals_do_shift_mood, mud/aqi2/tests/test_scope_privacy.py:21 test_private_not_in_group_summary, mud/aqi2/tests/test_qq_mind_mood.py:23 test_negative_shift, mud/aqi2/tests/test_qq_pending_close.py:30 test_reply_closes_latest_pending_question, mud/aqi/mind/selfstate.py:124 build_view, mud/aqi/mind/selfstate.py:235 tick, mud/tests/test_core.py:1627 test_qq_mind | prod |

## import

- `sys`   (L8)
- `re`   (L8)
- `time`   (L8)
- `aqi.core` runtime  (L10)
- `bus`   (L35)