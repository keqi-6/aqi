# mud/qq_metrics.py

> `qq_metrics` · 35 行 · 状态 entry · 最后提交 2026-10-27 16:50

QQ 侧可观测：延迟分位、回复率、近一小时活跃。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `pct` | `(xs, p)` | — | — | mud/qq_metrics.py:15 main | prod |
| 15 | `main` | `()` | — | mud/qq_metrics.py:11 pct | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` MUD  (L4)
- `aqi.core.paths` DATA  (L4)
- `json`   (L5)
- `time`   (L5)
- `pathlib` Path  (L6)