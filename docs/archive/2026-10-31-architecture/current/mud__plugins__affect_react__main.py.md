# mud/plugins/affect_react/main.py

> `plugins.affect_react.main` · 20 行 · 状态 entry · 最后提交 2026-10-28 06:46

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 3 | `_d` | `(pre, post, k)` | — | — | mud/plugins/affect_react/main.py:7 on_action | prod |
| 7 | `on_action` | `(ctx, action, result, state, room, ok)` | 情绪跟着"需求有没有被满足"走，不跟着动作次数走。 | mud/plugins/affect_react/main.py:3 _d, mud/aqi/social/affect.py:41 apply, mud/aqi/social/affect.py:32 current | — | test-only |

## import

- `aqi.social` affect  (L1)
- `aqi.core.num` num  (L2)