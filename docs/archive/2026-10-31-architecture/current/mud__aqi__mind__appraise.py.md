# mud/aqi/mind/appraise.py

> `aqi.mind.appraise` · 59 行 · 状态 live · 最后提交 2026-10-28 01:53

评价（appraisal）：事件先被理解成"对我意味着什么"，再决定情绪与下一步。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `_rel` | `(text, world)` | 这件事跟当前意图/需求的关联度（0~1）。 | mud/aqi/mind/plan.py:19 set, mud/aqi/mind/intentions.py:172 current | mud/aqi/mind/appraise.py:26 outcome | internal |
| 26 | `outcome` | `(ok, what, out, state, world, cmds, source)` | — | mud/aqi/mind/appraise.py:10 _rel | mud/aqi/game/context_learning.py:4 learn_context, mud/tests/test_core.py:774 test_appraise | prod |
| 46 | `apply` | `(ap)` | — | mud/aqi/social/affect.py:50 feel, mud/aqi/social/affect.py:41 apply, mud/aqi/core/runtime.py:63 save | mud/aqi/game/context_learning.py:4 learn_context | prod |

## import

- `sys`   (L5)
- `aqi.mind` intentions  (L16)
- `aqi.social` affect  (L49)
- `aqi.core` runtime  (L56)