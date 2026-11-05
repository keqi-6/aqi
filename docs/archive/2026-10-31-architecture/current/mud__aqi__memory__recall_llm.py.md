# mud/aqi/memory/recall_llm.py

> `aqi.memory.recall_llm` · 60 行 · 状态 live · 最后提交 2026-10-29 07:31

召回判断：程序只给宽候选，由 LLM 按此刻处境选“该想起哪几条”。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `_situation` | `(world, state)` | — | — | mud/aqi/game/context.py:4 build | prod |
| 27 | `select` | `(query, situation, candidates, k, llm)` | 返回选中的候选（保持原对象）；LLM 不可用/格式坏时回退前 k 条。 | mud/aqi/mind/plan.py:19 set | mud/aqi2/tests/test_recall_llm.py:25 test_llm_picks_relevant_memories, mud/aqi2/tests/test_recall_llm.py:33 test_empty_selection_returns_empty, mud/aqi2/tests/test_recall_llm.py:39 test_bad_json_falls_back_to_program_order, mud/aqi2/tests/test_recall_llm.py:45 test_out_of_range_ids_ignored, mud/aqi/game/context.py:4 build | prod |

## import

- `json`   (L6)
- `aqi.core` llmcfg  (L33)