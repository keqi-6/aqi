# mud/aqi/mind/homeostasis.py

> `aqi.mind.homeostasis` · 141 行 · 状态 live · 最后提交 2026-10-28 17:14

稳态需求：水/食物/睡眠/安全/社交/胜任/好奇。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 24 | `confidence` | `(state)` | 身体事实的置信度：越旧越不敢当“此刻”。 | — | mud/aqi/mind/homeostasis.py:42 urgency_scores | prod |
| 42 | `urgency_scores` | `(state, world)` | 唯一的需求竞争：deficit × weight × criticality × confidence。 | mud/aqi/mind/homeostasis.py:24 confidence, mud/aqi/mind/homeostasis.py:66 _clamp, mud/aqi/mind/homeostasis.py:47 ratio | mud/aqi2/tests/test_needs_engine.py:40 test_urgency_has_confidence, mud/aqi/mind/homeostasis.py:61 choose_need | internal |
| 47 | `ratio` | `(k)` | — | — | mud/aqi/mind/homeostasis.py:42 urgency_scores | prod |
| 61 | `choose_need` | `(state, world, floor)` | — | mud/aqi/mind/homeostasis.py:42 urgency_scores | mud/aqi/mind/navigation.py:127 advise | prod |
| 66 | `_clamp` | `(x)` | — | — | mud/aqi/mind/homeostasis.py:42 urgency_scores, mud/aqi/mind/homeostasis.py:72 values | prod |
| 72 | `values` | `(state, world)` | — | mud/aqi/mind/homeostasis.py:66 _clamp | mud/aqi/mind/homeostasis.py:86 drives | prod |
| 86 | `drives` | `(state, world)` | — | mud/aqi/mind/homeostasis.py:72 values | mud/aqi/mind/homeostasis.py:128 reduction, mud/aqi/mind/homeostasis.py:139 explain, mud/tests/test_core.py:849 test_homeostasis | prod |
| 90 | `_cmd` | `(c)` | — | — | mud/aqi/mind/homeostasis.py:93 expected_effect | internal |
| 93 | `expected_effect` | `(c, state, world)` | 一步动作的预期驱力下降：优先学到的效果，再退启发式。只做估计。 | mud/aqi/mind/homeostasis.py:90 _cmd, mud/aqi/mind/effects.py:30 expected | mud/aqi/mind/homeostasis.py:128 reduction | internal |
| 128 | `reduction` | `(c, state, world)` | 预期驱力下降总量，归一化到 0~1。 | mud/aqi/mind/homeostasis.py:86 drives, mud/aqi/mind/homeostasis.py:93 expected_effect | mud/aqi/mind/utility.py:88 considerations, mud/tests/test_core.py:849 test_homeostasis | prod |
| 139 | `explain` | `(state, world)` | — | mud/aqi/mind/homeostasis.py:86 drives | — | dead |

## import

- `time`   (L4)
- `aqi.core.num` num  (L6)
- `aqi.mind` effects  (L98)