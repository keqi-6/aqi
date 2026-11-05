# mud/aqi/social/chat_memory.py

> `aqi.social.chat_memory` · 40 行 · 状态 live · 最后提交 2026-10-29 02:33

QQ 侧的记忆召回：排除"刚说的这句"，取更早的相关对话。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `_norm` | `(t)` | — | — | mud/aqi/social/chat_memory.py:9 recall_for | prod |
| 9 | `recall_for` | `(message, k, world, allow_private)` | — | mud/aqi/memory/memories.py:14 recall, mud/aqi/social/chat_memory.py:6 _norm, mud/aqi/mind/plan.py:19 set | — | prod |

## import

- `sys`   (L3)
- `time`   (L3)
- `re`   (L3)
- `aqi.memory` memories  (L10)