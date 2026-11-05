# mud/session.py

> `session` · 66 行 · 状态 entry · 最后提交 2026-10-27 09:12

保持长连接的 MUD 会话：输出写日志，输入从队列文件读。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `clean` | `(b)` | — | — | — | prod |

## import

- `socket`   (L2)
- `time`   (L2)
- `re`   (L2)
- `os`   (L2)
- `select`   (L2)
- `sys`   (L2)