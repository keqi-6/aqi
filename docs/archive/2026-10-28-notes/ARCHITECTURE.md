# 阿栖工程架构（CLI 适配版）

## 现状盘点

- 105 个 Python 模块，约 8292 行（不含 AstrBot 插件）
- 入口：`brain.py`（1152 行）、`daemon.sh`、`inner_tick.py`、QQ 插件
- 核心决策集中在 `brain.py`：
  - `_refresh` 180 行
  - `_decide` 383 行
  - `_record` 353 行
- 传输：`Body` 通过 `MudCLI` 长连接发命令、读提示符
- 真相源：`world.json`、`store.db`、`bus.jsonl`、`selfstate.json`、`map.json`
- 主要分层问题：
  1. `core/worlds.py` 反向依赖 `mind/understand.py`
  2. `Body` 同时管传输、解析、状态、容器
  3. `_decide` 同时管感知刷新、生存、计划、候选、LLM、执行
  4. 成功判定、地图学习、容器状态散落在 `_record`
  5. 大量 `except Exception: pass`

## 目标分层

```
aqi/
  core/        基础设施：路径、runtime、store、数值
  transport/   MUD CLI：连接、登录、发送、提示符、原始字节
  body/        身体门面：感知、解析、状态、容器
  world/       事实模型：房间、出口、NPC、物品、已知地点
  mind/        决策：需求、效用、计划、意图、判断
  memory/      记忆：事件、事实、技能、教训、合并
  social/      QQ 社交：人格、关系、群聊
  game/        游戏循环：观察、决策、执行、结果
plugins/       游戏侧 AstrBot 插件
```

依赖方向：`core <- transport <- body <- game <- mind/memory/social`
禁止 `core` 反向 import `mind`。

## CLI 边界

`MudCLI` 必须只负责：

- TCP 连接、GBK/UTF-8 增量解码
- 登录状态机（GBK → UTF-8 → 名字 → 密码 → MXP 回车）
- `send(cmd) -> raw`
- 提示符 framing
- 断线/超时错误

不负责：

- 解析房间/HP/背包
- 决定动作
- 记忆、地图、容器
- 任何游戏规则

`Body` 只做门面：

```python
raw = transport.send("look")
parsed = parse.look(raw)
state = state.merge(parsed)
```

## 重构顺序

### P0 基线
- 测试基线 153/153
- 真实 CLI 登录、look/hp/i
- 保留 `AQI_MUD_CLI=0` 回退

### P1 传输/身体边界
- `transport/mud.py` 独立
- `body/cli.py` 兼容 re-export
- 去掉 `Body` 重复 import
- 加假 socket 测试

### P2 动作契约
```python
ActionResult(
  cmd, raw, ok, error,
  before, after, changes,
  world="mud",
)
```
- 成功不再靠回显
- 失败写 belief/blocked/lessons
- plan 每步验证

### P3 拆 brain
- `game/observe.py`：observe / refresh
- `game/decide.py`：候选/效用/LLM
- `game/execute.py`：发送/结果
- `game/record.py`：学习/记账
- `brain.py` 只保留循环入口

### P4 事实模型
- `world/room.py`、`world/map.py`、`world/belief.py`
- 房间、出口、NPC、物品、已知地点统一
- 删除重复的 `place_learned/map/world` 读写

### P5 插件/服务
- 游戏侧插件只依赖 `aqi.game` 公共 API
- QQ 插件只依赖 `aqi.social`
- 服务脚本只做进程管理

## 非目标

- 不整体改 Rust
- 不在重构同时重写行为策略
- 不保留无法解释的兼容层；兼容层必须标 TODO 和移除条件

## 进度

- [x] P0 基线：153/154 测试、真实 CLI 登录
- [x] P1 传输：`aqi/transport/mud.py` 独立；`aqi/body/cli.py` 兼容层
- [x] P2 动作契约：`aqi/game/result.py` 的 `ActionResult/judge`
- [x] P3a 观察：`aqi/game/observer.py`，`brain.observe` 只做兼容入口
- [x] P3b-1 执行/命令：`game/execution.py`、`game/commands.py`
- [x] P3b-2 学习：`game/learning.py`（补水/食物/移动）
- [x] P3b-3 `_record` 返回真实 ok，main 不再打印旧值
- [x] P3b-4 动作效应/教训/意图进展：`game/learning.learn_action_effects`
- [x] P3b-5 语义裁判移出 core：`mind/worldguard.py`
- [ ] P3b-6 `_decide` 候选/计划拆分
- [x] P3b-6 进度/事件：`game/progress.py`、`game/events.py`
- [x] `_record` 从 353 行降到 181 行
- [x] P3c-1 执行：`game/action_runner.py`；`_decide` 347→261 行
- [x] P3c-2 前置反射：`game/reflexes.py`（follow/guidance/survival/plan）
- [x] `_decide` 347→162 行
- [x] P3c-3 `_refresh` 拆为 `game/refresh.py`（context/quest/social），180→23 行
- [x] P3d-1 决策上下文：`game/context.py`
- [x] P3d-2 习惯/整备：`game/habits_runner.py`
- [x] `_decide` 162→92 行
- [x] P3d-3 一回合：`game/turn.py`
- [x] P3d-4 上下文学习：`game/context_learning.py`
- [x] `_decide` 43 行，`_record` 80 行
- [x] P4-1 地点单一模型：`aqi/world/places.py`；place_learned 唯一入口
- [x] P4-2 地图核心：`aqi/world/map.py`；`mind/worldmap` 仅语义/兼容
- [x] P4-3 删除 world.rooms 死副本；地图插件依赖 world.map
- [x] P4-3 地图读取统一走 world.map
- [x] P4-4 房间只读 facade；belief 依赖 world.map
- [ ] P4-5 信念/来源完全分离
- [x] P5-1 插件契约文档
- [ ] P4 事实模型统一
- [ ] P5 插件/服务边界


## 验收（20轮）

- `brain.py`: 1152 → 337 行
- 新分层：`transport / body / world / game / mind / memory / social`
- 真实 CLI：登录、look、hp、i、eat、地图插件均通过
- 测试：164/164
- 未完成：belief 事实/置信彻底分离、服务生命周期长期验证、P2 游戏进度
