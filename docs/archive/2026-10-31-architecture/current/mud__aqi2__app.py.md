# mud/aqi2/app.py

> `aqi2.app` · 39 行 · 状态 orphan · 最后提交 2026-10-28 09:13

aqi2 最小回合：Observation → Body/Room → 候选 → 一条命令。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `one_turn` | `(session)` | — | mud/aqi/game/result.py:119 judge | — | dead |

## import

- `json`   (L2)
- `aqi2.session` Session  (L3)
- `aqi2.mind` choose  (L4)
- `aqi2.result` judge  (L5)
- `aqi2.feedback` learn  (L6)
- `aqi2.containers` Container  (L18)