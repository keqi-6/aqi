# qr_server.py

> `qr_server` · 85 行 · 状态 orphan · 最后提交 2026-10-26 17:35

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 40 | `regen` | `()` | — | — | qr_server.py:70 H.do_GET | prod |
| 62 | `H._html` | `(self, body)` | — | — | qr_server.py:70 H.do_GET | dead |
| 66 | `H._json` | `(self, obj)` | — | — | qr_server.py:70 H.do_GET | prod |
| 70 | `H.do_GET` | `(self)` | — | qr_server.py:66 H._json, qr_server.py:40 regen, qr_server.py:62 H._html | — | dead |
| 83 | `H.log_message` | `(self)` | — | — | — | dead |

## import

- `os`   (L1)
- `time`   (L1)
- `threading`   (L1)
- `subprocess`   (L1)
- `http.server` BaseHTTPRequestHandler  (L2)
- `http.server` HTTPServer  (L2)