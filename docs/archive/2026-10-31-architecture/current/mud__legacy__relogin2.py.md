# mud/legacy/relogin2.py

> `legacy.relogin2` · 63 行 · 状态 legacy · 最后提交 2026-10-27 16:50

状态机登录：只按当前提示动作，每个提示只回应一次；密码错就停。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `tail` | `(n)` | — | — | — | prod |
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