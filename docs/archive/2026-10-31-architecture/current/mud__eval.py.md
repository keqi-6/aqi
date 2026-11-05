# mud/eval.py

> `eval` · 58 行 · 状态 entry · 最后提交 2026-10-28 17:46

评测：她能不能活。跑一段，记录关键指标，作为改动的对照基线。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `spend_today` | `()` | — | — | mud/eval.py:21 main | internal |
| 21 | `main` | `(steps)` | — | mud/eval.py:33 kind, mud/eval.py:12 spend_today | — | prod |
| 33 | `kind` | `(task)` | — | — | mud/eval.py:21 main | prod |

## import

- `os`   (L5)
- `sys`   (L5)
- `aqi.core.paths` MUD  (L7)
- `json`   (L8)
- `os`   (L8)
- `subprocess`   (L8)
- `sys`   (L8)
- `time`   (L8)