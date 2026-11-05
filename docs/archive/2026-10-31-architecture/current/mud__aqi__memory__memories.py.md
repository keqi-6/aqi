# mud/aqi/memory/memories.py

> `aqi.memory.memories` · 34 行 · 状态 live · 最后提交 2026-10-29 12:10

情景记忆（统一存储的适配器）：写 events，读 events。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `remember` | `(text, importance, kind, world)` | — | mud/aqi/memory/facade.py:74 put | mud/aqi/mind/growth.py:19 note, mud/aqi/social/commitments.py:160 expire_open, mud/aqi/game/refresh.py:161 quest | prod |
| 9 | `latest` | `(world, n)` | 最近的事件（跨世界取）。 | mud/aqi/core/store.py:153 recent | mud/aqi/social/qq_context.py:127 memory_latest, mud/tests/test_core.py:130 test_latest_time | prod |
| 14 | `recall` | `(query, k, min_conf, world, expand, allow_private)` | — | mud/aqi/core/store.py:115 query, mud/aqi/core/store.py:205 related, mud/aqi/mind/plan.py:19 set | mud/aqi/social/chat_memory.py:9 recall_for, mud/aqi2/tests/test_memory_visibility.py:23 test_recall_can_exclude_private, mud/aqi2/tests/test_visibility_strict.py:33 test_memories_group_recall_uses_strict_public, plugins/astrbot_plugin_persona_live/main.py:89 pick_sections, mud/tests/test_core.py:634 test_hygiene | prod |

## import

- `time`   (L2)
- `aqi.core` store  (L3)
- `aqi.memory` facade  (L4)