# mud/aqi/mind/policy.py

> `aqi.mind.policy` · 57 行 · 状态 entry · 最后提交 2026-10-30 04:50

策略层：规则放 JSON，引擎统一求值。新增情况只改数据，不改代码。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `_rules` | `()` | — | — | mud/aqi/mind/policy.py:40 aims | internal |
| 26 | `_val` | `(state, drv, key, world)` | — | — | mud/aqi/mind/policy.py:40 aims | internal |
| 40 | `aims` | `(state, drv, world)` | — | mud/aqi/mind/policy.py:16 _rules, mud/aqi/mind/policy.py:26 _val | mud/plugins/drives_policy/main.py:3 on_observe, mud/aqi2/tests/test_policy_default.py:25 test_aims_falls_back_when_runtime_policy_missing, mud/aqi2/tests/test_policy_default.py:37 test_runtime_policy_still_wins, mud/tests/test_core.py:94 test_policy_broke | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` MUD  (L6)
- `json`   (L7)
- `aqi.core.paths` rt  (L9)