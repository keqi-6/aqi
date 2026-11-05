# mud/mcp_server.py

> `mcp_server` · 151 行 · 状态 entry · 最后提交 2026-10-28 16:24

MUD MCP 服务器：把她的"身体"暴露成 MCP 工具，任何 DSH/agent 都能驱动。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 36 | `_perceive` | `(full)` | — | — | mud/mcp_server.py:107 handle | internal |
| 43 | `_act` | `(cmd)` | — | — | mud/mcp_server.py:107 handle | prod |
| 47 | `_recall` | `(query, k, world)` | — | mud/aqi/core/store.py:115 query | mud/mcp_server.py:107 handle | internal |
| 55 | `_note` | `(text, kind)` | — | mud/aqi/core/store.py:57 put | mud/mcp_server.py:107 handle | internal |
| 60 | `_forget` | `(text, reason)` | — | mud/aqi/core/store.py:115 query, mud/aqi/core/store.py:225 invalidate | mud/mcp_server.py:107 handle | internal |
| 69 | `_related` | `(text, k)` | — | mud/aqi/core/store.py:115 query, mud/aqi/core/store.py:205 related | mud/mcp_server.py:107 handle | internal |
| 77 | `_persona` | `()` | — | mud/aqi/memory/memory_os.py:38 working | mud/mcp_server.py:107 handle | internal |
| 103 | `_recent` | `(n)` | — | mud/aqi/core/store.py:115 query | mud/mcp_server.py:107 handle | prod |
| 107 | `handle` | `(req)` | — | mud/mcp_server.py:36 _perceive, mud/mcp_server.py:43 _act, mud/mcp_server.py:103 _recent, mud/mcp_server.py:47 _recall, mud/mcp_server.py:55 _note, mud/mcp_server.py:60 _forget, mud/mcp_server.py:69 _related, mud/mcp_server.py:77 _persona | mud/mcp_server.py:140 main | prod |
| 140 | `main` | `()` | — | mud/mcp_server.py:107 handle | — | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` MUD  (L6)
- `json`   (L7)
- `sys`   (L7)
- `aqi2.cli_body` CLIBody  (L10)
- `aqi.core` store  (L48)
- `aqi.core` store  (L56)
- `aqi.core` store  (L61)
- `aqi.core` store  (L70)
- `json`   (L78)
- `aqi.core` store  (L104)
- `affect`   (L92)
- `aqi.memory` memory_os  (L95)