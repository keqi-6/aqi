# mud/aqi/mind/worldguard.py

> `aqi.mind.worldguard` · 21 行 · 状态 live · 最后提交 2026-10-28 07:29

语义世界裁判：判断一句话是否在要求另一个世界里的动作。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `boundary_check` | `(text, surface)` | — | mud/aqi/mind/understand.py:217 parse, mud/aqi/core/worlds.py:63 world_of_action | plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |

## import

- `aqi.core.worlds` world_of_action  (L2)
- `aqi.mind` understand  (L9)