# 目标架构：body

> 设计文档，非实现。每个函数列出签名、作用、调用、被调用。

## `aqi/body/transport.py`

只负责 MUD TCP/GBK/提示符 framing。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `MudCLI.connect` | `() -> None` | 连接+登录状态机 | — | — | fn |
| `MudCLI.send` | `(cmd: str, timeout: float = 12) -> str` | 发命令，读到提示符；断线抛 TransportDown | errors.TransportDown | body.Body.act | fn |
| `MudCLI.close` | `() -> None` | 关闭连接 | — | — | fn |
| `MudCLI.health` | `() -> dict` | 连接/最后收包/登录阶段 | — | body.Body.health | fn |

## `aqi/body/parse.py`

只做 raw → 字段；不判成败。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `parse_look` | `(raw: str) -> dict` | 房间/描述/出口/物品/NPC | — | body.Body.snapshot | fn |
| `parse_hp` | `(raw: str) -> dict` | 水/食/气血/精力/上限 | — | body.Body.snapshot | fn |
| `parse_inventory` | `(raw: str) -> dict` | 名单+数量 | — | body.Body.snapshot | fn |
| `parse_status` | `(raw: str) -> dict` | 状态文字/受伤/疲倦 | — | — | fn |
| `parse_localmap` | `(raw: str) -> dict` | 游戏画的地图 | — | — | fn |

## `aqi/body/state.py`

观测帧合并与校验；唯一状态形状。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `merge` | `(prev: dict, parsed: dict, now: float) -> dict` | 只回填缺失字段；look 成功时空就是空 | clock.now | body.Body.snapshot, perceive.perceive, turn._commit | fn |
| `validate` | `(st: dict) -> dict` | 类型/范围/未知字段清理 | — | — | fn |

## `aqi/body/body.py`

身体门面：动作、快照、健康。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `Body.act` | `(cmd: str, timeout: float = 12) -> ActResult` | 单命令；flock 保证单驱动 | body.snapshot, transport.send | runner.execute_one | fn |
| `Body.snapshot` | `(full: bool = False) -> dict` | look/hp/i 组合成观测帧；带 observed_at/frame_id | parse.parse_hp, parse.parse_inventory, parse.parse_look, state.merge | body.Body.act, body.Body.observe | fn |
| `Body.observe` | `(full: bool = False) -> tuple[dict,str]` | snapshot + raw | body.snapshot | perceive.perceive, runner.execute_one | fn |
| `Body.health` | `() -> dict` | 连接/最后帧/失败计数 | transport.health | mcp.serve | fn |

## `aqi/body/containers.py`

容器事实（水壶）的唯一解释。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `on_fill` | `(name: str, raw: str) -> None` | 协议回显确认装满 | containers._save | — | fn |
| `on_drink` | `(name: str, raw: str) -> None` | 喝/倒后的余量 | containers._save | — | fn |
| `from_look` | `(raw: str) -> None` | 看容器时更新 | containers._save | — | fn |
| `peek` | `(name: str) -> dict` | 只读余量/等级 | — | — | fn |
| `_save` | `(name: str, level: str) -> None` | runtime.update 单写者 | — | containers.from_look, containers.on_drink, containers.on_fill | fn |
