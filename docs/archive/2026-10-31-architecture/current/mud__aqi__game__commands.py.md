# mud/aqi/game/commands.py

> `aqi.game.commands` · 75 行 · 状态 live · 最后提交 2026-10-30 09:39

命令清理：把模型给的命令变成当前状态下可执行的命令。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `clear_room_advice` | `(world, loc)` | bad_dir 属于当前房间；换房清空，避免旧房间的方向限制被当现在。 | — | mud/aqi/game/refresh.py:5 context, mud/aqi2/tests/test_bad_dir_room.py:24 test_clear_when_room_changes, mud/aqi2/tests/test_bad_dir_room.py:31 test_keep_when_same_room | prod |
| 18 | `sanitize` | `(raw_commands, state, world)` | — | mud/aqi/social/npc_ask.py:90 tried, mud/aqi/social/npc_ask.py:94 retryable, mud/aqi/mind/info.py:52 bed_here, mud/aqi/body/containers.py:62 peek, mud/aqi/mind/info.py:63 known_water, mud/aqi/mind/plan.py:19 set | mud/aqi2/tests/test_ask_topic.py:7 test_ask_topic_punctuation, mud/aqi2/tests/test_bad_dir_room.py:15 test_sanitize_records_room_for_bad_dir, mud/aqi2/tests/test_survival_local_water.py:59 test_empty_hulu_becomes_plain_drink_at_water, mud/aqi/game/turn.py:20 take, mud/tests/test_core.py:1779 test_commands_sanitize | prod |

## import

- `re`   (L4)
- `aqi.body` canon  (L5)
- `aqi.core.num` num  (L6)
- `aqi.social` npc_ask  (L31)
- `aqi.mind` info  (L44)
- `aqi.body` containers  (L54)
- `aqi.mind` info  (L55)