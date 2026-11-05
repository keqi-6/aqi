# legacy/agent2.py

> `legacy.agent2` · 145 行 · 状态 legacy · 最后提交 2026-10-27 05:16

阿栖自己玩 MUD：MH 抽取状态 → DH 决策 → 写日志。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `llm_raw` | `(system, user, max_tokens, temp)` | — | — | — | dead |
| 28 | `llm` | `(system, user, temp, max_tokens)` | — | — | — | prod |
| 65 | `read_tail` | `(n)` | — | — | — | prod |
| 70 | `parse_state` | `(t)` | — | — | — | dead |
| 78 | `send` | `(cmd)` | — | — | — | prod |

## import

- `json`   (L2)
- `os`   (L2)
- `re`   (L2)
- `time`   (L2)
- `urllib.request`   (L2)
- `datetime`   (L2)