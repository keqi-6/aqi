# mud/legacy/relogin.py

> `legacy.relogin` · 59 行 · 状态 legacy · 最后提交 2026-10-27 16:50

一次性、可验证的登录：不重试，失败就停，避免把账号试锁。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `tail` | `(n)` | — | — | — | prod |
| 18 | `send` | `(s, wait)` | — | — | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` MUD  (L4)
- `json`   (L5)
- `os`   (L5)
- `signal`   (L5)
- `subprocess`   (L5)
- `sys`   (L5)
- `time`   (L5)