# mud/aqi/mind/affordance.py

> `aqi.mind.affordance` · 50 行 · 状态 live · 最后提交 2026-10-28 03:39

可供性：从房间描述/观察里学"这里能做什么"。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `extract` | `(text)` | — | — | mud/aqi/mind/affordance.py:18 learn | prod |
| 18 | `learn` | `(loc, text)` | — | mud/aqi/mind/affordance.py:11 extract, mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi/game/context_learning.py:4 learn_context | prod |
| 30 | `for_room` | `(loc)` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/affordance.py:45 matching | internal |
| 39 | `capabilities` | `(cmd)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi/mind/affordance.py:45 matching | internal |
| 45 | `matching` | `(tags, loc)` | — | mud/aqi/mind/plan.py:19 set, mud/aqi/mind/affordance.py:30 for_room, mud/aqi/mind/affordance.py:39 capabilities | — | dead |

## import

- `sys`   (L4)
- `re`   (L4)
- `aqi.core` runtime  (L6)
- `time`   (L26)