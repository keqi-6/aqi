# 目标架构：kernel

> 设计文档，非实现。每个函数列出签名、作用、调用、被调用。

## `aqi/kernel/clock.py`

唯一时间源；测试可注入假时钟。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `now` | `() -> float` | wall clock 秒；所有事件/记忆时间戳都从这里来 | — | clock.day_key, clock.local, drives.compute, events.EventLog.append, selfstate.body_view, sessions.SessionStore.save, social_event.from_astrbot, state.merge | fn |
| `mono` | `() -> float` | 单调时钟；只用于超时/延迟 | — | scheduler.Scheduler.run | fn |
| `local` | `() -> datetime` | Asia/Shanghai 本地时间 | clock.now | — | fn |
| `day_key` | `(ts: float = 0) -> str` | 按本地日切分日志/反思 | clock.now | events.EventLog.rotate | fn |

## `aqi/kernel/ids.py`

ID 生成；禁止各模块自己拼 uuid。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `event_id` | `() -> str` | 事件 id（ev_ 前缀） | — | events.EventLog.append, social_event.from_astrbot | fn |
| `turn_id` | `(session_key: str, seq: int) -> str` | 会话内稳定轮次 id | — | — | fn |
| `message_id` | `() -> str` | QQ/MUD 消息 id | — | — | fn |

## `aqi/kernel/errors.py`

显式错误类型；不再用 Exception 吞。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `AqiError` | `(code: str, detail: str = '')` | 基类：code 可被 health/日志聚合 | — | context.ContextRegistry.register, errors.PolicyRejected, errors.ProviderError, errors.StaleGeneration, errors.TransportDown | class |
| `TransportDown` | `(detail: str = '')` | MUD/NapCat 不可用 | errors.AqiError | transport.MudCLI.send | class |
| `StaleGeneration` | `(key: str)` | 会话 generation 已变，丢弃旧任务 | errors.AqiError | — | class |
| `PolicyRejected` | `(reason: str)` | 路由/限流/隐私拒绝 | errors.AqiError | memory_api._validate | class |
| `ProviderError` | `(detail: str = '')` | LLM/上下文 provider 失败 | errors.AqiError | — | class |

## `aqi/kernel/events.py`

唯一事件日志；append-only、可重放、可订阅。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `Event` | `dataclass(frozen): id,ts,source,kind,channel,visibility,conversation_key,actor_id,actor_name,text,addressed,refs,payload,confidence` | 所有世界事件的统一记录 | — | — | class |
| `EventLog.append` | `(ev: Event) -> Event` | 补 id/ts，flock 追加，通知订阅者；失败抛 AqiError | clock.now, events._notify, events._write, ids.event_id | commitments.close, context._provider_errors, decide.fallback, intentions.complete, mud_worker.cycle, reply.deliver, scheduler.Scheduler.run, service.MindService.commit, social_event.ingest, social_event.outgoing | fn |
| `EventLog.read` | `(after_id=None, since=None, channel=None, kinds=None, limit=200) -> list[Event]` | 按频道/类型读；热路径走 tail 缓存 | events._filter, events._load_tail | events.EventLog.health, events.EventLog.last | fn |
| `EventLog.last` | `(channel: str, kind: str, n: int = 1) -> list[Event]` | 某频道最近事件 | events.read | refresh.refresh_social | fn |
| `EventLog.follow` | `(cb: Callable[[Event], None]) -> Subscription` | Unix datagram 订阅；阻塞等待，不轮询 | events._notify | — | fn |
| `EventLog.rotate` | `(day: str) -> None` | 按日切文件；旧文件只读 | clock.day_key | — | fn |
| `EventLog.health` | `() -> dict` | 行数/最后 ts/坏行数 | events.read | — | fn |
| `EventLog._write` | `(ev: Event) -> None` | JSONL 追加 + fsync 策略（批量 flush） | — | events.EventLog.append | fn |
| `EventLog._notify` | `(ev: Event) -> None` | 向 /tmp/aqi_events.sock 发 datagram；失败不阻断主流程 | — | events.EventLog.append, events.EventLog.follow | fn |
| `EventLog._load_tail` | `(after_id: str | None, limit: int) -> list[Event]` | 冷启动反向扫描，建立 offset 缓存 | — | events.EventLog.read | fn |
| `EventLog._filter` | `(evs, channel, kinds) -> list[Event]` | 可见性/频道/类型过滤 | — | events.EventLog.read | fn |
| `Event.from_row` | `(row: dict) -> Event` | 兼容旧 bus.jsonl | — | — | fn |
| `Event.to_row` | `() -> dict` | 落盘格式 | — | — | fn |

## `aqi/kernel/sessions.py`

每个会话的 generation/未读/draft/焦点；唯一会话真相。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `SessionState` | `dataclass: key,generation,last_event_id,last_read_id,unread,draft,focus_event_id,pending_reply_to,updated_at` | 单个会话状态 | — | — | class |
| `SessionStore.get` | `(key: str) -> SessionState` | 不存在则建默认；返回副本 | sessions._conn | mud_worker.cycle, sessions.SessionStore.mark_read, sessions.SessionStore.reset, sessions.SessionStore.set_draft | fn |
| `SessionStore.save` | `(st: SessionState) -> None` | UPSERT，updated_at 由 clock 填 | clock.now, sessions._conn | sessions.SessionStore.mark_read, sessions.SessionStore.reset, sessions.SessionStore.set_draft | fn |
| `SessionStore.reset` | `(key: str) -> SessionState` | generation+1；清未读/draft/pending | sessions.get, sessions.save | — | fn |
| `SessionStore.mark_read` | `(key: str, event_id: str) -> None` | 只前进不后退 | sessions.get, sessions.save | — | fn |
| `SessionStore.incr_unread` | `(key: str, n: int = 1) -> None` | 原子自增 | sessions._conn | social_event.ingest | fn |
| `SessionStore.set_draft` | `(key: str, text: str) -> None` | 只允许当前 generation 写 | sessions.get, sessions.save | — | fn |
| `SessionStore.list_active` | `(within_s: float) -> list[SessionState]` | 调度器挑活跃会话 | sessions._conn | — | fn |
| `SessionStore._conn` | `() -> sqlite3.Connection` | WAL 连接；唯一 schema 入口 | — | sessions.SessionStore.get, sessions.SessionStore.incr_unread, sessions.SessionStore.list_active, sessions.SessionStore.save | fn |

## `aqi/kernel/context.py`

上下文 provider 注册、分桶、预算裁剪；QQ/MUD 共用。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `ContextBlock` | `dataclass: source,text,visibility,strategy,priority,salience,ttl_s,observed_at,refs,payload` | 一个上下文块 | — | — | class |
| `BuildContext` | `dataclass: session,event,now,world,memory,services` | provider 构建入参 | — | — | class |
| `Provider` | `Protocol: key,channels,build(ctx),salience(ctx)` | 上下文提供者契约 | — | — | class |
| `ContextRegistry.register` | `(p: Provider) -> None` | key 冲突直接抛 | errors.AqiError | providers.register_all | fn |
| `ContextRegistry.compose` | `(session,event,budget_chars=4000) -> ContextSnapshot` | 跑 provider→过滤→去重→排序→裁剪→render | context._collect, context._dedupe, context._filter, context._trim, context.digest, context.render | service.MindService.snapshot | fn |
| `ContextRegistry._collect` | `(session,event) -> list[ContextBlock]` | 逐个 provider.build；异常进 errors 不吞 | context._provider_errors | context.ContextRegistry.compose | fn |
| `ContextRegistry._filter` | `(blocks,session) -> list[ContextBlock]` | private 只允许 qq:private；TTL 过期丢弃 | — | context.ContextRegistry.compose | fn |
| `ContextRegistry._dedupe` | `(blocks) -> list[ContextBlock]` | 同 (source,归一化 text) 保 salience 高者 | — | context.ContextRegistry.compose | fn |
| `ContextRegistry._trim` | `(blocks,budget) -> tuple[list,list]` | 必保 body/safety；其余按 salience 丢 | context._estimate | context.ContextRegistry.compose | fn |
| `ContextRegistry.render` | `(snapshot) -> str` | 稳定顺序 `[source] text` | — | bridge.AstrBotBridge.on_llm_request, context.ContextRegistry.compose | fn |
| `ContextRegistry.digest` | `(snapshot) -> str` | sha1，用于 shadow 对比 | — | context.ContextRegistry.compose | fn |
| `_estimate` | `(text: str) -> int` | 字符→token 估算 | — | context.ContextRegistry._trim | fn |
| `_provider_errors` | `(errors) -> None` | 写 Event(kind=outcome) + health | events.append | context.ContextRegistry._collect | fn |

## `aqi/kernel/history.py`

会话对话/动作轮次；替代 AstrBot 历史与 world.log。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `Turn` | `dataclass: id,session_key,role,content,tool_calls,status,refs,created` | 一轮消息或动作 | — | — | class |
| `TurnStore.append` | `(t: Turn) -> Turn` | 幂等写入；重复 id 不追加 | history._conn | history.TurnStore.compact, service.MindService.commit | fn |
| `TurnStore.read` | `(session_key: str, n: int = 30) -> list[Turn]` | 按时间正序 | history._conn | history.TurnStore.compact, providers.RecentProvider.build | fn |
| `TurnStore.compact` | `(session_key: str, keep: int = 20) -> None` | 老轮次压成 summary，保留最近 keep 对 | history.append, history.read | service.MindService.commit | fn |
| `_conn` | `() -> sqlite3.Connection` | turns 表 schema | — | history.TurnStore.append, history.TurnStore.read | fn |

## `aqi/kernel/routing.py`

出站目标/可见性校验；不做内容改写。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `Envelope` | `dataclass: target,kind,text,responds_to,visibility,confidence` | 一条出站意图 | — | — | class |
| `validate` | `(env: Envelope) -> list[str]` | 结构/隐私约束；空列表=可路由 | — | routing.route | fn |
| `route` | `(env: Envelope, current: str, private_refs=()) -> RouteResult` | target 必须等于当前频道；失败明确 drop | routing.validate | reply.deliver | fn |
