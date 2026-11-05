# mud/legacy/login_v3.py

> `legacy.login_v3` · 55 行 · 状态 legacy · 最后提交 2026-10-27 16:50

登录 v3：按"当前提示"推进，每个提示只答一次；成功判据是看到房间描述。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `text` | `()` | — | — | — | prod |
| 16 | `send` | `(s, wait)` | — | — | — | prod |
| 20 | `alive` | `()` | — | — | — | prod |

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