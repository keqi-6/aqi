# mud/aqi/social/group_memory.py

> `aqi.social.group_memory` · 58 行 · 状态 live · 最后提交 2026-10-30 03:45

群记忆块：每个群一份"最近聊到哪了"，跨会话保留。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `all_blocks` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/group_memory.py:13 get, mud/aqi/social/group_memory.py:19 save_block | internal |
| 13 | `get` | `(group_id)` | — | mud/aqi/social/group_memory.py:10 all_blocks | mud/aqi/social/group_memory.py:38 refresh, mud/aqi/social/qq_context.py:135 group_note | prod |
| 19 | `save_block` | `(group_id, summary, n)` | — | mud/aqi/social/group_memory.py:10 all_blocks, mud/aqi/core/runtime.py:63 save | mud/aqi/social/group_memory.py:38 refresh | internal |
| 24 | `recent_lines` | `(group_id, hours, limit)` | — | mud/bus.py:62 recent | mud/aqi2/tests/test_scope_privacy.py:40 test_empty_group_is_noop, mud/aqi/social/group_memory.py:38 refresh | internal |
| 38 | `refresh` | `(group_id)` | 用一次便宜调用把最近一天压成几句话（夜间跑）。 | mud/aqi/social/group_memory.py:13 get, mud/aqi/social/group_memory.py:24 recent_lines, mud/aqi/core/llmcfg.py:57 ask_system, mud/aqi/social/group_memory.py:19 save_block | mud/reflect3.py:156 main | prod |

## import

- `time`   (L4)
- `aqi.core` runtime  (L5)
- `bus`   (L28)
- `aqi.core` llmcfg  (L48)