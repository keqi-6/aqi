# mud/aqi/transport/mud.py

> `aqi.transport.mud` · 128 行 · 状态 live · 最后提交 2026-10-29 02:33

MUD CLI 适配层：一条长连接，直接发送文本命令，按提示符收取结果。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `MudCLI.__init__` | `(self, host, port, login)` | — | — | — | ? |
| 21 | `MudCLI.connect` | `(self, timeout)` | — | mud/aqi/transport/mud.py:64 MudCLI.login | mud/aqi/transport/mud.py:59 MudCLI._send_raw, mud/aqi/transport/mud.py:64 MudCLI.login, mud/aqi/transport/mud.py:111 MudCLI.send | prod |
| 29 | `MudCLI._recv` | `(self, seconds)` | — | — | mud/aqi/transport/mud.py:46 MudCLI.read_until | prod |
| 46 | `MudCLI.read_until` | `(self, pred, timeout)` | — | mud/aqi/transport/mud.py:29 MudCLI._recv | mud/aqi/transport/mud.py:56 MudCLI.read_prompt, mud/aqi/transport/mud.py:64 MudCLI.login | prod |
| 56 | `MudCLI.read_prompt` | `(self, timeout)` | — | mud/aqi/transport/mud.py:46 MudCLI.read_until | mud/aqi/transport/mud.py:64 MudCLI.login, mud/aqi/transport/mud.py:111 MudCLI.send | prod |
| 59 | `MudCLI._send_raw` | `(self, line)` | — | mud/aqi/transport/mud.py:21 MudCLI.connect | mud/aqi/transport/mud.py:64 MudCLI.login, mud/aqi/transport/mud.py:111 MudCLI.send | prod |
| 64 | `MudCLI.login` | `(self, timeout)` | 按服务器提示登录；密码只在内存里，不写日志。 | mud/aqi/transport/mud.py:21 MudCLI.connect, mud/aqi/transport/mud.py:46 MudCLI.read_until, mud/aqi/transport/mud.py:59 MudCLI._send_raw, mud/aqi/transport/mud.py:56 MudCLI.read_prompt | mud/aqi/transport/mud.py:21 MudCLI.connect, mud/aqi/transport/mud.py:111 MudCLI.send | prod |
| 111 | `MudCLI.send` | `(self, cmd, timeout)` | — | mud/aqi/transport/mud.py:21 MudCLI.connect, mud/aqi/transport/mud.py:64 MudCLI.login, mud/aqi/transport/mud.py:59 MudCLI._send_raw, mud/aqi/transport/mud.py:56 MudCLI.read_prompt | — | prod |
| 125 | `MudCLI.close` | `(self)` | — | mud/aqi/transport/mud.py:125 MudCLI.close | mud/aqi/transport/mud.py:125 MudCLI.close | prod |

## import

- `codecs`   (L4)
- `json`   (L4)
- `os`   (L4)
- `re`   (L4)
- `select`   (L4)
- `socket`   (L4)
- `time`   (L4)
- `aqi.core.paths` MUD  (L66)