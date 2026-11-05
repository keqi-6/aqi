# mud/aqi/social/npc_ask.py

> `aqi.social.npc_ask` · 103 行 · 状态 live · 最后提交 2026-10-30 04:50

问 NPC：靠试错学，不靠隐藏指令。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/npc_ask.py:50 parse, mud/aqi/social/npc_ask.py:77 topics, mud/aqi/social/npc_ask.py:80 next_topics, mud/aqi/social/npc_ask.py:90 tried, mud/aqi/social/npc_ask.py:94 retryable | prod |
| 20 | `save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/social/npc_ask.py:50 parse | prod |
| 23 | `_response_body` | `(out)` | 去掉命令回显和"你向X打听"这种过程句，只留 NPC 的回答。 | — | mud/aqi/social/npc_ask.py:50 parse | internal |
| 33 | `_substantive` | `(text)` | 有没有可验证的信息：地点、方向、人、条件、数字。 | mud/aqi/world/map.py:24 load | mud/aqi/social/npc_ask.py:50 parse | internal |
| 50 | `parse` | `(npc, topic, out)` | — | mud/aqi/social/npc_ask.py:17 load, mud/aqi/social/npc_ask.py:23 _response_body, mud/aqi/social/npc_ask.py:20 save, mud/aqi/social/npc_ask.py:33 _substantive | mud/aqi/game/action_runner.py:55 run_commands, mud/tests/test_core.py:1121 test_npc_busy, mud/tests/test_core.py:1133 test_npc_absent, mud/tests/test_core.py:1145 test_quest_done_requires_answer, mud/tests/test_core.py:1158 test_ask_confirmation | prod |
| 77 | `topics` | `(npc)` | — | mud/aqi/social/npc_ask.py:17 load | mud/aqi/game/progress.py:4 record_progress, mud/aqi/social/npc_ask.py:102 known, mud/tests/test_core.py:1145 test_quest_done_requires_answer | prod |
| 80 | `next_topics` | `(npc)` | 先问已经有效的；没有就试一个没试过的常见话题。 | mud/aqi/social/npc_ask.py:17 load, mud/aqi/mind/plan.py:19 set | — | dead |
| 90 | `tried` | `(npc)` | — | mud/aqi/social/npc_ask.py:17 load | mud/aqi/game/commands.py:18 sanitize, mud/aqi/mind/progress.py:25 opportunities, mud/aqi/mind/info.py:112 choose, mud/tests/test_core.py:1121 test_npc_busy, mud/tests/test_core.py:1133 test_npc_absent | prod |
| 94 | `retryable` | `(npc, topic)` | 只给未成功、且重试次数 <1 的 topic 一次机会；旧数据 attempts=0。 | mud/aqi/social/npc_ask.py:17 load | mud/aqi2/tests/test_ask_retry.py:7 test_retry_once, mud/aqi/game/commands.py:18 sanitize | prod |
| 102 | `known` | `(npc)` | — | mud/aqi/social/npc_ask.py:77 topics | — | prod |

## import

- `sys`   (L6)
- `re`   (L6)
- `time`   (L6)
- `aqi.core` runtime  (L8)
- `json`   (L38)
- `os`   (L38)
- `aqi.world` map  (L39)