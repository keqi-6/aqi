# mud/aqi/social/practices.py

> `aqi.social.practices` · 76 行 · 状态 live · 最后提交 2026-10-28 01:56

社交做法（借 Prom Week / Versu 的 social practices）：

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 21 | `_stats` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/practices.py:27 observe, mud/aqi/social/practices.py:40 expire, mud/aqi/social/practices.py:50 choose | internal |
| 24 | `note_pending` | `(move, group)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/social/qq_context.py:78 practice_view | prod |
| 27 | `observe` | `(text, group, addressed)` | 被叫到/提到她，才算这次做法落地；单纯群友聊天不算。 | mud/aqi/core/runtime.py:50 load, mud/aqi/social/practices.py:21 _stats, mud/aqi/core/runtime.py:63 save | plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg | prod |
| 40 | `expire` | `(group)` | 5 分钟没人接 → 记一次没落地。 | mud/aqi/core/runtime.py:50 load, mud/aqi/social/practices.py:21 _stats, mud/aqi/core/runtime.py:63 save | — | prod |
| 50 | `choose` | `(message, addressed, mood, valence, has_question, group_mood, other)` | — | mud/aqi/social/practices.py:21 _stats | mud/aqi/social/qq_context.py:78 practice_view | prod |

## import

- `sys`   (L5)
- `time`   (L18)
- `aqi.core` runtime  (L19)