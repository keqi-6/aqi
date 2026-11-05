# mud/aqi/mind/habits.py

> `aqi.mind.habits` · 162 行 · 状态 live · 最后提交 2026-10-28 17:52

野外生存习惯：定期看状态、身上留余量、见水/食物就补。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `food_count` | `(state)` | — | — | mud/aqi/mind/habits.py:18 stock, mud/aqi/mind/habits.py:43 _cues, mud/aqi/mind/habits.py:86 best | internal |
| 14 | `containers_count` | `(state)` | — | — | mud/aqi/mind/habits.py:18 stock, mud/aqi/mind/habits.py:43 _cues, mud/aqi/mind/habits.py:86 best | internal |
| 18 | `stock` | `(state)` | — | mud/aqi/mind/habits.py:20 ratio, mud/aqi/mind/habits.py:10 food_count, mud/aqi/mind/habits.py:14 containers_count | mud/aqi/game/refresh.py:5 context | prod |
| 20 | `ratio` | `(k)` | — | — | mud/aqi/mind/habits.py:18 stock | prod |
| 26 | `needs_restock` | `(st)` | — | — | mud/aqi/mind/context.py:89 _b_stock | prod |
| 32 | `check_due` | `(world)` | — | — | — | dead |
| 41 | `_clamp` | `(x)` | — | — | mud/aqi/mind/habits.py:58 learn, mud/aqi/mind/habits.py:69 strength | prod |
| 43 | `_cues` | `(state, world)` | — | mud/aqi/mind/habits.py:10 food_count, mud/aqi/mind/habits.py:14 containers_count | mud/aqi/mind/habits.py:58 learn | internal |
| 58 | `learn` | `(action, state, world, reward)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/mind/habits.py:43 _cues, mud/aqi/mind/habits.py:41 _clamp, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_habit_plain_drink.py:10 test_plain_drink_learns_and_is_selected, mud/aqi2/tests/test_fill_memory.py:22 test_fill_failure_suppresses_fill_at_that_room, mud/aqi/game/action_runner.py:55 run_commands, mud/aqi/game/context_learning.py:4 learn_context, mud/tests/test_core.py:710 test_habit_engine | prod |
| 69 | `strength` | `(cue, action)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/mind/habits.py:41 _clamp | mud/aqi/mind/habits.py:86 best | internal |
| 76 | `_food_item` | `(state)` | — | — | mud/aqi/mind/habits.py:86 best | internal |
| 81 | `_room_item` | `(state)` | — | — | mud/aqi/mind/habits.py:86 best | internal |
| 86 | `best` | `(state, world)` | 返回一个足够强的习惯动作；没有就到 None，交回深思。 | mud/aqi/body/containers.py:62 peek, mud/aqi/core/runtime.py:50 load, mud/aqi/mind/habits.py:14 containers_count, mud/aqi/mind/habits.py:76 _food_item, mud/aqi/mind/habits.py:81 _room_item, mud/aqi/mind/habits.py:10 food_count, mud/aqi/mind/habits.py:69 strength | mud/aqi/game/habits_runner.py:4 fast, mud/aqi2/tests/test_habit_plain_drink.py:10 test_plain_drink_learns_and_is_selected, mud/aqi/game/habits_runner.py:19 slow, mud/aqi2/tests/test_fill_memory.py:22 test_fill_failure_suppresses_fill_at_that_room, mud/brain.py:215 _decide, mud/tests/test_core.py:710 test_habit_engine | prod |
| 122 | `_sig` | `(state)` | — | mud/aqi/body/containers.py:13 load | mud/aqi/mind/habits.py:131 allow, mud/aqi/mind/habits.py:139 note_result | prod |
| 131 | `allow` | `(cmd, state)` | 同一动作、状态没变、5 分钟内重复 → 不执行（防死循环）。 | mud/aqi/core/runtime.py:50 load, mud/aqi/mind/habits.py:122 _sig | mud/aqi/game/habits_runner.py:4 fast, mud/aqi/game/habits_runner.py:19 slow, mud/tests/test_core.py:464 test_habit_guard | prod |
| 139 | `note_result` | `(cmd, before, after)` | 执行后记录；如果状态没变，说明这个习惯此刻无效，降强度。 | mud/aqi/core/runtime.py:50 load, mud/aqi/mind/habits.py:122 _sig, mud/aqi/core/runtime.py:63 save | mud/aqi/game/habits_runner.py:4 fast, mud/aqi2/tests/test_fill_memory.py:22 test_fill_failure_suppresses_fill_at_that_room, mud/aqi/game/habits_runner.py:19 slow, mud/aqi2/tests/test_fill_memory.py:36 test_fill_success_clears_bad, mud/tests/test_core.py:464 test_habit_guard | prod |

## import

- `sys`   (L4)
- `time`   (L4)
- `aqi.core` runtime  (L59)
- `aqi.core` runtime  (L70)
- `aqi.core` runtime  (L133)
- `aqi.core` runtime  (L141)
- `aqi.body` containers  (L93)
- `aqi.body` containers  (L125)
- `aqi.core` runtime  (L97)