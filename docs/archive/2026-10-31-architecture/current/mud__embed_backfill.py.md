# mud/embed_backfill.py

> `embed_backfill` · 34 行 · 状态 entry · 最后提交 2026-10-27 16:50

给库里还缺向量的文档补上嵌入（走本地 8765 服务）。分批、可中断、幂等。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `main` | `(limit)` | — | mud/aqi/core/store.py:29 _conn, mud/aqi/core/store.py:97 set_embedding | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` MUD  (L4)
- `json`   (L5)
- `sys`   (L5)
- `time`   (L5)
- `aqi.core` store  (L7)
- `urllib.request`   (L22)