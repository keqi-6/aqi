# mud/aqi2/commands.py

> `aqi2.commands` · 12 行 · 状态 unreachable · 最后提交 2026-10-28 09:13

命令规范化：游戏物品 id 通常是小写；显示名保留大写。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 5 | `canonical` | `(cmd)` | — | — | mud/aqi2/tests/test_commands.py:4 test_norm, mud/aqi2/session.py:21 Session.run | prod |

## import

- `re`   (L2)