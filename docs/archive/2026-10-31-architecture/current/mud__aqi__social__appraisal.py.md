# mud/aqi/social/appraisal.py

> `aqi.social.appraisal` · 35 行 · 状态 entry · 最后提交 2026-10-29 07:18

评价：群聊里被接住 / 被晾着，会变成她的情绪与社交需求。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `check_group` | `(group)` | — | mud/bus.py:62 recent, mud/aqi/core/runtime.py:50 load, mud/aqi/social/affect.py:50 feel, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_scope_privacy.py:40 test_empty_group_is_noop | prod |

## import

- `sys`   (L2)
- `time`   (L2)
- `aqi.core` runtime  (L4)
- `bus`   (L10)
- `aqi.social` affect  (L11)