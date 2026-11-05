# mud/aqi2/stagnation.py

> `aqi2.stagnation` · 62 行 · 状态 live · 最后提交 2026-10-28 14:18

停滞检测：只停/提醒，不强制换方向。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `_num` | `(state, key)` | — | — | mud/aqi2/stagnation.py:21 _snapshot | prod |
| 21 | `_snapshot` | `(state)` | — | mud/aqi2/stagnation.py:11 _num | mud/aqi2/stagnation.py:27 note | prod |
| 27 | `note` | `(world, state, plan)` | — | mud/aqi2/stagnation.py:21 _snapshot | mud/aqi2/tests/test_stagnation.py:7 _note, mud/aqi2/loop.py:112 one_tick | prod |

## import

- `time`   (L6)