# mud/aqi2/probe_mechanics.py

> `aqi2.probe_mechanics` · 34 行 · 状态 entry · 最后提交 2026-10-28 09:06

受控机制实验：CLI raw 记录；默认只读，--actions 才试 fill/drink/sleep。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `main` | `()` | — | mud/aqi/core/envelope.py:40 parse | — | prod |

## import

- `argparse`   (L2)
- `json`   (L2)
- `os`   (L2)
- `sys`   (L2)
- `time`   (L2)
- `aqi2.transport` MudCLI  (L4)
- `aqi2.observe` parse  (L5)