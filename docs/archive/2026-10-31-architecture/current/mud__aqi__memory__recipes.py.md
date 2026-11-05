# mud/aqi/memory/recipes.py

> `aqi.memory.recipes` · 163 行 · 状态 entry · 最后提交 2026-10-29 12:17

配方（airi 的 recipe）：有名字、用途、步骤，索引常驻、步骤按需。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `_pre_ok` | `(pre, state, world)` | 配方的前置条件：不满足就不该被想起。 | mud/aqi/world/places.py:209 known | mud/aqi/mind/behavior.py:61 lookup, mud/aqi/memory/recipes.py:78 match, mud/tests/test_core.py:397 test_recipe_pre | prod |
| 43 | `save` | `(name, purpose, steps, background, source, pre, abs_steps)` | — | mud/aqi/memory/recipes.py:58 all, mud/aqi/memory/facade.py:79 update, mud/aqi/memory/facade.py:74 put | mud/aqi/mind/behavior.py:41 record, mud/aqi/memory/recipes.py:111 compile_from_plans, mud/tests/test_core.py:341 test_recipes, mud/tests/test_core.py:350 test_recipe_update, mud/tests/test_core.py:1313 test_recipe_exec | prod |
| 58 | `all` | `()` | — | — | mud/aqi/memory/recipes.py:43 save, mud/aqi/memory/recipes.py:73 index, mud/aqi/memory/recipes.py:78 match, mud/tests/test_core.py:341 test_recipes, mud/tests/test_core.py:350 test_recipe_update | prod |
| 73 | `index` | `(n)` | — | mud/aqi/memory/recipes.py:58 all | mud/aqi/game/refresh.py:5 context, mud/tests/test_core.py:341 test_recipes | prod |
| 78 | `match` | `(query, k, state, world)` | — | mud/aqi/memory/recipes.py:58 all, mud/aqi/memory/recipes.py:12 _pre_ok, mud/aqi/mind/plan.py:19 set | mud/aqi/memory/recipes.py:91 abstract_for, mud/aqi/memory/recipes.py:104 match_steps, mud/aqi/memory/recipes.py:108 steps_for | prod |
| 91 | `abstract_for` | `(query, k, state, world)` | — | mud/aqi/memory/recipes.py:78 match, mud/aqi/mind/ops.py:13 abstract | mud/aqi/mind/behavior.py:61 lookup | prod |
| 104 | `match_steps` | `(query, k, state, world)` | 返回 [[step,...], ...]，供候选/执行直接使用。 | mud/aqi/memory/recipes.py:78 match | mud/aqi/mind/behavior.py:61 lookup, mud/aqi/game/refresh.py:5 context, mud/tests/test_core.py:1313 test_recipe_exec | prod |
| 108 | `steps_for` | `(query, k, state, world)` | — | mud/aqi/memory/recipes.py:78 match | mud/aqi/game/refresh.py:5 context, mud/tests/test_core.py:341 test_recipes | prod |
| 111 | `compile_from_plans` | `(min_times, days)` | 夜间：把重复成功的步骤序列编译成配方（全部步骤必须是已知命令）。 | mud/aqi/mind/plan.py:19 set, mud/aqi/memory/recipes.py:43 save | mud/tests/test_core.py:361 test_compile_recipes | test-only |
| 153 | `note_result` | `(name, ok)` | — | mud/aqi/memory/facade.py:79 update | — | prod |

## import

- `sys`   (L4)
- `time`   (L4)
- `aqi.core` store  (L6)
- `aqi.memory` facade  (L7)
- `aqi.core.num` num  (L8)
- `sqlite3`   (L59)
- `json`   (L59)
- `builtins`   (L113)
- `sqlite3`   (L113)
- `json`   (L113)
- `time`   (L113)
- `collections` defaultdict  (L114)
- `sys`   (L142)
- `sqlite3`   (L154)
- `json`   (L154)
- `aqi.world` places  (L31)
- `aqi.mind` ops  (L97)