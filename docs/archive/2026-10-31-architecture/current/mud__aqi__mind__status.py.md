# mud/aqi/mind/status.py

> `aqi.mind.status` · 41 行 · 状态 live · 最后提交 2026-10-27 11:22

游戏状态词表：只写有证据的映射，不猜。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 18 | `label` | `(kind, value, maximum)` | — | — | mud/aqi/mind/status.py:27 snapshot | prod |
| 27 | `snapshot` | `(hp)` | 把 hp 数值翻译成状态词 + 建议动作。 | mud/aqi/mind/status.py:18 label | mud/brain.py:167 _observe_ctx | prod |

## import
