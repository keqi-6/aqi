# mud/aqi2/probe_help.py

> `aqi2.probe_help` · 38 行 · 状态 entry · 最后提交 2026-10-28 09:06

抓取游戏 help 体系，支持分页。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `page` | `(cli, cmd, limit)` | — | — | mud/aqi2/probe_help.py:21 main | prod |
| 21 | `main` | `()` | — | mud/aqi2/probe_help.py:8 page | — | prod |

## import

- `json`   (L2)
- `os`   (L2)
- `sys`   (L2)
- `time`   (L2)
- `aqi2.transport` MudCLI  (L4)