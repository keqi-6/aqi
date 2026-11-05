# mud/probe_worlds.py

> `probe_worlds` · 21 行 · 状态 entry · 最后提交 2026-10-27 16:50

探针：直接问模型"两个世界"的问题，检查她的理解（不进聊天，只验证）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `main` | `()` | — | mud/aqi/core/worlds.py:41 context, mud/aqi/core/llmcfg.py:57 ask_system | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` MUD  (L4)
- `sys`   (L5)
- `aqi.core` worlds  (L7)
- `aqi.core` llmcfg  (L8)