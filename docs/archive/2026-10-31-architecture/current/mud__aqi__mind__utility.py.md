# mud/aqi/mind/utility.py

> `aqi.mind.utility` · 279 行 · 状态 orphan · 最后提交 2026-10-28 14:18

效用仲裁：所有动作都用同一种"效用"打分（游戏 AI 的 Utility AI）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `_v` | `(cmd)` | — | — | mud/aqi/mind/utility.py:43 _available, mud/aqi/mind/utility.py:88 considerations | prod |
| 13 | `_clamp` | `(x)` | — | — | mud/aqi/mind/utility.py:19 _curiosity, mud/aqi/mind/utility.py:27 _thirst, mud/aqi/mind/utility.py:28 _hunger, mud/aqi/mind/utility.py:29 _tired, mud/aqi/mind/utility.py:30 _social, mud/aqi/mind/utility.py:31 _money | prod |
| 14 | `_ratio` | `(state, k)` | — | — | mud/aqi/mind/utility.py:88 considerations | prod |
| 19 | `_curiosity` | `(world)` | — | mud/aqi/mind/utility.py:13 _clamp | mud/aqi/mind/utility.py:88 considerations | dead |
| 20 | `_sat` | `(k)` | — | mud/aqi/mind/needs.py:68 satiation | mud/aqi/mind/utility.py:27 _thirst, mud/aqi/mind/utility.py:28 _hunger, mud/aqi/mind/utility.py:29 _tired | dead |
| 27 | `_thirst` | `(world)` | — | mud/aqi/mind/utility.py:13 _clamp, mud/aqi/mind/utility.py:20 _sat | mud/aqi/mind/utility.py:88 considerations | dead |
| 28 | `_hunger` | `(world)` | — | mud/aqi/mind/utility.py:13 _clamp, mud/aqi/mind/utility.py:20 _sat | mud/aqi/mind/utility.py:88 considerations | dead |
| 29 | `_tired` | `(world)` | — | mud/aqi/mind/utility.py:13 _clamp, mud/aqi/mind/utility.py:20 _sat | mud/aqi/mind/utility.py:88 considerations | dead |
| 30 | `_social` | `(world)` | — | mud/aqi/mind/utility.py:13 _clamp | mud/aqi/mind/utility.py:88 considerations, mud/brain.py:197 _refresh | dead |
| 31 | `_money` | `(world)` | — | mud/aqi/mind/utility.py:13 _clamp | mud/aqi/mind/utility.py:88 considerations | dead |
| 33 | `_target` | `(cmd)` | — | — | mud/aqi/mind/utility.py:43 _available | dead |
| 43 | `_available` | `(c, state, world)` | 动作的前置事实：只判可行/不可行，不删候选、不执行。 | mud/aqi/mind/utility.py:12 _v, mud/aqi/mind/utility.py:33 _target, mud/aqi/body/containers.py:62 peek, mud/aqi/mind/info.py:52 bed_here | mud/aqi/mind/utility.py:88 considerations | dead |
| 88 | `considerations` | `(c, state, world, ctx)` | — | mud/aqi/mind/utility.py:12 _v, mud/aqi/mind/utility.py:43 _available, mud/aqi/mind/utility.py:14 _ratio, mud/aqi/mind/utility.py:27 _thirst, mud/aqi/mind/utility.py:28 _hunger, mud/aqi/mind/utility.py:29 _tired, mud/aqi/memory/skills.py:16 _all, mud/aqi/social/affect.py:32 current | mud/aqi/mind/utility.py:264 score | dead |
| 257 | `_weights` | `()` | — | mud/aqi/mind/card.py:161 weights | mud/aqi/mind/utility.py:264 score | dead |
| 264 | `score` | `(c, state, world)` | — | mud/aqi/mind/utility.py:88 considerations, mud/aqi/mind/utility.py:257 _weights | mud/aqi2/tests/test_utility_survival.py:14 test_empty_hulu_is_not_best, mud/aqi2/tests/test_utility_survival.py:29 test_fill_only_at_water_ask_only_present, mud/aqi2/tests/test_utility_survival.py:48 test_eat_requires_food, mud/aqi/mind/utility.py:270 rank, mud/tests/test_core.py:781 test_utility_ask_need | prod |
| 270 | `rank` | `(cands, state, world, k)` | — | mud/aqi/mind/utility.py:264 score | — | dead |
| 278 | `explain` | `(cons)` | — | — | — | dead |

## import

- `time`   (L4)
- `aqi.mind` needs  (L22)
- `aqi.social` affect  (L135)
- `aqi.mind` intentions  (L155)
- `aqi.memory` lessons  (L167)
- `aqi.mind` intentions  (L175)
- `aqi.mind` homeostasis  (L184)
- `aqi.mind` card  (L193)
- `aqi.mind` explore  (L202)
- `aqi.mind` narrative  (L245)
- `aqi.mind` needs  (L251)
- `aqi.mind` card  (L259)
- `aqi.body` containers  (L53)
- `aqi.memory` skills  (L113)
- `aqi.mind` outcome  (L159)
- `aqi.mind` info  (L80)