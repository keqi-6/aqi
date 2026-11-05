# mud/aqi/core/router.py

> `aqi.core.router` · 17 行 · 状态 live · 最后提交 2026-10-28 16:44

确定性路由：envelope.target 必须等于当前频道；绝不跨频道投递。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `route` | `(env, current, private_refs)` | — | — | mud/aqi2/tests/test_router.py:8 test_mud_action_on_mud_delivers, mud/aqi2/tests/test_router.py:13 test_mud_action_on_qq_drops, mud/aqi2/tests/test_router.py:19 test_qq_reply_on_group_delivers, mud/aqi2/tests/test_router.py:24 test_qq_private_on_group_drops, mud/aqi2/tests/test_private_refs.py:28 test_group_reply_referencing_private_drops, mud/aqi2/tests/test_router.py:29 test_private_ref_to_group_drops, mud/aqi/social/qq_delivery.py:54 prepare | prod |

## import

- `aqi.core.envelope` Envelope  (L5)
- `aqi.core.envelope` validate  (L5)