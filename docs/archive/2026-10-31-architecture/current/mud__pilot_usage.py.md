# mud/pilot_usage.py

> `pilot_usage` · 42 行 · 状态 entry · 最后提交 2026-10-27 10:55

把 DSH 试点的 token 用量记进我们的账本（照 chat/game 同样口径）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 7 | `collect` | `()` | — | — | mud/pilot_usage.py:24 main | prod |
| 24 | `main` | `()` | — | mud/pilot_usage.py:7 collect, mud/aqi/mind/plan.py:19 set | — | prod |

## import

- `json`   (L2)
- `os`   (L2)
- `time`   (L2)
- `glob`   (L2)