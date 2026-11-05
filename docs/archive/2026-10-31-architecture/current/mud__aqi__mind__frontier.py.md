# mud/aqi/mind/frontier.py

> `aqi.mind.frontier` · 26 行 · 状态 live · 最后提交 2026-10-27 15:10

探索前沿：哪条出口还没走过、哪个方向信息量最大。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `exits` | `(state, map_data)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi/mind/frontier.py:14 frontier | prod |
| 14 | `frontier` | `(state, map_data)` | 返回 (未探索出口列表, 已探索比例提示)。 | mud/aqi/mind/frontier.py:4 exits | — | prod |
| 19 | `agenda` | `(hour)` | 一天里的节奏：人不是每刻都在做同一件事。 | — | mud/aqi/game/refresh.py:5 context | prod |

## import

- `time`   (L21)