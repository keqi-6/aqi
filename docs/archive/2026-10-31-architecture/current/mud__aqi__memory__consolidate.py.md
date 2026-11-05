# mud/aqi/memory/consolidate.py

> `aqi.memory.consolidate` · 47 行 · 状态 entry · 最后提交 2026-10-29 12:15

记忆巩固：清掉重复的动作流水，合并相同文本，让事件库不被噪声淹没。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 14 | `norm` | `(t)` | — | — | mud/aqi/memory/consolidate.py:19 main | internal |
| 19 | `main` | `(keep)` | — | mud/aqi/memory/consolidate.py:14 norm, mud/aqi/memory/facade.py:61 invalidate | mud/aqi2/tests/test_consolidate_keeps_llm_memory.py:17 test_llm_memory_survives_expiry | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `re`   (L9)
- `sys`   (L9)
- `time`   (L9)
- `aqi.core` store  (L11)
- `aqi.memory` facade  (L12)
- `sqlite3`   (L20)
- `sqlite3`   (L33)
- `time`   (L33)