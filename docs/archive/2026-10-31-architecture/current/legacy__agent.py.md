# legacy/agent.py

> `legacy.agent` · 81 行 · 状态 legacy · 最后提交 2026-10-27 05:16

让阿栖自己玩：读取 MUD 屏幕，调用 LLM 决定下一步，写入输入队列。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 23 | `read_tail` | `(n)` | — | — | — | prod |
| 31 | `ask` | `(screen)` | — | — | — | prod |
| 44 | `san` | `(cmd)` | — | — | — | dead |

## import

- `json`   (L2)
- `os`   (L2)
- `re`   (L2)
- `time`   (L2)
- `urllib.request`   (L2)