# mud/aqi/social/chat_summary.py

> `aqi.social.chat_summary` · 73 行 · 状态 live · 最后提交 2026-10-30 03:45

按会话小结：只压缩同一个 conversation_key 的聊天。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `_scope` | `(uid, key)` | — | — | mud/aqi/social/chat_summary.py:19 get, mud/aqi/social/chat_summary.py:28 add | prod |
| 19 | `get` | `(uid, key)` | — | mud/aqi/social/chat_summary.py:15 _scope, mud/aqi/core/runtime.py:50 load | mud/aqi2/tests/test_chat_summary_scope.py:24 test_get_with_key_does_not_fall_back_to_global_people, mud/aqi/social/qq_context.py:38 person_view, mud/aqi2/tests/test_chat_summary_scope.py:41 test_legacy_add_still_works | prod |
| 24 | `_buffer` | `(scope)` | — | mud/aqi/core/runtime.py:50 load | — | dead |
| 28 | `add` | `(uid, name, text, key)` | — | mud/aqi/social/chat_summary.py:15 _scope, mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_chat_summary_scope.py:8 test_same_uid_two_keys_have_separate_buffers, mud/aqi2/tests/test_chat_summary_scope.py:24 test_get_with_key_does_not_fall_back_to_global_people, mud/aqi/social/qq_context.py:38 person_view, mud/aqi2/tests/test_chat_summary_scope.py:41 test_legacy_add_still_works | prod |
| 39 | `_update` | `(scope, uid, name)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save, mud/aqi/core/llmcfg.py:57 ask_system, mud/aqi/social/people.py:47 add_fact | — | internal |
| 71 | `refresh_all` | `()` | — | mud/aqi/core/runtime.py:50 load | — | dead |

## import

- `sys`   (L7)
- `time`   (L7)
- `threading`   (L7)
- `aqi.core` runtime  (L9)
- `aqi.core` llmcfg  (L49)
- `aqi.social` people  (L63)