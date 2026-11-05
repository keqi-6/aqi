# mud/aqi/memory/lessons.py

> `aqi.memory.lessons` · 54 行 · 状态 live · 最后提交 2026-10-29 12:10

教训：在哪、做什么、为什么不行。下次同地同类动作降权，并进上下文。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `_reason` | `(out)` | — | — | mud/aqi/memory/lessons.py:19 record | internal |
| 19 | `record` | `(cmd, out, loc)` | — | mud/aqi/memory/lessons.py:13 _reason, mud/aqi/memory/facade.py:74 put | mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 26 | `warn` | `(cmd, loc)` | 同一地点、同一类动作失败过几次。 | — | mud/aqi/mind/utility.py:88 considerations | prod |
| 46 | `recent` | `(n)` | — | — | mud/aqi/mind/experience.py:7 brief, mud/aqi/mind/context.py:143 _b_lesson | prod |

## import

- `sys`   (L4)
- `json`   (L4)
- `aqi.core` store  (L6)
- `aqi.memory` facade  (L7)
- `sqlite3`   (L31)
- `sqlite3`   (L48)