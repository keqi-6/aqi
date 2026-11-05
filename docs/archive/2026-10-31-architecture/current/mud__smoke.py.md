# mud/smoke.py

> `smoke` · 63 行 · 状态 entry · 最后提交 2026-10-27 16:50

能力冒烟：检查"该在工作的东西还在工作"，坏了立刻发现。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `_age_h` | `(path)` | — | — | mud/smoke.py:18 check | internal |
| 14 | `_lines` | `(path)` | — | — | mud/smoke.py:18 check | internal |
| 18 | `check` | `()` | — | mud/aqi/core/store.py:246 stats, mud/smoke.py:10 _age_h, mud/aqi/body/capture.py:14 segments, mud/smoke.py:14 _lines | — | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` MUD  (L6)
- `aqi.core.paths` DATA  (L6)
- `json`   (L7)
- `os`   (L7)
- `sys`   (L7)
- `time`   (L7)
- `glob`   (L50)
- `aqi.core` store  (L22)
- `aqi.core` store  (L33)
- `aqi.body` capture  (L43)