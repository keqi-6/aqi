# mud/aqi/mind/experience.py

> `aqi.mind.experience` · 31 行 · 状态 live · 最后提交 2026-10-28 04:00

经验回灌：把教训、失败命令、已验证配方带进当前决策。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 7 | `brief` | `(state, world, n)` | — | mud/aqi/memory/lessons.py:46 recent, mud/aqi/memory/skills.py:16 _all, mud/aqi/mind/intentions.py:172 current, mud/aqi/mind/behavior.py:61 lookup | mud/aqi/mind/context.py:168 _b_exp, mud/tests/test_core.py:529 test_experience | prod |

## import

- `sys`   (L4)
- `aqi.memory` lessons  (L11)
- `aqi.memory` skills  (L17)
- `aqi.mind` intentions  (L24)
- `aqi.mind` behavior  (L24)