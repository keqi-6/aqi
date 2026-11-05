# pwd_form.py

> `pwd_form` · 42 行 · 状态 orphan · 最后提交 2026-10-26 17:35

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 25 | `H._s` | `(self, body, code)` | — | — | pwd_form.py:29 H.do_GET, pwd_form.py:30 H.do_POST | test-only |
| 29 | `H.do_GET` | `(self)` | — | pwd_form.py:25 H._s | — | dead |
| 30 | `H.do_POST` | `(self)` | — | pwd_form.py:25 H._s | — | dead |
| 40 | `H.log_message` | `(self)` | — | — | — | dead |

## import

- `hashlib`   (L1)
- `os`   (L1)
- `urllib.parse`   (L1)
- `json`   (L1)
- `http.server` BaseHTTPRequestHandler  (L2)
- `http.server` HTTPServer  (L2)