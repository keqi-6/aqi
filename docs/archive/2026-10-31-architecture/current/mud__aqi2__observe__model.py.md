# mud/aqi2/observe/model.py

> `aqi2.observe.model` · 28 行 · 状态 unreachable · 最后提交 2026-10-28 08:48

Observation：一条 CLI 回显的结构化事实。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `Observation.get` | `(self, key, default)` | — | mud/aqi2/observe/model.py:15 Observation.get | mud/aqi2/observe/model.py:15 Observation.get | prod |
| 18 | `Observation.to_dict` | `(self)` | — | — | — | prod |
| 21 | `parse` | `(cmd, raw)` | — | mud/aqi2/observe/parsers.py:7 dispatch | — | prod |

## import

- `dataclasses` dataclass  (L2)
- `dataclasses` field  (L2)
- `dataclasses` asdict  (L2)
- `time`   (L3)
- `.` parsers  (L5)