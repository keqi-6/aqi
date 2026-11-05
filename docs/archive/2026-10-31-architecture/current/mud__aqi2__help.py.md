# mud/aqi2/help.py

> `aqi2.help` · 27 行 · 状态 unreachable · 最后提交 2026-10-28 09:06

解析游戏 help 输出：主题、命令目录。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `topics` | `(raw)` | — | mud/aqi/mind/plan.py:19 set | — | prod |
| 7 | `commands` | `(raw)` | 从 help cmds 抽命令词；按帮助页出现的分类粗分。 | — | mud/aqi2/tests/test_help.py:5 test_topics_commands, mud/aqi2/capabilities.py:24 Capabilities.from_help | prod |
| 26 | `clean` | `(raw)` | — | — | — | prod |

## import

- `re`   (L2)