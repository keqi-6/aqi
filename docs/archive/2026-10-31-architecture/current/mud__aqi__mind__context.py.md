# mud/aqi/mind/context.py

> `aqi.mind.context` · 236 行 · 状态 live · 最后提交 2026-10-29 12:02

当下判断的上下文调度：不是把所有模块都塞进去，而是按显著性+预算选块。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `_b_affect` | `(state, world)` | — | mud/aqi/social/affect.py:59 dominant, mud/aqi/social/affect.py:64 tone | — | internal |
| 14 | `_b_self` | `(state, world)` | — | mud/aqi/memory/selfmodel.py:19 load | — | internal |
| 29 | `_b_people` | `(state, world)` | — | mud/aqi/social/people.py:125 top | — | internal |
| 42 | `_b_skills` | `(state, world)` | — | mud/aqi/memory/skills.py:16 _all | — | internal |
| 56 | `_b_notes` | `(state, world)` | — | — | — | internal |
| 71 | `_b_index` | `(state, world)` | — | — | — | internal |
| 78 | `_b_recipes` | `(state, world)` | — | — | — | internal |
| 85 | `_b_notices` | `(state, world)` | — | — | — | internal |
| 89 | `_b_stock` | `(state, world)` | — | mud/aqi/mind/habits.py:26 needs_restock, mud/aqi/body/containers.py:74 describe | mud/aqi2/tests/test_container_context.py:8 test_from_look_level_and_stock | internal |
| 107 | `_b_ready` | `(state, world)` | — | mud/aqi/mind/readiness.py:20 summary | — | internal |
| 117 | `_b_card` | `(state, world)` | — | mud/aqi/mind/card.py:135 summary | — | internal |
| 128 | `_b_map` | `(state, world)` | — | mud/aqi/mind/mapview.py:27 text | — | internal |
| 139 | `_b_nav` | `(state, world)` | — | — | — | internal |
| 143 | `_b_lesson` | `(state, world)` | — | mud/aqi/memory/lessons.py:46 recent | — | internal |
| 151 | `_b_reg` | `(state, world)` | — | mud/aqi/mind/card.py:211 examples, mud/aqi/mind/card.py:207 register | — | internal |
| 158 | `_b_broadcast` | `(state, world)` | — | mud/aqi/mind/workspace.py:85 broadcast | — | internal |
| 168 | `_b_exp` | `(state, world)` | — | mud/aqi/mind/experience.py:7 brief | — | internal |
| 175 | `_b_memory` | `(state, world)` | — | mud/aqi/memory/facade.py:201 context_pack | — | internal |
| 217 | `select` | `(state, world, budget)` | 返回 (ctx, chosen)。按分数降序填预算。 | mud/aqi2/loop.py:202 fn | mud/aqi/mind/mind.py:205 decide, mud/aqi/mind/context.py:234 build, mud/tests/test_core.py:1327 test_context | prod |
| 234 | `build` | `(state, world)` | 兼容旧接口。 | mud/aqi/mind/context.py:217 select | — | prod |

## import

- `aqi.social` affect  (L8)
- `aqi.memory` selfmodel  (L23)
- `aqi.social` people  (L37)
- `aqi.memory` skills  (L49)
- `sqlite3`   (L62)
- `aqi.core` store  (L63)
- `aqi.mind` habits  (L93)
- `aqi.body` containers  (L99)
- `aqi.mind` readiness  (L111)
- `aqi.mind` card  (L119)
- `aqi.mind` mapview  (L130)
- `aqi.memory` lessons  (L145)
- `aqi.mind` card  (L153)
- `aqi.mind` workspace  (L160)
- `aqi.mind` experience  (L170)
- `aqi.memory` facade  (L181)