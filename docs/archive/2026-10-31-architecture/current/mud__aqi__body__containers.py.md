# mud/aqi/body/containers.py

> `aqi.body.containers` · 95 行 · 状态 entry · 最后提交 2026-10-28 18:04

她的水壶认知：只从游戏里的观察来，不假设源码数字。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/body/containers.py:25 from_look, mud/aqi/body/containers.py:38 on_fill, mud/aqi/body/containers.py:45 on_drink, mud/aqi/body/containers.py:56 mark_empty, mud/aqi/body/containers.py:62 peek, mud/aqi/body/containers.py:66 best, mud/aqi/mind/habits.py:122 _sig | prod |
| 16 | `save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/body/containers.py:25 from_look, mud/aqi/body/containers.py:38 on_fill, mud/aqi/body/containers.py:45 on_drink, mud/aqi/body/containers.py:56 mark_empty | prod |
| 19 | `_key` | `(name)` | — | — | mud/aqi/body/containers.py:38 on_fill, mud/aqi/body/containers.py:45 on_drink, mud/aqi/body/containers.py:56 mark_empty, mud/aqi/body/containers.py:62 peek | prod |
| 25 | `from_look` | `(text)` | 只用 look 的说明校准：这是她在游戏里能看到的。 | mud/aqi/body/containers.py:13 load, mud/aqi/body/containers.py:16 save | mud/aqi2/tests/test_container_context.py:8 test_from_look_level_and_stock, mud/aqi/game/action_runner.py:55 run_commands | prod |
| 38 | `on_fill` | `(name, out)` | — | mud/aqi/body/containers.py:13 load, mud/aqi/body/containers.py:19 _key, mud/aqi/body/containers.py:16 save | mud/aqi2/tests/test_fill_raw.py:9 test_fill_full_water_updates_hulu, mud/aqi2/tests/test_fill_raw.py:21 test_fill_failure_does_not_mark_full, mud/aqi/game/action_runner.py:55 run_commands | prod |
| 45 | `on_drink` | `(name, out)` | — | mud/aqi/body/containers.py:13 load, mud/aqi/body/containers.py:19 _key, mud/aqi/body/containers.py:16 save | mud/aqi/game/action_runner.py:55 run_commands | prod |
| 56 | `mark_empty` | `(name)` | — | mud/aqi/body/containers.py:13 load, mud/aqi/body/containers.py:19 _key, mud/aqi/body/containers.py:16 save | mud/aqi/game/learning.py:49 learn_supply | prod |
| 62 | `peek` | `(name)` | — | mud/aqi/body/containers.py:13 load, mud/aqi/body/containers.py:19 _key | mud/aqi2/tests/test_container_context.py:8 test_from_look_level_and_stock, mud/aqi2/tests/test_fill_raw.py:9 test_fill_full_water_updates_hulu, mud/aqi2/tests/test_fill_raw.py:21 test_fill_failure_does_not_mark_full, mud/aqi/mind/utility.py:43 _available, mud/aqi/game/commands.py:18 sanitize, mud/aqi/mind/habits.py:86 best, mud/aqi/mind/navigation.py:112 _here_water_action, mud/aqi/mind/selfstate.py:124 build_view | prod |
| 66 | `best` | `()` | — | mud/aqi/body/containers.py:13 load | mud/aqi/body/containers.py:74 describe | prod |
| 74 | `describe` | `()` | — | mud/aqi/body/containers.py:66 best | mud/aqi2/tests/test_container_context.py:8 test_from_look_level_and_stock, mud/aqi/game/refresh.py:5 context, mud/aqi/mind/context.py:89 _b_stock | prod |
| 78 | `learn_sip_gain` | `(before, after, drinks)` | 从状态栏变化里学：喝一口大概涨多少水（她自己的经验）。 | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 90 | `sip_gain` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/outcome.py:28 predict | prod |

## import

- `sys`   (L5)
- `re`   (L5)
- `time`   (L5)
- `aqi.core` runtime  (L7)