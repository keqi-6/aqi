# 目标架构：host

> 设计文档，非实现。每个函数列出签名、作用、调用、被调用。

## `aqi/host/service.py`

唯一心智服务：事件进，动作/回复出。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `MindService.start` | `() -> None` | 注册 providers、重建 surface、开 Unix server | providers.register_all, surface.rebuild, unix.UnixServer.serve | — | fn |
| `MindService.handle` | `(ev: Event) -> Outcome` | 按 kind 路由到 message/tick/notice | service.handle_message, service.handle_notice, service.handle_tick | scheduler.Scheduler.enqueue, unix.UnixServer.serve | fn |
| `MindService.handle_message` | `(ev,session) -> Outcome` | QQ/MUD 入站；ingest→snapshot→view→decide→dispatch | decide.decide, reply.decide_reply, service.commit, service.snapshot, social_event.ingest, turn.run_turn, view.build_view | service.MindService.handle | fn |
| `MindService.handle_tick` | `(ev,session) -> Outcome` | 主动：承诺/冷场/内心；可 silent | commitments.brief, decide.decide, reply.decide_reply, service.commit, service.snapshot, view.build_view | service.MindService.handle | fn |
| `MindService.handle_notice` | `(ev,session) -> Outcome` | 后台/到点提醒；允许 noResponse | decide.decide, reply.decide_reply, service.commit, service.snapshot, view.build_view | service.MindService.handle | fn |
| `MindService.snapshot` | `(session,ev) -> ContextSnapshot` | compose + digest | context.compose | service.MindService.handle_message, service.MindService.handle_notice, service.MindService.handle_tick | fn |
| `MindService.commit` | `(outcome) -> None` | TurnStore/Event 落盘；单事务；压缩历史 | events.append, history.append, history.compact | service.MindService.handle_message, service.MindService.handle_notice, service.MindService.handle_tick | fn |
| `MindService.health` | `() -> dict` | 队列/最后 turn/错误率 | — | — | fn |

## `aqi/host/unix.py`

本机 RPC：/event /snapshot /health。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `UnixServer.serve` | `() -> None` | 单线程 accept；每请求 JSON 一行 | service.handle | service.MindService.start | fn |
| `Client.request` | `(payload,timeout=20) -> dict` | AstrBot/mud_worker 客户端 | — | bridge.AstrBotBridge.on_llm_request, bridge.AstrBotBridge.on_message, mud_worker.cycle | fn |

## `aqi/host/bridge.py`

AstrBot 适配层；只做收发，不拼人格。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `AstrBotBridge.on_message` | `(ev) -> None` | 转 Event 投递 | social_event.from_astrbot, unix.Client.request | — | fn |
| `AstrBotBridge.on_llm_request` | `(ev) -> str | None` | 取 snapshot 渲染；P1 兼容期 | context.render, unix.Client.request | — | fn |
| `AstrBotBridge.on_llm_response` | `(ev,resp) -> None` | 投递/分段/落事件 | reply.deliver | — | fn |
| `AstrBotBridge.prepare` | `(ev) -> dict` | 标签/附件/引用提取 | social_event.from_astrbot | — | fn |

## `aqi/host/scheduler.py`

定时器→事件；不用 sleep 等状态。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `Scheduler.add` | `(name,at,interval,handler) -> None` | 注册定时事件 | — | — | fn |
| `Scheduler.run` | `() -> None` | 阻塞等到最近到期，append tick/wake | clock.mono, events.append | — | fn |
| `Scheduler.enqueue` | `(ev: Event) -> None` | 外部唤醒 | service.handle | — | fn |

## `aqi/host/mud_worker.py`

MUD 循环：lease→tick 事件→服务。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `cycle` | `(steps=1) -> int` | 拿 driver lease，入队 tick，等结果 | events.append, sessions.get, unix.Client.request | — | fn |

## `aqi/host/mcp.py`

对外 MCP：body/memory 只读工具。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `serve` | `() -> None` | stdio JSON-RPC | body.health, memory_api.search | — | fn |
