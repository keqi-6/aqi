# mud/aqi2/transport.py

> `aqi2.transport` · 238 行 · 状态 live · 最后提交 2026-10-30 09:21

aqi2 CLI：连接、登录、发送、提示符。不解析游戏内容。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `room_in` | `(text)` | 这段回显是否已经能解析出一个房间（与 live 同一套格式解析）。 | mud/aqi/body/parse.py:12 look | mud/aqi2/tests/test_transport_room_parse.py:11 test_room_in_parses_room, mud/aqi2/tests/test_transport_login.py:15 test_room_in_both_exit_phrasings, mud/aqi2/tests/test_transport_login.py:20 test_not_a_room, mud/aqi2/transport.py:117 MudCLI.login | internal |
| 25 | `MudCLI.__init__` | `(self, host, port, login)` | — | — | — | ? |
| 37 | `MudCLI.state` | `(self)` | — | — | — | hook |
| 44 | `MudCLI.health` | `(self)` | — | — | — | prod |
| 49 | `MudCLI._drop` | `(self, reason)` | — | mud/aqi2/transport.py:237 MudCLI.close | mud/aqi2/transport.py:61 MudCLI.connect, mud/aqi2/transport.py:75 MudCLI._recv, mud/aqi2/transport.py:108 MudCLI._send_raw, mud/aqi2/transport.py:117 MudCLI.login, mud/aqi2/transport.py:188 MudCLI.send, mud/aqi2/transport.py:237 MudCLI.close | prod |
| 61 | `MudCLI.connect` | `(self, timeout)` | — | mud/aqi2/transport.py:117 MudCLI.login, mud/aqi2/transport.py:49 MudCLI._drop | mud/aqi2/transport.py:108 MudCLI._send_raw, mud/aqi2/transport.py:117 MudCLI.login, mud/aqi2/transport.py:188 MudCLI.send | prod |
| 75 | `MudCLI._recv` | `(self, seconds)` | — | mud/aqi2/transport.py:49 MudCLI._drop | mud/aqi2/transport.py:95 MudCLI.read_until, mud/aqi2/transport.py:167 MudCLI._settle_climb | prod |
| 95 | `MudCLI.read_until` | `(self, pred, timeout)` | — | mud/aqi2/transport.py:75 MudCLI._recv | mud/aqi2/transport.py:105 MudCLI.read_prompt, mud/aqi2/transport.py:117 MudCLI.login, mud/aqi2/transport.py:220 MudCLI.send_paged | prod |
| 105 | `MudCLI.read_prompt` | `(self, timeout)` | — | mud/aqi2/transport.py:95 MudCLI.read_until | mud/aqi2/transport.py:117 MudCLI.login, mud/aqi2/transport.py:188 MudCLI.send | prod |
| 108 | `MudCLI._send_raw` | `(self, line)` | — | mud/aqi2/transport.py:61 MudCLI.connect, mud/aqi2/transport.py:49 MudCLI._drop | mud/aqi2/transport.py:117 MudCLI.login, mud/aqi2/transport.py:188 MudCLI.send, mud/aqi2/transport.py:220 MudCLI.send_paged | prod |
| 117 | `MudCLI.login` | `(self, timeout)` | 按服务器提示登录；密码只在内存里，不写日志。 | mud/aqi2/transport.py:61 MudCLI.connect, mud/aqi2/transport.py:95 MudCLI.read_until, mud/aqi2/transport.py:108 MudCLI._send_raw, mud/aqi2/transport.py:15 room_in, mud/aqi2/transport.py:105 MudCLI.read_prompt, mud/aqi2/transport.py:49 MudCLI._drop | mud/aqi2/transport.py:61 MudCLI.connect, mud/aqi2/transport.py:188 MudCLI.send | prod |
| 167 | `MudCLI._settle_climb` | `(self, seconds)` | 特殊移动会先回提示符、约 10s 后才发到达消息；有界读后续，不 sleep。 | mud/aqi2/transport.py:75 MudCLI._recv | mud/aqi2/transport.py:188 MudCLI.send | internal |
| 188 | `MudCLI.send` | `(self, cmd, timeout)` | — | mud/aqi2/transport.py:61 MudCLI.connect, mud/aqi2/transport.py:117 MudCLI.login, mud/aqi2/transport.py:108 MudCLI._send_raw, mud/aqi2/transport.py:105 MudCLI.read_prompt, mud/aqi2/transport.py:167 MudCLI._settle_climb, mud/aqi2/transport.py:49 MudCLI._drop | mud/aqi2/transport.py:220 MudCLI.send_paged | prod |
| 220 | `MudCLI.send_paged` | `(self, cmd, timeout, max_pages)` | 发命令并翻完 MUD pager。 | mud/aqi2/transport.py:188 MudCLI.send, mud/aqi2/transport.py:108 MudCLI._send_raw, mud/aqi2/transport.py:95 MudCLI.read_until | — | prod |
| 237 | `MudCLI.close` | `(self)` | — | mud/aqi2/transport.py:49 MudCLI._drop | mud/aqi2/transport.py:49 MudCLI._drop | prod |

## import

- `codecs`   (L2)
- `json`   (L2)
- `os`   (L2)
- `re`   (L2)
- `select`   (L2)
- `socket`   (L2)
- `time`   (L2)
- `aqi.body` parse  (L18)