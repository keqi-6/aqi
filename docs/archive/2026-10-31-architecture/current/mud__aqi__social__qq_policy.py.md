# mud/aqi/social/qq_policy.py

> `aqi.social.qq_policy` · 62 行 · 状态 live · 最后提交 2026-10-29 05:34

群聊策略：观察模式 / 硬限流 / 冷热因子。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `chat_key` | `(group_id, sender)` | 群用 group_id，私聊用 private:<sender>；两者限流互不影响。 | — | mud/aqi2/tests/test_private_not_group_capped.py:9 test_private_replies_bypass_group_limits, mud/aqi2/tests/test_qq_private_policy.py:20 test_chat_key_shape, mud/aqi2/tests/test_qq_many_groups.py:9 test_100_groups_are_isolated, mud/aqi2/tests/test_qq_private_policy.py:25 test_private_and_group_limits_are_independent, mud/aqi/social/qq_delivery.py:54 prepare | prod |
| 17 | `policy` | `(group)` | — | mud/aqi/core/runtime.py:50 load | mud/group_sim.py:6 simulate, mud/aqi/social/qq_policy.py:27 allow, mud/aqi2/tests/test_qq_scopes.py:52 test_new_group_policy_is_active_not_observe | prod |
| 27 | `allow` | `(group, proactive)` | — | mud/aqi/social/qq_policy.py:17 policy, mud/aqi/core/runtime.py:50 load | mud/aqi2/tests/test_private_not_group_capped.py:9 test_private_replies_bypass_group_limits, mud/aqi2/tests/test_qq_many_groups.py:9 test_100_groups_are_isolated, mud/group_sim.py:6 simulate, mud/aqi2/tests/test_qq_private_policy.py:25 test_private_and_group_limits_are_independent, mud/aqi/social/qq_delivery.py:54 prepare, mud/aqi2/tests/test_qq_scopes.py:52 test_new_group_policy_is_active_not_observe, mud/spontaneous.py:64 main, mud/tests/test_core.py:1361 test_qq_policy | prod |
| 41 | `record` | `(group)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_private_not_group_capped.py:9 test_private_replies_bypass_group_limits, mud/aqi2/tests/test_qq_many_groups.py:9 test_100_groups_are_isolated, mud/group_sim.py:6 simulate, mud/aqi2/tests/test_qq_private_policy.py:25 test_private_and_group_limits_are_independent, mud/aqi/social/qq_policy.py:57 mark_reply, mud/spontaneous.py:64 main, mud/tests/test_core.py:1361 test_qq_policy | prod |
| 47 | `interject_factor` | `(group)` | 活跃 ×1.5；冷场 ×0.4。 | mud/aqi/core/runtime.py:50 load | — | dead |
| 57 | `mark_reply` | `(group)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save, mud/aqi/social/qq_policy.py:41 record | mud/aqi/social/qq_delivery.py:54 prepare | prod |
| 61 | `mark_msg` | `(group)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | — | prod |

## import

- `sys`   (L4)
- `time`   (L4)
- `aqi.core` runtime  (L6)