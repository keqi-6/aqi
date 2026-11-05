# mud/aqi/game/context_learning.py

> `aqi.game.context_learning` · 126 行 · 状态 live · 最后提交 2026-10-29 05:03

动作后的上下文学习：地图、成长、衣着、可执行性、钱、商店、知识、好感、预测、习惯。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `learn_context` | `(world, st, before, ok, what, cmds, allout, loc, reg)` | — | mud/aqi/mind/worldmap.py:161 learn_localmap, mud/aqi/mind/growth.py:19 note, mud/aqi/mind/affordance.py:18 learn, mud/aqi/body/parse.py:129 money_flags, mud/aqi/body/parse.py:136 shop, mud/aqi/mind/understand.py:217 parse, mud/aqi/memory/knowledge.py:36 confirm, mud/aqi/memory/knowledge.py:45 contradict | mud/aqi2/tests/test_shop_fail.py:7 test_buy_failure_records_shop_and_item, mud/brain.py:256 _record | prod |

## import

- `re`   (L2)
- `time`   (L2)
- `aqi.body` parse  (L5)
- `aqi.mind` growth  (L15)
- `aqi.mind` affordance  (L28)
- `aqi.mind` worldmap  (L38)
- `aqi.memory` knowledge  (L76)
- `aqi.mind` predict  (L105)
- `aqi.mind` appraise  (L105)
- `aqi.social` affect  (L106)
- `aqi.core.num` num  (L107)
- `aqi.mind` worldmap  (L10)
- `aqi.mind` habits  (L121)
- `aqi.mind` understand  (L46)
- `aqi.mind` worldmap  (L55)
- `aqi.social` people  (L100)