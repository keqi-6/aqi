# mud/aqi/game/refresh.py

> `aqi.game.refresh` · 243 行 · 状态 live · 最后提交 2026-10-30 09:39

决策前刷新：环境/身体上下文、任务、QQ 听来。只读感知并写 world。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 5 | `context` | `(st, world)` | — | mud/aqi/game/commands.py:9 clear_room_advice, mud/aqi/mind/needs.py:23 assess, mud/aqi/mind/habits.py:18 stock, mud/aqi/mind/place_sense.py:19 sense, mud/aqi/mind/worldmap.py:152 see_room, mud/aqi/mind/belief.py:38 observe, mud/aqi/body/containers.py:74 describe, mud/aqi/mind/selfstate.py:235 tick | mud/aqi2/tests/test_survival_route.py:16 test_context_does_not_auto_intend | prod |
| 144 | `quest_route` | `(loc, q)` | 把 quest 的 go <target> 变成候选路线；不建 plan，不强制。 | mud/aqi/mind/route.py:53 steps | mud/aqi2/tests/test_quest_route.py:11 test_quest_route_is_candidate_only, mud/aqi2/tests/test_quest_route.py:24 test_non_go_quest_has_no_route | test-only |
| 161 | `quest` | `(st, world, read_jq)` | — | mud/brain.py:144 read_jq, mud/aqi/mind/jqexp.py:18 on_jq, mud/aqi/mind/understand.py:217 parse, mud/aqi/mind/quest.py:34 ask_topics, mud/aqi/mind/quest.py:47 parse, mud/aqi/mind/questflow.py:19 same, mud/aqi/mind/questflow.py:14 clear, mud/aqi/mind/quest.py:78 completed | mud/aqi2/tests/test_jq_delivery.py:9 test_refresh_quest_notes_jq, mud/aqi2/tests/test_refresh_quest.py:7 test_cached_jq_still_reparses | prod |
| 228 | `social` | `(world)` | — | mud/aqi/mind/objectives.py:36 pending, mud/aqi/social/qq_event.py:26 heard, mud/bus.py:62 recent | — | prod |

## import

- `time`   (L2)
- `aqi.core.num` num  (L3)
- `aqi.game` commands  (L7)
- `aqi.mind` needs  (L12)
- `aqi.mind` habits  (L12)
- `aqi.mind` worldmap  (L45)
- `aqi.mind` place_sense  (L50)
- `aqi.mind` worldmap  (L56)
- `aqi.body` containers  (L81)
- `aqi.mind` selfstate  (L86)
- `aqi.social` qq_mind  (L87)
- `aqi.mind` inner  (L93)
- `aqi.mind` navigation  (L98)
- `aqi.mind` intentions  (L98)
- `aqi.mind` mapview  (L109)
- `aqi.mind` frontier  (L114)
- `aqi.memory` recipes  (L119)
- `aqi.mind` automations  (L129)
- `aqi.memory` index  (L134)
- `aqi.mind` autonomy  (L139)
- `aqi.mind` route  (L153)
- `aqi.mind` quest  (L176)
- `aqi.mind` understand  (L176)
- `aqi.mind` questflow  (L176)
- `aqi.mind` jqexp  (L176)
- `aqi.mind` objectives  (L230)
- `aqi.mind` belief  (L61)
- `aqi.mind` affect  (L194)
- `bus`   (L209)
- `aqi.memory` knowledge  (L222)
- `bus`   (L236)
- `aqi.social` qq_event  (L237)
- `aqi.mind` jqexp  (L171)
- `aqi.memory` memories  (L205)
- `aqi.mind` info  (L216)