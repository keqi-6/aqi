# mud/aqi/mind/jqexp.py

> `aqi.mind.jqexp` · 44 行 · 状态 live · 最后提交 2026-10-28 00:37

jq 的经验价值：不是任务，是她学到"没头绪时看一眼有线索"。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/jqexp.py:18 on_jq, mud/aqi/mind/jqexp.py:23 on_done, mud/aqi/mind/jqexp.py:26 on_reward, mud/aqi/mind/jqexp.py:29 value, mud/aqi/mind/jqexp.py:38 note | prod |
| 15 | `save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/mind/jqexp.py:18 on_jq, mud/aqi/mind/jqexp.py:23 on_done, mud/aqi/mind/jqexp.py:26 on_reward | prod |
| 18 | `on_jq` | `(has_hint)` | — | mud/aqi/mind/jqexp.py:12 load, mud/aqi/mind/jqexp.py:15 save | mud/aqi/game/refresh.py:161 quest, mud/tests/test_core.py:1210 test_jq_exp | prod |
| 23 | `on_done` | `()` | — | mud/aqi/mind/jqexp.py:12 load, mud/aqi/mind/jqexp.py:15 save | mud/aqi/memory/judge.py:165 reflect_chat_async, mud/aqi/game/refresh.py:161 quest, mud/tests/test_core.py:1210 test_jq_exp | prod |
| 26 | `on_reward` | `()` | — | mud/aqi/mind/jqexp.py:12 load, mud/aqi/mind/jqexp.py:15 save | mud/aqi/game/action_runner.py:55 run_commands, mud/tests/test_core.py:1210 test_jq_exp | prod |
| 29 | `value` | `(idle)` | 没头绪时，jq 值多少。兑现过越高；从没兑现过也不会为 0（至少给线索）。 | mud/aqi/mind/jqexp.py:12 load | mud/tests/test_core.py:1210 test_jq_exp | prod |
| 38 | `note` | `()` | — | mud/aqi/mind/jqexp.py:12 load | mud/aqi/mind/selfstate.py:356 brief, mud/tests/test_core.py:1210 test_jq_exp | prod |

## import

- `sys`   (L6)
- `time`   (L6)
- `aqi.core` runtime  (L8)