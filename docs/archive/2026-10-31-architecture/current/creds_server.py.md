# creds_server.py

> `creds_server` · 38 行 · 状态 orphan · 最后提交 2026-10-26 17:35

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 19 | `H._send` | `(self, body, code)` | — | — | creds_server.py:23 H.do_GET, creds_server.py:25 H.do_POST | prod |
| 23 | `H.do_GET` | `(self)` | — | creds_server.py:19 H._send | — | dead |
| 25 | `H.do_POST` | `(self)` | — | creds_server.py:19 H._send | — | dead |
| 35 | `H.log_message` | `(self)` | — | — | — | dead |

## import

- `json`   (L1)
- `os`   (L1)
- `urllib.parse`   (L1)
- `http.server` BaseHTTPRequestHandler  (L2)
- `http.server` HTTPServer  (L2)