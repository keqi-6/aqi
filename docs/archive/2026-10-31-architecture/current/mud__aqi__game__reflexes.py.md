# mud/aqi/game/reflexes.py

> `aqi.game.reflexes` · 100 行 · 状态 live · 最后提交 2026-10-29 12:24

前置反射：跟随、路引、濒死、计划。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `follow` | `(st, world, send, observe)` | — | mud/aqi/mind/follow.py:10 active, mud/aqi/mind/follow.py:22 should_stop, mud/aqi/mind/follow.py:18 stop | — | prod |
| 22 | `guidance` | `(st, world, send, observe)` | — | mud/aqi/mind/guidance.py:15 active, mud/aqi/mind/guidance.py:28 next_step, mud/aqi/mind/plan.py:19 set, mud/aqi/mind/guidance.py:38 clear, mud/aqi/mind/guidance.py:51 verify, mud/aqi/mind/guidance.py:71 note, mud/aqi/mind/guidance.py:32 advance | mud/aqi2/tests/test_guidance_cleared.py:36 test_mismatched_guidance_returns_to_llm, mud/aqi2/tests/test_guidance_cleared.py:46 test_matching_step_still_executes | prod |
| 47 | `plan` | `(st, world, send, observe)` | — | mud/aqi/mind/plan.py:44 active, mud/aqi/mind/plan.py:63 clear, mud/aqi/mind/plan.py:32 valid, mud/aqi/mind/plan.py:48 next_step, mud/aqi/mind/plan.py:19 set, mud/aqi/world/map.py:103 step_usable, mud/aqi/world/map.py:24 load, mud/aqi/game/result.py:43 error_of | mud/aqi2/tests/test_special_exit.py:36 test_reflex_plan_accepts_special_edge | prod |
| 95 | `run` | `(st, world, send, observe)` | — | mud/aqi2/loop.py:202 fn | — | prod |

## import

- `re`   (L4)
- `time`   (L4)
- `aqi.core.num` num  (L5)
- `aqi.game.result` error_of  (L6)
- `aqi.mind` follow  (L10)
- `aqi.mind` guidance  (L24)
- `aqi.mind` plan  (L49)
- `aqi.world` map  (L63)
- `aqi.mind` behavior  (L82)
- `aqi.mind` intentions  (L82)