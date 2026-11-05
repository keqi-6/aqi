# mud/aqi/memory/judge.py

> `aqi.memory.judge` · 193 行 · 状态 live · 最后提交 2026-10-30 04:18

记忆判断：由 LLM 决定这一段经历值不值得记、记住什么、多重要。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 20 | `_materials` | `(results, loc, allout)` | — | — | mud/aqi/memory/judge.py:33 reflect_turn | internal |
| 33 | `reflect_turn` | `(world, results, loc, allout, llm)` | 返回写入的条目；LLM 不可用/格式坏返回 None，不写任何东西。 | mud/aqi/memory/judge.py:20 _materials, mud/aqi/memory/facade.py:74 put, mud/aqi/memory/judge.py:82 _learn_items | mud/aqi2/tests/test_memory_judge.py:25 test_llm_decides_what_to_remember, mud/aqi2/tests/test_memory_judge.py:39 test_empty_remember_writes_nothing, mud/aqi2/tests/test_memory_judge.py:47 test_bad_json_returns_none_and_writes_nothing, mud/aqi2/tests/test_memory_judge.py:55 test_at_most_three_and_skip_invalid, mud/aqi2/tests/test_memory_judge.py:68 test_llm_can_learn_a_working_action, mud/aqi2/tests/test_memory_judge.py:80 test_learn_without_cmd_skipped, mud/brain.py:416 main | prod |
| 82 | `_learn_items` | `(d)` | LLM 判断出的有效/无效行为：写 skills（计数兼容）与 lessons（有教训时）。 | mud/aqi/memory/facade.py:74 put | mud/aqi/memory/judge.py:33 reflect_turn | internal |
| 119 | `reflect_chat` | `(lines, group, private, llm, source, extra_meta)` | 群聊/私聊后的记忆判断；可见性由调用方定，不交给 LLM。 | mud/aqi/memory/facade.py:74 put | mud/aqi2/tests/test_memory_judge_chat.py:17 test_llm_writes_private_chat_memory, mud/aqi2/tests/test_memory_judge_chat.py:31 test_chat_empty_remember_writes_nothing, mud/aqi2/tests/test_memory_judge_chat.py:38 test_chat_bad_json_returns_none, mud/aqi2/tests/test_qq_memory_async.py:61 test_backfill_can_tag_source_and_meta, mud/aqi/memory/judge.py:165 reflect_chat_async | internal |
| 165 | `reflect_chat_async` | `(lines, group, private, llm, spawn, on_done, source, extra_meta)` | 把一次对话后的记忆判断放到后台，不让发送路径等 LLM。 | mud/aqi/memory/judge.py:119 reflect_chat, mud/aqi/mind/jqexp.py:23 on_done, mud/aqi2/tests/test_qq_memory_async.py:36 spawn | mud/aqi2/tests/test_qq_memory_async.py:28 test_async_writer_actually_writes, mud/aqi2/tests/test_qq_memory_async.py:50 test_async_writer_swallows_llm_failure, mud/aqi2/tests/test_qq_memory_async.py:75 test_default_spawn_returns_a_thread, plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent | prod |
| 174 | `_run` | `()` | — | — | — | internal |

## import

- `json`   (L6)
- `aqi.core` store  (L52)
- `aqi.memory` facade  (L53)
- `aqi.core` store  (L84)
- `aqi.memory` facade  (L85)
- `aqi.core` store  (L140)
- `aqi.memory` facade  (L141)
- `threading`   (L190)
- `aqi.core` llmcfg  (L36)
- `aqi.core` llmcfg  (L126)