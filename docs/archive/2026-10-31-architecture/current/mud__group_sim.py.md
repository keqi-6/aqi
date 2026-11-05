# mud/group_sim.py

> `group_sim` · 31 行 · 状态 entry · 最后提交 2026-10-29 03:13

大群策略模拟：不接真实群，也能验证限流/观察模式。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `simulate` | `(n, interval_s, group)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save, mud/aqi/social/qq_policy.py:27 allow, mud/aqi/social/qq_policy.py:41 record, mud/aqi/social/qq_policy.py:17 policy | — | internal |

## import

- `sys`   (L3)
- `aqi.social` qq_policy  (L9)
- `aqi.core` runtime  (L10)
- `time`   (L15)