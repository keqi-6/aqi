# mud/aqi/game/execution.py

> `aqi.game.execution` · 11 行 · 状态 orphan · 最后提交 2026-10-28 07:27

执行层：把一条游戏命令交给 CLI 身体，只返回原始回显。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 3 | `Executor.__init__` | `(self, body)` | — | — | — | ? |
| 6 | `Executor.send` | `(self, cmd, timeout)` | — | — | — | prod |
| 10 | `send_wait` | `(body, cmd, timeout)` | — | — | — | prod |

## import
