# mud/legacy/login.py

> `legacy.login` · 45 行 · 状态 legacy · 最后提交 2026-10-27 16:50

稳定登录：按屏幕状态推进，直到出现提示符。比死等固定字符串可靠。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `tail` | `(n)` | — | — | mud/legacy/login.py:24 run | prod |
| 17 | `send` | `(s, wait)` | — | — | mud/legacy/login.py:24 run | prod |
| 21 | `done` | `(t)` | — | — | — | prod |
| 24 | `run` | `(timeout)` | — | mud/legacy/login.py:10 tail, mud/legacy/login.py:17 send | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` MUD  (L4)
- `json`   (L5)
- `os`   (L5)
- `re`   (L5)
- `sys`   (L5)
- `time`   (L5)