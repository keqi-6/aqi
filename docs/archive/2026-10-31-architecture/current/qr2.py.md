# qr2.py

> `qr2` · 76 行 · 状态 orphan · 最后提交 2026-10-26 17:35

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 42 | `regen` | `()` | — | — | qr2.py:64 H.do_GET | prod |
| 60 | `H._b` | `(self, b, ct)` | — | — | qr2.py:64 H.do_GET | prod |
| 64 | `H.do_GET` | `(self)` | — | qr2.py:60 H._b, qr2.py:42 regen | — | dead |
| 74 | `H.log_message` | `(self)` | — | — | — | dead |

## import

- `os`   (L1)
- `time`   (L1)
- `threading`   (L1)
- `subprocess`   (L1)
- `json`   (L1)
- `http.server` BaseHTTPRequestHandler  (L2)
- `http.server` HTTPServer  (L2)