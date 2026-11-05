# legacy/client.py

> `legacy.client` · 93 行 · 状态 legacy · 最后提交 2026-10-27 05:16

北大侠客行 MUD 客户端（最小可用）——连接、登录、收发、落盘。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `Mud.__init__` | `(self, account, password)` | — | — | — | ? |
| 18 | `Mud.clean` | `(self, b)` | — | — | legacy/client.py:24 Mud.read | prod |
| 24 | `Mud.read` | `(self, timeout)` | — | legacy/client.py:18 Mud.clean | legacy/client.py:48 Mud.connect, legacy/client.py:55 Mud.login | prod |
| 44 | `Mud.send` | `(self, line)` | — | — | legacy/client.py:48 Mud.connect, legacy/client.py:55 Mud.login | prod |
| 48 | `Mud.connect` | `(self)` | — | legacy/client.py:24 Mud.read, legacy/client.py:44 Mud.send | — | prod |
| 55 | `Mud.login` | `(self, timeout)` | 处理登录/注册的常见提示。返回是否成功（看到 'hp' 或 '这里' 之类的场景描述）。 | legacy/client.py:24 Mud.read, legacy/client.py:44 Mud.send | — | prod |
| 82 | `Mud.close` | `(self)` | — | legacy/client.py:82 Mud.close | legacy/client.py:82 Mud.close | prod |

## import

- `socket`   (L2)
- `time`   (L2)
- `re`   (L2)
- `json`   (L2)
- `os`   (L2)
- `datetime`   (L2)