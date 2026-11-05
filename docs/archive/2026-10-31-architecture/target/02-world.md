# 目标架构：world

> 设计文档，非实现。每个函数列出签名、作用、调用、被调用。

## `aqi/world/map.py`

地图事实：房间/边/动态门；只增不删。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `load` | `() -> dict` | 读 map.json | — | map.bind_room, navigation.find_item, plan._route_version | fn |
| `save` | `(m: dict) -> None` | 原子写 | — | map.commit | fn |
| `commit` | `(updates: list[dict]) -> None` | 回合末一次合并+写，替代每命令写 | map.save | learn.learn_move | fn |
| `sync_exits` | `(m: dict, loc: str, exits: list[str]) -> None` | 用真实回显校正边 | — | learn.learn_move | fn |
| `step_usable` | `(m: dict, loc: str, step: str) -> bool` | 这一步当前是否可走 | — | — | fn |
| `path` | `(m: dict, src: str, dst: str) -> list[str]` | 已知边最短路；未知返回 [] | — | navigation.route | fn |
| `bind_room` | `(st: dict, localmap_raw: str) -> dict` | 同名房绑定 room_key | map.load | perceive.perceive | fn |

## `aqi/world/places.py`

地点证据：水源/食物/床/店；带来源与置信。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `known` | `(kind: str) -> list[dict]` | 某类已知地点 | — | navigation.find_item, navigation.find_npc, places.here | fn |
| `learn` | `(kind: str, room: str, what: str, source: str, conf: float) -> None` | 唯一写入口 | places._save | learn.learn_supply | fn |
| `deny` | `(kind: str, room: str, why: str) -> None` | 反证：这里没有 | places._save | — | fn |
| `here` | `(kind: str, room: str) -> bool` | 当前房是否成立 | places.known | — | fn |
| `_save` | `() -> None` | 原子写 | — | places.deny, places.learn | fn |

## `aqi/world/navigation.py`

从已知地点生成候选路线；不替她决定。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `find_item` | `(name: str) -> list[dict]` | 物品可能在哪 | map.load, places.known | — | fn |
| `find_npc` | `(name: str) -> list[dict]` | NPC 最后出现 | places.known | — | fn |
| `route` | `(target: str) -> list[str]` | 到目标的已知步骤 | map.path | — | fn |
