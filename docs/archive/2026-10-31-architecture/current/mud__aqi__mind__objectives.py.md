# mud/aqi/mind/objectives.py

> `aqi.mind.objectives` · 60 行 · 状态 live · 最后提交 2026-10-30 03:45

目标表：她打算做的事（对齐 projectBEA 的 objectives 表）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `_llm` | `(sys, user, mx, side)` | — | mud/aqi/core/llmcfg.py:57 ask_system | mud/aqi/mind/objectives.py:46 extract | internal |
| 20 | `load` | `()` | 视图：不再另存一份，直接映射 intentions。 | mud/aqi/mind/intentions.py:56 all | mud/reflect3.py:65 gather | prod |
| 29 | `save` | `(items)` | — | — | — | prod |
| 32 | `add` | `(text, kind, source)` | — | mud/aqi/mind/intentions.py:150 add | mud/aqi/mind/objectives.py:46 extract | prod |
| 36 | `pending` | `()` | — | mud/aqi/mind/intentions.py:56 all | mud/aqi/mind/autonomy.py:50 opportunities, mud/aqi/game/refresh.py:228 social, mud/brain.py:256 _record | prod |
| 42 | `close` | `(oid, outcome)` | — | mud/aqi/mind/intentions.py:235 complete, mud/aqi/mind/intentions.py:56 all | mud/brain.py:256 _record | prod |
| 46 | `extract` | `(reply, side)` | 模型驱动：从她的话里读出计划，直接进 intentions。 | mud/aqi/mind/objectives.py:16 _llm, mud/aqi/mind/objectives.py:32 add | — | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `json`   (L6)
- `time`   (L6)
- `aqi.core` llmcfg  (L7)
- `aqi.mind` intentions  (L22)
- `aqi.mind` intentions  (L33)
- `aqi.mind` intentions  (L37)
- `aqi.mind` intentions  (L43)