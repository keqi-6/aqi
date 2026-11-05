# mud/aqi/mind/wm.py

> `aqi.mind.wm` · 41 行 · 状态 entry · 最后提交 2026-10-27 11:22

工作记忆：有限容量，候选按显著度竞争进入。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `est_tokens` | `(s)` | — | — | mud/aqi/mind/wm.py:16 assemble | internal |
| 16 | `assemble` | `(candidates)` | candidates: [{kind, text, ts?, rel?}] -> 选中的列表（按显著度降序） | mud/aqi/mind/wm.py:10 est_tokens | mud/aqi/game/context.py:4 build | prod |

## import

- `time`   (L4)