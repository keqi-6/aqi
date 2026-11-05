# 目标架构：game

> 设计文档，非实现。每个函数列出签名、作用、调用、被调用。

## `aqi/game/perceive.py`

观测→状态；不写记忆。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `perceive` | `(session,body) -> Perception` | observe + 回填 + 房间绑定 | body.observe, map.bind_room, state.merge | — | fn |

## `aqi/game/turn.py`

一回合：计划优先，否则 Decision；执行+判定+学习。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `TurnContext` | `dataclass: session,event,state_before,world,decision` | 回合入参 | — | — | class |
| `TurnResult` | `dataclass: actions,state_after,known_failures,known_successes,unknown,location,raw,errors,dropped` | 回合结果 | — | — | class |
| `run_turn` | `(ctx: TurnContext) -> TurnResult` | 选命令→执行→判定→学习→提交 | learn.learn_turn, plan.active, plan.next, result.judge, runner.execute, turn._commit | service.MindService.handle_message | fn |
| `run_plan` | `(plan,st,world) -> list[ActionResult]` | 按已承诺步骤走 | runner.execute | — | fn |
| `_commit` | `(world,patch) -> None` | 按 key 补丁 + journal；失败不整文件覆盖 | state.merge | turn.run_turn | fn |
| `should_continue` | `(r: TurnResult) -> bool` | 有未知/失败/位置变化时的继续规则 | — | — | fn |

## `aqi/game/runner.py`

逐命令执行；只发命令、收 raw、观察。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `execute` | `(cmds,st,world) -> list[ActionResult]` | 每条：send→observe→judge；收集 dropped | runner.execute_one | turn.run_plan, turn.run_turn | fn |
| `execute_one` | `(cmd,st,world) -> ActionResult` | 单条执行；full 观测只给 get/eat/drink/fill | body.act, body.observe, result.judge | runner.execute | fn |

## `aqi/game/result.py`

动作三态判定；协议回显只做格式证据。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `ActionResult` | `dataclass: cmd,ok,known,error,changes,raw,loc,frame_id` | 单命令结果 | — | — | class |
| `judge` | `(cmd,before,after,raw) -> ActionResult` | 成功/明确失败/未知；unknown 不写学习 | result._changed, result._error_of | runner.execute_one, turn.run_turn | fn |
| `status_word` | `(r) -> str` | 成功/没成/结果未知 | — | — | fn |
| `_changed` | `(before,after) -> dict` | 可观测 delta | — | result.judge | fn |
| `_error_of` | `(raw) -> str` | 协议固定失败短语 | — | result.judge | fn |

## `aqi/game/learn.py`

回合学习；只在 known+ok 时写。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `learn_turn` | `(result: TurnResult) -> LearnReport` | 单事务分发；失败收集不吞 | learn.learn_action, learn.learn_appraisal, learn.learn_move, learn.learn_supply | turn.run_turn | fn |
| `learn_action` | `(r: ActionResult, world) -> list[Write]` | 技能/效果/教训 | behavior.record, memory_api.write | learn.learn_turn | fn |
| `learn_appraisal` | `(results,turn_ok,progress) -> None` | 情绪冲量 | affect.feel | learn.learn_turn | fn |
| `learn_supply` | `(world,st,before,cmds,results) -> list[Write]` | 水/食物/容器事实 | memory_api.write, places.learn | learn.learn_turn | fn |
| `learn_move` | `(world,st,before,cmds) -> list[Write]` | 地图边/房间 | map.commit, map.sync_exits | learn.learn_turn | fn |

## `aqi/game/refresh.py`

决策前刷新；只读感知+显式写 world 事实。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `refresh` | `(world,state,now) -> RefreshResult` | needs/stock/quest/social；不隐式调 LLM | needs.assess, refresh.refresh_quest, refresh.refresh_social | — | fn |
| `refresh_quest` | `(world,state) -> dict` | jq 缓存/任务事实 | — | refresh.refresh | fn |
| `refresh_social` | `(world) -> list[Event]` | QQ 事件注意力 top-k | events.last | refresh.refresh | fn |
