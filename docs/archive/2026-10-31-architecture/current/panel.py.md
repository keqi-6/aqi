# panel.py

> `panel` · 225 行 · 状态 entry · 最后提交 2026-10-28 17:35

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `run` | `(cmd)` | — | — | panel.py:16 qq_running, panel.py:45 aqi_presence, panel.py:81 stop_qq | prod |
| 11 | `port_open` | `(p)` | — | — | panel.py:66 status | internal |
| 16 | `qq_running` | `()` | — | panel.py:8 run | panel.py:66 status, panel.py:76 start_qq | internal |
| 19 | `astrbot_pids` | `()` | — | — | panel.py:66 status, panel.py:84 start_astrbot, panel.py:92 stop_astrbot | internal |
| 31 | `napcat_login` | `()` | — | — | panel.py:66 status | prod |
| 45 | `aqi_presence` | `(qq_ok)` | — | mud/aqi2/cli.py:23 alive, panel.py:8 run | panel.py:66 status | internal |
| 66 | `status` | `()` | — | panel.py:16 qq_running, panel.py:19 astrbot_pids, panel.py:31 napcat_login, panel.py:11 port_open, panel.py:45 aqi_presence | panel.py:205 H.do_GET | prod |
| 76 | `start_qq` | `()` | — | panel.py:16 qq_running | — | internal |
| 81 | `stop_qq` | `()` | — | panel.py:8 run | — | internal |
| 84 | `start_astrbot` | `()` | — | panel.py:19 astrbot_pids | — | internal |
| 92 | `stop_astrbot` | `()` | — | panel.py:19 astrbot_pids | — | internal |
| 200 | `H._send` | `(self, body, ct)` | — | — | panel.py:205 H.do_GET | prod |
| 205 | `H.do_GET` | `(self)` | — | panel.py:200 H._send, panel.py:66 status, mud/aqi2/loop.py:202 fn | — | dead |
| 223 | `H.log_message` | `(self)` | — | — | — | dead |

## import

- `json`   (L1)
- `os`   (L1)
- `socket`   (L1)
- `subprocess`   (L1)
- `sys`   (L1)
- `threading`   (L1)
- `time`   (L1)
- `urllib.request`   (L1)
- `http.server` BaseHTTPRequestHandler  (L2)
- `http.server` ThreadingHTTPServer  (L2)
- `hashlib`   (L33)
- `aqi2` cli  (L48)
- `aqi.core.presence` compute  (L59)