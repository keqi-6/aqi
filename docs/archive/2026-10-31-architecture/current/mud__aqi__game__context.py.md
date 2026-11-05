# mud/aqi/game/context.py

> `aqi.game.context` · 72 行 · 状态 live · 最后提交 2026-10-29 07:31

决策前上下文：路径记忆、注意力、知识提示、工作记忆。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `build` | `(st, world)` | — | mud/aqi/memory/knowledge.py:22 search, mud/aqi/social/affect.py:64 tone, mud/aqi/memory/facade.py:201 context_pack, mud/aqi/memory/recall_llm.py:27 select, mud/aqi/memory/recall_llm.py:15 _situation, mud/aqi/mind/wm.py:16 assemble | — | prod |

## import

- `time`   (L2)
- `aqi.mind` worldmap  (L6)
- `aqi.core.num` num  (L16)
- `aqi.memory` knowledge  (L17)
- `aqi.mind` wm  (L31)
- `aqi.memory` facade  (L32)
- `aqi.social` affect  (L33)
- `aqi.memory` recall_llm  (L59)