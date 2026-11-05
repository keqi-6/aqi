# mud/aqi/mind/guidance.py

> `aqi.mind.guidance` · 109 行 · 状态 live · 最后提交 2026-10-29 08:19

临时路线指引：别人口述的“往南、过桥、再往东”，不是地图。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `load` | `(world)` | — | — | mud/aqi/mind/guidance.py:15 active, mud/aqi/mind/guidance.py:28 next_step, mud/aqi/mind/guidance.py:32 advance, mud/aqi/mind/guidance.py:51 verify, mud/aqi/mind/guidance.py:71 note | prod |
| 15 | `active` | `(world)` | — | mud/aqi/mind/guidance.py:12 load | mud/aqi2/tests/test_route_hint.py:9 test_route_is_parsed_as_hint_not_started, mud/aqi/game/reflexes.py:22 guidance, mud/aqi2/tests/test_guidance_cleared.py:23 test_clear_is_mergeable_with_disk_state, mud/aqi2/tests/test_guidance_cleared.py:36 test_mismatched_guidance_returns_to_llm, mud/tests/test_core.py:1461 test_guidance, mud/tests/test_core.py:1477 test_guidance_from_answer | prod |
| 20 | `start` | `(world, steps, target, source, conf)` | — | — | mud/aqi2/tests/test_guidance_cleared.py:23 test_clear_is_mergeable_with_disk_state, mud/aqi/mind/guidance.py:103 learn_from_answer, mud/tests/test_core.py:1461 test_guidance | prod |
| 28 | `next_step` | `(world)` | — | mud/aqi/mind/guidance.py:12 load | mud/aqi/game/reflexes.py:22 guidance, mud/aqi/mind/guidance.py:51 verify | prod |
| 32 | `advance` | `(world)` | — | mud/aqi/mind/guidance.py:12 load | mud/aqi/game/reflexes.py:22 guidance, mud/tests/test_core.py:1461 test_guidance | prod |
| 38 | `clear` | `(world)` | 显式清除：写 tombstone，不 pop。 | — | mud/aqi2/tests/test_guidance_cleared.py:23 test_clear_is_mergeable_with_disk_state, mud/aqi/game/reflexes.py:22 guidance | prod |
| 48 | `_text` | `(st)` | — | — | mud/aqi/mind/guidance.py:51 verify | internal |
| 51 | `verify` | `(world, before, after, out)` | 返回 {ok, why}；只信观测到的变化，不信"应该到了"。 | mud/aqi/mind/guidance.py:12 load, mud/aqi/mind/guidance.py:28 next_step, mud/aqi/mind/guidance.py:48 _text | mud/aqi/game/reflexes.py:22 guidance, mud/tests/test_core.py:1461 test_guidance | prod |
| 71 | `note` | `(world, ok, why)` | — | mud/aqi/mind/guidance.py:12 load | mud/aqi/game/reflexes.py:22 guidance, mud/tests/test_core.py:1461 test_guidance | prod |
| 85 | `parse_hint` | `(text, state, world)` | NPC 口述路线 → 只是“听说”（steps/target），不建立执行中的指引。 | mud/aqi/mind/understand.py:217 parse | mud/aqi2/tests/test_route_hint.py:9 test_route_is_parsed_as_hint_not_started, mud/aqi/mind/guidance.py:103 learn_from_answer, mud/aqi/game/action_runner.py:55 run_commands | prod |
| 103 | `learn_from_answer` | `(world, text, state)` | 显式调用才建立指引（由她自己决定走这条路线时）。 | mud/aqi/mind/guidance.py:85 parse_hint, mud/aqi/mind/guidance.py:20 start | mud/tests/test_core.py:1477 test_guidance_from_answer | test-only |

## import

- `sys`   (L6)
- `time`   (L6)
- `aqi.core` runtime  (L8)
- `re`   (L87)
- `aqi.mind` understand  (L92)