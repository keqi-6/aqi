# mud/aqi/social/qq_surface.py

> `aqi.social.qq_surface` · 206 行 · 状态 live · 最后提交 2026-10-29 14:21

QQ Surface 时间线（P1a）：纯状态，不发消息、不调 LLM、不碰 host。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 41 | `_channel_visibility` | `(key)` | — | — | mud/aqi/social/qq_surface.py:49 _normalize, mud/aqi/social/qq_surface.py:92 ConversationTimeline.__init__ | internal |
| 49 | `_normalize` | `(record)` | — | mud/aqi/social/qq_surface.py:41 _channel_visibility | mud/aqi/social/qq_surface.py:179 QqSurface.observe | prod |
| 92 | `ConversationTimeline.__init__` | `(self, key, visibility, capacity)` | — | mud/aqi/social/qq_surface.py:41 _channel_visibility, mud/aqi/mind/plan.py:19 set | — | ? |
| 104 | `ConversationTimeline.append` | `(self, msg)` | — | — | — | prod |
| 121 | `ConversationTimeline.mark_read` | `(self, message_id)` | — | — | — | internal |
| 136 | `ConversationTimeline.unread` | `(self)` | — | — | — | hook |
| 145 | `ConversationTimeline.screen` | `(self, n)` | — | — | mud/aqi/social/qq_surface.py:150 ConversationTimeline.scroll, mud/aqi/social/qq_surface.py:160 ConversationTimeline.snapshot | prod |
| 150 | `ConversationTimeline.scroll` | `(self, before_id, n)` | — | mud/aqi/social/qq_surface.py:145 ConversationTimeline.screen | — | internal |
| 160 | `ConversationTimeline.snapshot` | `(self, n)` | — | mud/aqi/social/qq_surface.py:145 ConversationTimeline.screen | — | prod |
| 175 | `QqSurface.__init__` | `(self, capacity)` | — | — | — | ? |
| 179 | `QqSurface.observe` | `(self, record)` | — | mud/aqi/social/qq_surface.py:49 _normalize | mud/aqi/social/qq_surface.py:190 QqSurface.observe_many | prod |
| 190 | `QqSurface.observe_many` | `(self, records)` | — | mud/aqi/social/qq_surface.py:179 QqSurface.observe | — | dead |
| 193 | `QqSurface.snapshot` | `(self, key, n)` | — | — | — | prod |
| 197 | `QqSurface.mark_read` | `(self, key, message_id)` | — | — | — | internal |
| 201 | `QqSurface.scroll` | `(self, key, before_id, n)` | — | — | — | internal |
| 205 | `QqSurface.keys` | `(self)` | — | — | — | prod |

## import

- `__future__` annotations  (L13)
- `bisect`   (L15)
- `math`   (L16)
- `dataclasses` dataclass  (L17)
- `typing` Any  (L18)
- `typing` Dict  (L18)
- `typing` Iterable  (L18)
- `typing` List  (L18)
- `typing` Optional  (L18)