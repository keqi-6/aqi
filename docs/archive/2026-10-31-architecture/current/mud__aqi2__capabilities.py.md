# mud/aqi2/capabilities.py

> `aqi2.capabilities` · 43 行 · 状态 unreachable · 最后提交 2026-10-28 14:18

能力表：命令目录来自 commands_names.txt；help cmds 只提供主题索引。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `Capabilities.from_catalog` | `(cls, sections, topics, source)` | — | — | — | hook |
| 24 | `Capabilities.from_help` | `(cls, raw)` | — | mud/aqi2/help.py:7 commands | — | hook |
| 28 | `Capabilities.all` | `(self)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi2/capabilities.py:34 Capabilities.has | prod |
| 34 | `Capabilities.has` | `(self, cmd)` | — | mud/aqi2/capabilities.py:28 Capabilities.all | — | prod |
| 37 | `Capabilities.by_section` | `(self, name)` | — | — | — | dead |
| 40 | `Capabilities.is_readonly` | `(self, cmd)` | — | — | — | prod |

## import

- `dataclasses` dataclass  (L2)
- `dataclasses` field  (L2)
- `aqi2.help` commands  (L3)
- `aqi2.help` topics  (L3)
- `aqi2.catalog` EXTRA  (L14)
- `aqi2.catalog` is_readonly  (L41)