# mud/aqi/social/safety.py

> `aqi.social.safety` · 33 行 · 状态 live · 最后提交 2026-10-28 04:54

群聊安全：识别套话/注入/要密，回复脱敏。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `inspect` | `(text)` | — | — | plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject, mud/tests/test_core.py:1179 test_safety | prod |
| 20 | `guard` | `(flags)` | — | — | plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject, mud/tests/test_core.py:1179 test_safety | prod |
| 28 | `redact` | `(text)` | — | — | plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period, mud/tests/test_core.py:1179 test_safety | prod |

## import

- `re`   (L4)