# mud/aqi/social/qq_scopes.py

> `aqi.social.qq_scopes` · 59 行 · 状态 live · 最后提交 2026-10-29 05:36

QQ 会话注册表：新群/新私聊第一次到达就 active，不依赖群号清单。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `ensure` | `(key, kind, title, group_id, peer_id)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_qq_scopes.py:16 test_new_group_active, mud/aqi2/tests/test_qq_scopes.py:28 test_new_private_active, mud/aqi2/tests/test_qq_scopes.py:38 test_ensure_is_idempotent_and_does_not_need_title, mud/aqi/social/qq_scopes.py:40 ensure_for_event | internal |
| 40 | `ensure_for_event` | `(group_id, private, peer_id, title)` | 图片/空文本事件也能先注册 scope；不依赖 message_str。 | mud/aqi/social/qq_scopes.py:9 ensure | mud/aqi2/tests/test_qq_scopes.py:73 test_ensure_for_event_without_text, plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg | prod |
| 53 | `get` | `(key)` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/qq_scopes.py:57 active | prod |
| 57 | `active` | `(key)` | — | mud/aqi/social/qq_scopes.py:53 get | — | prod |

## import

- `sys`   (L2)
- `time`   (L2)
- `aqi.core` runtime  (L4)