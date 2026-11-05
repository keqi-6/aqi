# mud/aqi/mind/info.py

> `aqi.mind.info` · 144 行 · 状态 live · 最后提交 2026-10-30 04:08

信息缺口：不知道床在哪，不是直接去睡，而是先补信息。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 14 | `_map` | `()` | — | mud/aqi/world/map.py:24 load | — | prod |
| 18 | `gaps` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/info.py:24 want, mud/aqi/mind/info.py:32 close, mud/aqi/mind/info.py:39 reset, mud/aqi2/context.py:46 _gaps, mud/aqi/mind/info.py:49 known, mud/aqi/mind/workspace.py:96 _mud_candidates, mud/aqi/mind/info.py:112 choose | prod |
| 21 | `save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/mind/info.py:24 want, mud/aqi/mind/info.py:32 close, mud/aqi/mind/info.py:39 reset, mud/aqi/mind/info.py:112 choose | prod |
| 24 | `want` | `(key, goal, question)` | — | mud/aqi/mind/info.py:18 gaps, mud/aqi/mind/info.py:21 save | mud/aqi/mind/info.py:112 choose, mud/aqi/game/refresh.py:161 quest | prod |
| 32 | `close` | `(key, known)` | — | mud/aqi/mind/info.py:18 gaps, mud/aqi/mind/info.py:21 save | mud/aqi/mind/info.py:90 learn_place, mud/aqi/mind/info.py:96 learn_bed | prod |
| 39 | `reset` | `(key)` | — | mud/aqi/mind/info.py:18 gaps, mud/aqi/mind/info.py:21 save | mud/aqi/game/learning.py:49 learn_supply | prod |
| 49 | `known` | `(key)` | — | mud/aqi/mind/info.py:18 gaps | mud/aqi/mind/info.py:79 known_bed | prod |
| 52 | `bed_here` | `(state)` | 当前房间能不能睡：只认感知/经历过的 sleep 地点，不按名字里的“床/客栈”猜。 | mud/aqi/world/places.py:209 known | mud/aqi/game/commands.py:18 sanitize, mud/aqi/mind/utility.py:43 _available | prod |
| 63 | `known_water` | `()` | — | mud/aqi/world/places.py:209 known | mud/aqi/mind/selfstate.py:25 _water_line, mud/aqi/game/commands.py:18 sanitize, mud/aqi/mind/navigation.py:127 advise | prod |
| 67 | `water_places` | `()` | 水的地点事实（带 what/how/source/evidence）；给投影用，不再只回房间名。 | mud/aqi/world/places.py:147 entries | mud/aqi/mind/selfstate.py:25 _water_line | prod |
| 75 | `known_food` | `()` | — | mud/aqi/world/places.py:209 known | — | dead |
| 79 | `known_bed` | `()` | — | mud/aqi/mind/info.py:49 known, mud/aqi/world/places.py:209 known | — | dead |
| 90 | `learn_place` | `(key, kind, place)` | — | mud/aqi/world/places.py:93 learn, mud/aqi/mind/info.py:32 close | mud/aqi/game/learning.py:49 learn_supply, mud/aqi/game/action_runner.py:55 run_commands | prod |
| 96 | `learn_bed` | `(place)` | — | mud/aqi/mind/navigation.py:16 learn, mud/aqi/mind/info.py:32 close, mud/aqi/mind/intentions.py:56 all, mud/aqi/mind/intentions.py:235 complete | mud/aqi/game/action_runner.py:55 run_commands | prod |
| 112 | `choose` | `(key, state, world, npcs, topics, need, why_ask)` | 通用补信息：先问没问过的人，再按气味探索，再看 jq，最后 look。 | mud/aqi/mind/info.py:18 gaps, mud/aqi/social/npc_ask.py:90 tried, mud/aqi/mind/info.py:24 want, mud/aqi/mind/info.py:21 save, mud/aqi/mind/belief.py:107 scent | — | prod |

## import

- `sys`   (L5)
- `time`   (L5)
- `aqi.core` runtime  (L7)
- `aqi.core.paths` MUD  (L8)
- `json`   (L9)
- `aqi.world` map  (L10)
- `aqi.world` places  (L64)
- `aqi.world` places  (L76)
- `aqi.world` places  (L92)
- `aqi.world` places  (L58)
- `aqi.world` places  (L70)
- `aqi.world` places  (L83)
- `aqi.mind` navigation  (L99)
- `aqi.mind` intentions  (L105)
- `aqi.social` npc_ask  (L119)
- `aqi.mind` belief  (L133)