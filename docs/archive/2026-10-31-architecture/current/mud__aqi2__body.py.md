# mud/aqi2/body.py

> `aqi2.body` · 46 行 · 状态 unreachable · 最后提交 2026-10-28 09:13

身体事实：只从 CLI hp 观察来，不猜。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 24 | `Body.from_hp` | `(cls, parsed, at, ages)` | — | mud/aqi2/body.py:25 g | — | hook |
| 25 | `g` | `(k, d)` | — | — | mud/aqi2/body.py:24 Body.from_hp | prod |
| 40 | `Body.ratio` | `(self, key)` | — | — | — | prod |
| 45 | `Body.to_dict` | `(self)` | — | — | — | prod |

## import

- `dataclasses` dataclass  (L2)
- `dataclasses` asdict  (L2)
- `dataclasses` field  (L2)
- `time`   (L3)