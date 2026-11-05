# mud/aqi/mind/growth.py

> `aqi.mind.growth` · 62 行 · 状态 live · 最后提交 2026-10-28 05:12

成长与生死：只记录游戏明确说的事，不猜。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `_mark` | `(world, key, text)` | — | — | mud/aqi/mind/growth.py:19 note | prod |
| 19 | `note` | `(out, state, world)` | — | mud/aqi/mind/plan.py:63 clear, mud/aqi/mind/follow.py:18 stop, mud/aqi/social/affect.py:50 feel, mud/aqi/social/affect.py:41 apply, mud/aqi/memory/memories.py:6 remember, mud/bus.py:51 push, mud/aqi/mind/growth.py:13 _mark | mud/aqi/game/context_learning.py:4 learn_context, mud/tests/test_core.py:1186 test_growth_death | prod |
| 61 | `milestones` | `(world)` | — | — | mud/tests/test_core.py:1186 test_growth_death | test-only |

## import

- `sys`   (L6)
- `time`   (L6)
- `re`   (L6)
- `aqi.core` runtime  (L8)
- `aqi.mind` plan  (L26)
- `aqi.mind` follow  (L26)
- `aqi.social` affect  (L31)
- `aqi.memory` memories  (L37)
- `bus`   (L42)
- `aqi.memory` memories  (L50)