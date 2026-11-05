# mud/aqi2/context.py

> `aqi2.context` · 142 行 · 状态 live · 最后提交 2026-10-29 08:21

ContextPack：决策前的只读上下文。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `_active_intention` | `()` | — | mud/aqi/mind/intentions.py:56 all | mud/aqi2/context.py:108 build | internal |
| 21 | `_task` | `(world)` | — | mud/aqi/mind/quest.py:47 parse | mud/aqi2/context.py:108 build | internal |
| 32 | `_route` | `(state)` | — | mud/aqi/mind/route.py:112 toward_room | mud/aqi/game/turn.py:20 take, mud/aqi2/context.py:108 build | prod |
| 46 | `_gaps` | `()` | — | mud/aqi/mind/info.py:18 gaps | mud/aqi2/context.py:108 build | internal |
| 62 | `_npc_topics` | `(world)` | — | — | mud/aqi2/context.py:108 build | internal |
| 72 | `_attempts` | `(world)` | — | — | mud/aqi2/context.py:108 build | internal |
| 84 | `_help` | `(world)` | — | — | mud/aqi2/context.py:108 build | internal |
| 102 | `_cmd_log` | `(world)` | — | — | mud/aqi2/context.py:108 build | internal |
| 108 | `build` | `(state, world)` | — | mud/aqi2/context.py:21 _task, mud/aqi2/context.py:9 _active_intention, mud/aqi2/context.py:32 _route, mud/aqi2/context.py:46 _gaps, mud/aqi2/context.py:62 _npc_topics, mud/aqi2/context.py:72 _attempts, mud/aqi2/context.py:84 _help, mud/aqi2/context.py:102 _cmd_log | mud/aqi2/tests/test_context.py:8 test_build_has_task_route_gaps_ask_and_is_readonly, mud/aqi2/tests/test_context.py:38 test_build_tolerates_missing_modules, mud/aqi2/loop.py:112 one_tick | prod |

## import

- `time`   (L6)
- `aqi.core` runtime  (L11)
- `aqi.mind` intentions  (L12)
- `aqi.mind` quest  (L23)
- `aqi.mind` route  (L34)
- `aqi.mind` info  (L48)