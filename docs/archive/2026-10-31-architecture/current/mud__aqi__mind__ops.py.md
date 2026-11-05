# mud/aqi/mind/ops.py

> `aqi.mind.ops` · 101 行 · 状态 live · 最后提交 2026-10-29 08:31

原子行为层：配方只存通用步骤，具体地点/方向/物品在执行时才落地。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `abstract` | `(cmds)` | 具体命令串 → 通用步骤；方向段变成 locate→plan→go。 | — | mud/aqi/mind/behavior.py:14 _pre, mud/aqi/mind/behavior.py:41 record, mud/aqi/memory/recipes.py:91 abstract_for | prod |
| 36 | `_resolve` | `(goal, state, world, need)` | 把意图落到一个具体目标：房间、物品、路线。kind 只来自 need 字段。 | mud/aqi/world/map.py:24 load, mud/aqi/mind/route.py:53 steps, mud/aqi/mind/navigation.py:81 places | mud/aqi2/tests/test_need_from_plan.py:22 test_ops_resolve_without_need_returns_empty, mud/aqi/mind/ops.py:68 instantiate | internal |
| 68 | `instantiate` | `(steps, state, world, goal, need)` | 通用步骤 → 当前可执行的具体命令；落不了就不硬编。 | mud/aqi/mind/ops.py:36 _resolve | mud/aqi2/tests/test_need_from_plan.py:26 test_instantiate_consume_drink_for_hulu, mud/aqi/mind/behavior.py:61 lookup | prod |

## import

- `sys`   (L5)
- `aqi.world` map  (L6)
- `json`   (L38)
- `aqi.core.paths` MUD  (L39)
- `aqi.mind` navigation  (L40)
- `aqi.mind` route  (L40)