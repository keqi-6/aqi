# mud/aqi2/session.py

> `aqi2.session` · 64 行 · 状态 unreachable · 最后提交 2026-10-28 14:18

aqi2 会话：CLI → Observation → Body/Room。不做决策。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `Session.__init__` | `(self, cli)` | — | — | — | ? |
| 21 | `Session.run` | `(self, cmd, timeout)` | — | mud/aqi2/commands.py:5 canonical, mud/aqi/core/envelope.py:40 parse | mud/aqi2/session.py:25 Session.body, mud/aqi2/session.py:45 Session.room | prod |
| 25 | `Session.body` | `(self)` | — | mud/aqi2/session.py:21 Session.run | — | prod |
| 45 | `Session.room` | `(self)` | — | mud/aqi2/session.py:21 Session.run | — | prod |
| 50 | `Session.capabilities` | `(self)` | — | — | — | prod |
| 63 | `Session.close` | `(self)` | — | mud/aqi2/session.py:63 Session.close | mud/aqi2/session.py:63 Session.close | prod |

## import

- `aqi2.transport` MudCLI  (L2)
- `aqi2.observe` parse  (L3)
- `aqi2.commands` canonical  (L4)
- `aqi2.body` Body  (L5)
- `aqi2.world` Room  (L6)
- `time`   (L7)
- `aqi2.capabilities` Capabilities  (L52)
- `aqi2.catalog` sections  (L53)