# mud/aqi/social/notable.py

> `aqi.social.notable` · 110 行 · 状态 entry · 最后提交 2026-10-30 07:51

值得注意的信息：从原始屏幕抽取"对当下有用"的知识（价格/货物/NPC 的话/提示）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `extract` | `(raw, room, npcs)` | — | mud/aqi/mind/plan.py:19 set | mud/plugins/notable_facts/main.py:6 on_action, mud/aqi2/tests/test_notable_llm.py:37 test_extract_no_longer_writes_dialogue_or_nickname, mud/tests/test_core.py:99 test_notable, mud/aqi2/tests/test_water_facts.py:106 test_notable_no_longer_writes_water_food_noise, mud/aqi2/tests/test_water_facts.py:149 test_notable_ignores_chat_nicknames | prod |
| 34 | `observe_notes` | `(raw, room, llm, timeout)` | A2：LLM 读 raw，产出值得记的地点/对话事实；程序只校验 evidence。 | — | mud/plugins/notable_facts/main.py:6 on_action, mud/aqi2/tests/test_notable_llm.py:19 test_llm_note_with_evidence_is_accepted, mud/aqi2/tests/test_notable_llm.py:27 test_llm_note_without_evidence_is_rejected, mud/aqi2/tests/test_notable_llm.py:32 test_llm_note_from_chat_line_is_rejected | prod |
| 80 | `save` | `(facts, room)` | — | mud/aqi/memory/facade.py:74 put | mud/plugins/notable_facts/main.py:6 on_action | prod |
| 98 | `recent` | `(k, room)` | — | — | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` MUD  (L6)
- `json`   (L7)
- `os`   (L7)
- `re`   (L7)
- `aqi.core.paths` rt  (L9)
- `aqi.core` store  (L84)
- `aqi.memory` facade  (L85)
- `aqi.core` llmcfg  (L52)