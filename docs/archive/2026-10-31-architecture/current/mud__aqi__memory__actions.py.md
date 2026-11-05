# mud/aqi/memory/actions.py

> `aqi.memory.actions` · 102 行 · 状态 entry · 最后提交 2026-10-29 12:17

动作知识：不是"我知道有哪些命令"，而是"她试过哪些、结果如何"。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `_get` | `(cmd)` | — | mud/aqi/core/store.py:115 query | mud/aqi/memory/actions.py:24 note | internal |
| 24 | `note` | `(cmd, ok, output, diff, kind)` | 记录一次尝试：成功/失败、看到了什么、状态怎么变。 | mud/aqi/memory/actions.py:17 _get, mud/aqi/memory/facade.py:79 update, mud/aqi/memory/facade.py:74 put | mud/plugins/stage_learn/main.py:2 stage_learn, mud/aqi2/learn.py:9 record_action, mud/aqi/game/learning.py:164 confirm_pending, mud/tests/test_core.py:1907 test_actions | prod |
| 47 | `learn_help` | `(cmd, help_text)` | help <cmd> 的产出：这是游戏自己告诉她的，比任何人的解释可靠。 | mud/aqi/memory/facade.py:74 put | mud/aqi2/learn.py:18 record_help, mud/aqi/game/action_runner.py:55 run_commands | prod |
| 54 | `known` | `()` | — | mud/aqi/core/store.py:115 query | mud/aqi/memory/actions.py:57 brief, mud/tests/test_core.py:1907 test_actions | prod |
| 57 | `brief` | `(n)` | 给决策上下文的一行摘要：试过的命令成/败 + 游戏说明。 | mud/aqi/memory/actions.py:54 known, mud/aqi/core/store.py:115 query | mud/aqi2/learn.py:27 known_summary, mud/aqi/mind/mind.py:117 _action_brief | prod |
| 76 | `suggest` | `(known_cmds)` | 挑一个还没试过的命令（来自游戏自己的命令表）。 | mud/aqi/mind/plan.py:19 set, mud/aqi/core/store.py:115 query | mud/aqi/mind/autonomy.py:50 opportunities, mud/tests/test_core.py:1907 test_actions | prod |

## import

- `os`   (L6)
- `sys`   (L6)
- `os`   (L8)
- `sys`   (L8)
- `aqi.core.paths` MUD  (L10)
- `json`   (L11)
- `aqi.core` store  (L12)
- `aqi.memory` facade  (L13)
- `re`   (L89)
- `sqlite3`   (L31)