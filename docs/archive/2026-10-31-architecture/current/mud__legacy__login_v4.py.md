# mud/legacy/login_v4.py

> `legacy.login_v4` · 53 行 · 状态 legacy · 最后提交 2026-10-27 16:50

登录 v4：只看最后 120 字符判断当前提示，避免被历史文本误导。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `tail` | `(n)` | — | — | — | prod |
| 17 | `send` | `(s, wait)` | — | — | — | prod |
| 21 | `alive` | `()` | — | — | — | prod |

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