# mud/aqi/memory/memory_os.py

> `aqi.memory.memory_os` · 160 行 · 状态 entry · 最后提交 2026-10-29 12:17

记忆调度（照 MemoryOS / Mem0 / sleep-time 的思路做精简版）：

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 18 | `_rows` | `(ns, world)` | — | — | mud/aqi/memory/memory_os.py:38 working, mud/aqi/memory/memory_os.py:43 cold_out, mud/aqi/memory/memory_os.py:65 summarize_day, mud/aqi/memory/memory_os.py:96 promote | prod |
| 28 | `heat` | `(row, now)` | — | mud/aqi/core/store.py:49 _ts | mud/aqi/memory/memory_os.py:38 working, mud/aqi/memory/memory_os.py:43 cold_out, mud/aqi/memory/memory_os.py:96 promote, mud/tests/test_core.py:315 test_memory_heat | internal |
| 38 | `working` | `(k, ns, world)` | — | mud/aqi/memory/memory_os.py:18 _rows, mud/aqi/memory/memory_os.py:28 heat | mud/mcp_server.py:77 _persona, mud/brain.py:167 _observe_ctx | prod |
| 43 | `cold_out` | `(days, ns, dry)` | 把低热度、太老的流水降级（importance 降到 0.1，检索排序自然靠后）。 | mud/aqi/memory/memory_os.py:18 _rows, mud/aqi/memory/memory_os.py:28 heat, mud/aqi/memory/facade.py:79 update | mud/aqi2/tests/test_cold_out_keeps_llm_memory.py:11 test_cold_out_skips_llm_memory, mud/aqi/memory/memory_os.py:131 run | internal |
| 65 | `summarize_day` | `(day, max_items, world)` | 把某天的经历蒸馏成几条可检索的事实（一趟 LLM，空闲时跑）。 | mud/aqi/memory/memory_os.py:18 _rows, mud/aqi/memory/memory_os.py:89 _world_of, mud/aqi/core/llmcfg.py:57 ask_system, mud/aqi/memory/facade.py:74 put | mud/aqi/memory/memory_os.py:131 run | internal |
| 89 | `_world_of` | `(i)` | — | — | mud/aqi/memory/memory_os.py:65 summarize_day | internal |
| 96 | `promote` | `(k, world, dry)` | 晋升：工作记忆里最热的那几条，提炼成长期事实，原事件降权。 | mud/aqi/memory/memory_os.py:28 heat, mud/aqi/memory/memory_os.py:18 _rows, mud/aqi/core/store.py:195 get, mud/aqi/core/llmcfg.py:57 ask_system, mud/aqi/memory/facade.py:74 put, mud/aqi/core/store.py:184 set_meta | mud/aqi/memory/memory_os.py:131 run | internal |
| 123 | `_spent` | `()` | — | mud/budget.py:174 total | mud/aqi/memory/memory_os.py:131 run | internal |
| 131 | `run` | `(dry, do_llm)` | — | mud/aqi/memory/memory_os.py:43 cold_out, mud/aqi/memory/memory_os.py:123 _spent, mud/aqi/memory/skills.py:50 embed_all, mud/aqi/memory/memory_os.py:65 summarize_day, mud/aqi/memory/memory_os.py:96 promote | — | prod |

## import

- `os`   (L6)
- `sys`   (L6)
- `os`   (L8)
- `sys`   (L8)
- `aqi.core.paths` MUD  (L10)
- `json`   (L11)
- `math`   (L11)
- `sqlite3`   (L11)
- `sys`   (L11)
- `time`   (L11)
- `aqi.core` store  (L13)
- `aqi.memory` facade  (L14)
- `aqi.core` llmcfg  (L67)
- `aqi.core` llmcfg  (L98)
- `budget`   (L125)
- `aqi.memory` skills  (L138)
- `aqi.memory` skills  (L147)