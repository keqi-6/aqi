# mud/aqi/mind/effects.py

> `aqi.mind.effects` · 59 行 · 状态 live · 最后提交 2026-10-28 08:43

动作效果学习：从真实 before/after 学一条命令对水/食物的影响。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `_hp` | `(d)` | — | — | mud/aqi/mind/effects.py:11 observe | internal |
| 11 | `observe` | `(cmd, before, after)` | — | mud/aqi/mind/effects.py:8 _hp, mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi/game/learning.py:299 learn_action_effects, mud/tests/test_core.py:834 test_effects_learning | prod |
| 30 | `expected` | `(cmd)` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/effects.py:38 explain, mud/aqi/mind/homeostasis.py:93 expected_effect, mud/tests/test_core.py:789 test_multi_command_no_effect, mud/tests/test_core.py:821 test_effects_delta, mud/tests/test_core.py:834 test_effects_learning | prod |
| 38 | `explain` | `(cmd)` | — | mud/aqi/mind/effects.py:30 expected | — | dead |
| 43 | `observe_delta` | `(cmd, changes)` | 从逐命令 before/after 变化学习；changes 形如 {'water': (0,30)}。 | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/brain.py:256 _record, mud/tests/test_core.py:821 test_effects_delta | prod |

## import

- `aqi.core` runtime  (L2)