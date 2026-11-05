# mud/aqi2/ask.py

> `aqi2.ask` · 184 行 · 状态 live · 最后提交 2026-10-28 14:18

ask 协议：先发现话题，再问；回答分类，不把噪声/未知当信息。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 28 | `parse_command` | `(cmd)` | — | — | mud/aqi2/tests/test_ask_protocol.py:7 test_parse_command, mud/aqi2/ask.py:87 classify, mud/aqi2/ask.py:160 run | internal |
| 38 | `_clean` | `(raw)` | — | — | mud/aqi2/ask.py:52 parse_all, mud/aqi2/ask.py:70 _answer_lines, mud/aqi/mind/understand.py:98 _norm | prod |
| 52 | `parse_all` | `(raw)` | — | mud/aqi2/ask.py:38 _clean | mud/aqi2/tests/test_ask_protocol.py:15 test_parse_all_topics, mud/aqi2/ask.py:87 classify | prod |
| 70 | `_answer_lines` | `(raw)` | — | mud/aqi2/ask.py:38 _clean | mud/aqi2/ask.py:74 extract_answer | internal |
| 74 | `extract_answer` | `(raw)` | — | mud/aqi2/ask.py:70 _answer_lines | mud/aqi2/ask.py:87 classify | internal |
| 87 | `classify` | `(cmd, raw, topics)` | — | mud/aqi2/ask.py:28 parse_command, mud/aqi2/ask.py:52 parse_all, mud/aqi2/ask.py:74 extract_answer | mud/aqi2/tests/test_ask_protocol.py:21 test_classify_absent_and_too_fast, mud/aqi2/tests/test_ask_protocol.py:28 test_classify_no_info_and_valid, mud/aqi2/tests/test_ask_protocol.py:46 test_classify_all_list, mud/aqi2/ask.py:160 run | internal |
| 122 | `target_in_state` | `(state, npc)` | — | — | mud/aqi2/tests/test_ask_protocol.py:53 test_target_only_from_state | test-only |
| 132 | `should_wait` | `(last_ts, now)` | — | — | mud/aqi2/tests/test_ask_protocol.py:98 test_should_wait, mud/aqi2/ask.py:160 run | internal |
| 139 | `_send` | `(send, cmd)` | — | — | mud/aqi2/ask.py:160 run | prod |
| 146 | `_record` | `(world, npc, topic, res, raw)` | — | — | mud/aqi2/ask.py:160 run | prod |
| 160 | `run` | `(cmd, state, world, send, sleep, now)` | 执行一次 ask；不替 LLM 决定 topic 是否“允许”。 | mud/aqi2/ask.py:28 parse_command, mud/aqi2/ask.py:132 should_wait, mud/aqi2/ask.py:139 _send, mud/aqi2/ask.py:87 classify, mud/aqi2/ask.py:146 _record | mud/aqi2/tests/test_ask_protocol.py:59 test_run_allows_unlisted_probe_and_records, mud/aqi2/tests/test_ask_protocol.py:74 test_run_allows_absent_target_and_records, mud/aqi2/tests/test_ask_protocol.py:86 test_run_explicit_ask_all_stores_topics, mud/aqi2/loop.py:112 one_tick | prod |

## import

- `re`   (L6)
- `time`   (L7)