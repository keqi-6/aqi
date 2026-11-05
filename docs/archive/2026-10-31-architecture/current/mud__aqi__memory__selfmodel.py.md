# mud/aqi/memory/selfmodel.py

> `aqi.memory.selfmodel` · 84 行 · 状态 live · 最后提交 2026-10-30 04:50

她的自我：读自己（L1）与写自己（L2）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 19 | `load` | `()` | — | — | mud/aqi/mind/context.py:14 _b_self, mud/aqi/memory/selfmodel.py:25 lines, mud/aqi/memory/selfmodel.py:28 add | prod |
| 25 | `lines` | `()` | — | mud/aqi/memory/selfmodel.py:19 load | mud/aqi/memory/selfmodel.py:59 report | prod |
| 28 | `add` | `(text, section)` | — | mud/aqi/memory/selfmodel.py:19 load, mud/aqi/memory/facade.py:74 put | mud/aqi/social/anomaly.py:35 record, mud/reflect3.py:156 main, plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent, plugins/astrbot_plugin_persona_live/main.py:880 PersonaLive.self_note | prod |
| 59 | `report` | `(world, state)` | L1：给她一份"我现在是什么样"的自述。 | mud/aqi/memory/skills.py:16 _all, mud/aqi/memory/selfmodel.py:25 lines | plugins/astrbot_plugin_persona_live/main.py:864 PersonaLive.self_report | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `os`   (L9)
- `aqi.core.paths` rt  (L11)
- `aqi.core` store  (L52)
- `aqi.memory` facade  (L53)
- `aqi.memory` skills  (L78)