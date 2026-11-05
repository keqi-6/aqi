# mud/mcp_qq.py

> `mcp_qq` · 105 行 · 状态 entry · 最后提交 2026-10-29 05:00

QQ MCP 服务器：把 QQ 群也变成 agent 的一个"世界"（只读+受限发送）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 27 | `_api` | `(action, payload)` | — | — | mud/mcp_qq.py:32 _status, mud/mcp_qq.py:56 _send | internal |
| 32 | `_status` | `()` | — | mud/mcp_qq.py:27 _api | mud/mcp_qq.py:72 handle | prod |
| 39 | `_recent` | `(minutes, limit, allow_private)` | — | — | mud/aqi2/tests/test_mcp_qq_private.py:28 test_recent_default_excludes_private, mud/aqi2/tests/test_mcp_qq_private.py:35 test_recent_explicit_allow_private, mud/mcp_qq.py:72 handle | prod |
| 56 | `_send` | `(text, group_id)` | — | mud/mcp_qq.py:27 _api | mud/mcp_qq.py:72 handle | prod |
| 72 | `handle` | `(req)` | — | mud/mcp_qq.py:32 _status, mud/mcp_qq.py:39 _recent, mud/mcp_qq.py:56 _send | mud/mcp_qq.py:94 main | prod |
| 94 | `main` | `()` | — | mud/mcp_qq.py:72 handle | — | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` MUD  (L6)
- `json`   (L7)
- `os`   (L7)
- `sys`   (L7)
- `time`   (L7)
- `urllib.request`   (L7)