# mud/aqi2/mind.py

> `aqi2.mind` · 77 行 · 状态 unreachable · 最后提交 2026-10-28 09:13

需求与候选：从 Body/Room 事实产生驱力和候选，只评分，不执行。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 23 | `drives` | `(body)` | — | — | mud/aqi2/mind.py:71 choose | prod |
| 40 | `candidates` | `(body, room, inventory, containers)` | — | — | mud/aqi2/mind.py:71 choose | prod |
| 61 | `score` | `(c, drv)` | — | — | mud/aqi2/mind.py:71 choose | prod |
| 71 | `choose` | `(body, room, inventory, containers)` | — | mud/aqi2/mind.py:23 drives, mud/aqi2/mind.py:40 candidates, mud/aqi2/mind.py:61 score | — | prod |

## import

- `dataclasses` dataclass  (L2)
- `dataclasses` field  (L2)
- `aqi2.observe` parse  (L3)