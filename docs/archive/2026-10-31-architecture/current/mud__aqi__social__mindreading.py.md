# mud/aqi/social/mindreading.py

> `aqi.social.mindreading` · 53 行 · 状态 live · 最后提交 2026-10-28 01:56

读心：从一句话推断他此刻的意图/态度/知道什么。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `_fallback` | `(text, addressed)` | — | — | mud/aqi/social/mindreading.py:27 read | internal |
| 27 | `read` | `(text, who, addressed, use_llm)` | — | mud/aqi/mind/understand.py:217 parse, mud/aqi/social/mindreading.py:15 _fallback, mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg | prod |
| 45 | `model` | `(who)` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/mindreading.py:48 brief, mud/aqi/social/qq_context.py:68 other_view | prod |
| 48 | `brief` | `(who)` | — | mud/aqi/social/mindreading.py:45 model | mud/aqi/social/qq_context.py:68 other_view | prod |

## import

- `sys`   (L5)
- `time`   (L5)
- `aqi.core` runtime  (L7)
- `aqi.mind` understand  (L33)