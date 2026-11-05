# mud/aqi/social/research.py

> `aqi.social.research` · 30 行 · 状态 live · 最后提交 2026-10-27 16:50

查一下：不知道的事，用 DeepSeek 官方 Search 接口查（只读，按次计费）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 7 | `search` | `(query, count, timeout)` | — | mud/aqi/core/llmcfg.py:10 creds | plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 29 | `brief` | `(results, n)` | — | — | plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |

## import

- `sys`   (L4)
- `aiohttp`   (L9)
- `aqi.core` llmcfg  (L10)