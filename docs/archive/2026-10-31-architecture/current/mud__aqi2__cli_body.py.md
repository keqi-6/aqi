# mud/aqi2/cli_body.py

> `aqi2.cli_body` · 27 行 · 状态 live · 最后提交 2026-10-29 08:17

CLI Body：让现有 aqi.body.Body 走 aqi2 的 Unix socket。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `CLIClient.__init__` | `(self, timeout)` | — | — | — | ? |
| 15 | `CLIClient.send` | `(self, cmd, timeout)` | — | mud/aqi2/cli.py:7 send | — | prod |
| 24 | `CLIBody.__init__` | `(self)` | — | — | — | ? |

## import

- `os`   (L5)
- `aqi.body` body  (L6)
- `aqi2` cli  (L7)