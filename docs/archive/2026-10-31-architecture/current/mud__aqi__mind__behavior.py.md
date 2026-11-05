# mud/aqi/mind/behavior.py

> `aqi.mind.behavior` · 93 行 · 状态 live · 最后提交 2026-10-29 08:31

行为链：不写死步骤，从记忆里的配方/成功序列里找。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `_norm` | `(t)` | — | — | mud/aqi/mind/behavior.py:14 _pre, mud/aqi/mind/behavior.py:41 record, mud/aqi/mind/behavior.py:61 lookup | prod |
| 14 | `_pre` | `(goal, state, world, steps)` | — | mud/aqi/mind/ops.py:13 abstract, mud/aqi/mind/behavior.py:11 _norm | mud/aqi2/tests/test_need_from_plan.py:11 test_pre_does_not_guess_from_text, mud/aqi2/tests/test_need_from_plan.py:16 test_pre_reads_plan_need, mud/aqi/mind/behavior.py:41 record | internal |
| 41 | `record` | `(goal, steps, ok, state, world)` | — | mud/aqi/mind/ops.py:13 abstract, mud/aqi/core/runtime.py:50 load, mud/aqi/mind/behavior.py:11 _norm, mud/aqi/mind/behavior.py:14 _pre, mud/aqi/core/runtime.py:63 save, mud/aqi/memory/recipes.py:43 save | mud/aqi/game/reflexes.py:47 plan, mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 61 | `lookup` | `(goal, state, world)` | — | mud/aqi/mind/behavior.py:11 _norm, mud/aqi/core/runtime.py:50 load, mud/aqi/memory/recipes.py:12 _pre_ok, mud/aqi/memory/recipes.py:91 abstract_for, mud/aqi/mind/ops.py:68 instantiate, mud/aqi/memory/recipes.py:104 match_steps | mud/aqi/mind/experience.py:7 brief, mud/aqi/mind/behavior.py:92 known, mud/brain.py:215 _decide | prod |
| 92 | `known` | `(goal)` | — | mud/aqi/mind/behavior.py:61 lookup | — | prod |

## import

- `sys`   (L5)
- `re`   (L5)
- `time`   (L5)
- `aqi.core` runtime  (L7)
- `aqi.mind` ops  (L44)
- `aqi.mind` ops  (L18)
- `aqi.memory` recipes  (L67)
- `aqi.memory` recipes  (L55)
- `aqi.mind` ops  (L74)