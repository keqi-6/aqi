# mud/aqi/social/qq_surface_shadow.py

> `aqi.social.qq_surface_shadow` · 93 行 · 状态 live · 最后提交 2026-10-29 14:23

P1b：QQ Surface shadow 接入。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 24 | `enabled` | `()` | — | — | mud/aqi/social/qq_surface_shadow.py:69 observe_record | prod |
| 29 | `reset` | `()` | — | — | mud/aqi2/tests/test_qq_surface_shadow.py:18 ShadowEnv.__enter__, mud/aqi2/tests/test_qq_surface_shadow.py:24 ShadowEnv.__exit__ | prod |
| 36 | `_surface` | `()` | — | — | mud/aqi/social/qq_surface_shadow.py:69 observe_record, mud/aqi/social/qq_surface_shadow.py:86 snapshot | prod |
| 43 | `_log_path` | `()` | — | — | mud/aqi/social/qq_surface_shadow.py:47 _append | internal |
| 47 | `_append` | `(record)` | — | mud/aqi/social/qq_surface_shadow.py:43 _log_path | mud/aqi/social/qq_surface_shadow.py:69 observe_record | internal |
| 69 | `observe_record` | `(record)` | 喂一条 bus 记录；未开启或标签不全时安全返回 False。 | mud/aqi/social/qq_surface_shadow.py:24 enabled, mud/aqi/social/qq_surface_shadow.py:36 _surface, mud/aqi/social/qq_surface_shadow.py:47 _append | mud/aqi2/tests/test_qq_surface_shadow.py:33 test_disabled_does_not_observe, mud/aqi2/tests/test_qq_surface_shadow.py:39 test_enabled_isolates_group_and_private, mud/aqi2/tests/test_qq_surface_shadow.py:47 test_untagged_is_rejected, mud/aqi2/tests/test_qq_surface_shadow.py:54 test_outbound_not_unread, plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg, plugins/astrbot_plugin_persona_live/main.py:545 PersonaLive._send_group_segments, plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent | prod |
| 86 | `snapshot` | `(key, n)` | — | mud/aqi/social/qq_surface_shadow.py:36 _surface | mud/aqi2/tests/test_qq_surface_shadow.py:33 test_disabled_does_not_observe, mud/aqi2/tests/test_qq_surface_shadow.py:39 test_enabled_isolates_group_and_private, mud/aqi2/tests/test_qq_surface_shadow.py:54 test_outbound_not_unread, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 91 | `stats` | `()` | — | — | — | prod |

## import

- `__future__` annotations  (L9)
- `json`   (L11)
- `os`   (L12)
- `threading`   (L13)
- `time`   (L14)
- `typing` Any  (L15)
- `typing` Dict  (L15)
- `typing` Optional  (L15)
- `.` qq_surface  (L17)