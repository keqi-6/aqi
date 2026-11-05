# mud/aqi/game/progress.py

> `aqi.game.progress` · 61 行 · 状态 live · 最后提交 2026-10-28 07:30

动作后的进度：承诺、自主意图、任务推进。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `record_progress` | `(world, st, before, ok, what, cmds, allout, loc)` | — | mud/aqi/social/commitments.py:111 match_action, mud/aqi/mind/autonomy.py:19 intents, mud/aqi/mind/autonomy.py:44 close_intent, mud/bus.py:51 push, mud/aqi/mind/questflow.py:19 same, mud/aqi/mind/plan.py:19 set, mud/aqi/social/npc_ask.py:77 topics, mud/aqi/mind/follow.py:14 start | mud/brain.py:256 _record | prod |

## import

- `re`   (L2)
- `aqi.social` commitments  (L6)
- `aqi.mind` questflow  (L32)
- `aqi.mind` autonomy  (L12)
- `bus`   (L18)
- `aqi.social` npc_ask  (L40)
- `aqi.mind` follow  (L48)
- `bus`   (L53)