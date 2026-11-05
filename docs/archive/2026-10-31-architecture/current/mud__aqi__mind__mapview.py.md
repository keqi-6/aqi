# mud/aqi/mind/mapview.py

> `aqi.mind.mapview` · 57 行 · 状态 live · 最后提交 2026-10-27 16:50

她脑子里的地图：只包含自己走过/知道的房间，按当前位置展开。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `load` | `()` | — | mud/aqi/mind/explore.py:15 load_map | mud/aqi/mind/mapview.py:11 brief, mud/aqi/mind/mapview.py:27 text | prod |
| 11 | `brief` | `(state)` | 常驻小地图：当前位置、出口、没走过的方向。 | mud/aqi/mind/mapview.py:8 load | mud/aqi/game/refresh.py:5 context | prod |
| 27 | `text` | `(state, max_rooms)` | — | mud/aqi/mind/mapview.py:8 load, mud/aqi/mind/explore.py:19 visits, mud/aqi/mind/plan.py:19 set | mud/aqi/mind/context.py:128 _b_map, mud/tests/test_core.py:1004 test_mapview | prod |

## import

- `sys`   (L2)
- `aqi.mind` explore  (L4)