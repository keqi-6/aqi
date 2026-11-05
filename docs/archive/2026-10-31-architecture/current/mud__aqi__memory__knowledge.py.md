# mud/aqi/memory/knowledge.py

> `aqi.memory.knowledge` · 63 行 · 状态 live · 最后提交 2026-10-29 12:17

知识层（统一存储的适配器）：对外 API 不变，底层写进 core.store 的 facts。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `_supersede` | `(topic, text)` | 同一话题的新事实，旧的就失效（Mem0 式覆盖）。 | mud/aqi/memory/facade.py:48 invalidate_where | mud/aqi/memory/knowledge.py:14 add | internal |
| 14 | `add` | `(topic, text, source, conf)` | — | mud/aqi/memory/knowledge.py:6 _supersede, mud/aqi/memory/facade.py:133 remember_fact | mud/aqi/mind/learn_cmd.py:20 record, mud/aqi2/tests/test_memory_facade.py:132 test_knowledge_conflict_has_provenance, mud/aqi/game/refresh.py:161 quest | prod |
| 22 | `search` | `(query, k, min_conf, world)` | — | mud/aqi/core/store.py:115 query | mud/aqi/mind/chain.py:16 _kb, mud/aqi/game/context.py:4 build | prod |
| 25 | `_load` | `()` | 兼容旧调用：返回全量（含 kind→topic 映射）。 | — | — | prod |
| 33 | `_save` | `(items)` | — | — | — | prod |
| 36 | `confirm` | `(keyword)` | — | mud/aqi/memory/facade.py:28 adjust_conf | mud/aqi/game/context_learning.py:4 learn_context | prod |
| 45 | `contradict` | `(keyword, evidence)` | — | mud/aqi/memory/facade.py:28 adjust_conf | mud/aqi/game/context_learning.py:4 learn_context | prod |
| 54 | `invalidate` | `(fact_id, reason, new_text, source)` | — | mud/aqi/memory/facade.py:61 invalidate, mud/aqi/memory/facade.py:74 put, mud/aqi/memory/facade.py:79 update | — | prod |

## import

- `time`   (L2)
- `aqi.core` store  (L3)
- `aqi.memory` facade  (L4)
- `sqlite3`   (L27)
- `sqlite3`   (L37)
- `sqlite3`   (L46)