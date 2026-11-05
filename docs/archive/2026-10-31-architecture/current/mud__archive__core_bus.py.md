# mud/archive/core_bus.py

> `archive.core_bus` · 23 行 · 状态 legacy · 最后提交 2026-10-27 11:22

事件总线：内核与插件之间只通过事件通信。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 5 | `Bus.__init__` | `(self, path)` | — | — | — | ? |
| 9 | `Bus.on` | `(self, topic, fn)` | — | — | — | dead |
| 12 | `Bus.emit` | `(self, topic, payload)` | — | mud/aqi2/loop.py:202 fn | — | dead |

## import

- `json`   (L2)
- `time`   (L2)