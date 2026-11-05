# mud/capgraph.py

> `capgraph` · 61 行 · 状态 entry · 最后提交 2026-10-27 16:50

能力/数据流图：谁写、谁读同一份东西（比 import 图更接近真实联系）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 22 | `name` | `(p)` | — | — | mud/capgraph.py:27 scan | prod |
| 27 | `scan` | `()` | — | mud/aqi/mind/plan.py:19 set, mud/capgraph.py:22 name | mud/capgraph.py:43 main | internal |
| 43 | `main` | `()` | — | mud/capgraph.py:27 scan | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` ROOT  (L4)
- `aqi.core.paths` MUD  (L4)
- `os`   (L5)
- `re`   (L5)
- `json`   (L5)
- `collections` defaultdict  (L6)