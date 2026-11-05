# mud/aqi/world/rooms.py

> `aqi.world.rooms` · 24 行 · 状态 orphan · 最后提交 2026-10-28 07:51

房间只读查询：map.json 的结构只在这里解释。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `all_rooms` | `(map_data)` | — | mud/aqi/world/map.py:24 load | mud/aqi/world/rooms.py:7 get, mud/aqi/world/rooms.py:10 exists | dead |
| 7 | `get` | `(name, map_data)` | — | mud/aqi/world/rooms.py:4 all_rooms | mud/aqi/world/rooms.py:13 exits, mud/aqi/world/rooms.py:16 items, mud/aqi/world/rooms.py:19 npcs | prod |
| 10 | `exists` | `(name, map_data)` | — | mud/aqi/world/rooms.py:4 all_rooms | mud/tests/test_core.py:1384 test_rooms_facade | prod |
| 13 | `exits` | `(name, map_data)` | — | mud/aqi/world/rooms.py:7 get | mud/tests/test_core.py:1384 test_rooms_facade | prod |
| 16 | `items` | `(name, map_data)` | — | mud/aqi/world/rooms.py:7 get | mud/aqi/world/rooms.py:22 has_item | prod |
| 19 | `npcs` | `(name, map_data)` | — | mud/aqi/world/rooms.py:7 get | mud/tests/test_core.py:1384 test_rooms_facade | prod |
| 22 | `has_item` | `(name, item, map_data)` | — | mud/aqi/world/rooms.py:16 items | mud/tests/test_core.py:1384 test_rooms_facade | test-only |

## import

- `aqi.world` map  (L2)