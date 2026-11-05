# mud/aqi/social/group_style.py

> `aqi.social.group_style` · 111 行 · 状态 entry · 最后提交 2026-10-30 04:50

群友说话风格：从真实消息里学节奏、口头禅、样例，跨会话保留。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `_rows` | `(days)` | — | — | mud/aqi/social/group_style.py:41 ingest, mud/aqi/social/group_style.py:86 refresh_phrases | prod |
| 33 | `_phrases` | `(texts, top)` | — | — | mud/aqi/social/group_style.py:41 ingest | internal |
| 41 | `ingest` | `(days)` | — | mud/aqi/social/group_style.py:17 _rows, mud/aqi/social/group_style.py:33 _phrases, mud/aqi/core/runtime.py:63 save | mud/tests/test_core.py:1338 test_group_style | prod |
| 73 | `load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/group_style.py:76 block, mud/aqi/social/group_style.py:86 refresh_phrases | prod |
| 76 | `block` | `()` | — | mud/aqi/social/group_style.py:73 load | plugins/astrbot_plugin_persona_live/main.py:80 group_style, mud/tests/test_core.py:1338 test_group_style | prod |
| 86 | `refresh_phrases` | `()` | 夜间：用一次便宜调用提炼 3-5 个口头禅（失败就沿用 n-gram）。 | mud/aqi/social/group_style.py:17 _rows, mud/aqi/social/group_style.py:73 load, mud/aqi/core/llmcfg.py:57 ask_system, mud/aqi/core/runtime.py:63 save | — | dead |

## import

- `os`   (L4)
- `sys`   (L4)
- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `re`   (L9)
- `sys`   (L9)
- `time`   (L9)
- `collections` Counter  (L11)
- `collections` defaultdict  (L11)
- `aqi.core` runtime  (L12)
- `bus`   (L20)
- `aqi.core` llmcfg  (L92)