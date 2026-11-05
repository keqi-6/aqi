# mud/aqi2/cli.py

> `aqi2.cli` · 68 行 · 状态 entry · 最后提交 2026-10-29 11:50

DSH CLI 客户端：把一条命令发给常驻 MUD CLI 服务。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 7 | `send` | `(cmd, timeout, persist, token, parse)` | — | — | mud/aqi2/cli_body.py:15 CLIClient.send, mud/aqi2/cli.py:23 alive, mud/aqi2/cli.py:55 main | prod |
| 23 | `alive` | `(timeout)` | 判活：必须真的拿到房间，不以 socket 存在/无 error 为准。 | mud/aqi2/cli.py:7 send, mud/aqi2/cli.py:31 _probe | mud/aqi2/tests/test_alive_retry.py:7 test_alive_retries_once_on_empty, mud/aqi2/tests/test_alive_retry.py:26 test_alive_twice_empty_still_fails, mud/aqi2/cli_brain.py:43 _service_ok, panel.py:45 aqi_presence, mud/aqi2/tests/test_alive_retry.py:49 test_alive_retries_once_on_body_disconnected, healthcheck.py:57 cli_body, mud/svc.py:170 start | prod |
| 31 | `_probe` | `()` | — | — | mud/aqi2/cli.py:23 alive | internal |
| 55 | `main` | `()` | — | mud/aqi2/cli.py:7 send | — | prod |

## import

- `json`   (L3)
- `os`   (L3)
- `socket`   (L3)
- `sys`   (L3)
- `time`   (L3)