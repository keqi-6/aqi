# 目标架构：social

> 设计文档，非实现。每个函数列出签名、作用、调用、被调用。

## `aqi/social/event.py`

AstrBot/ NapCat 事件→统一 Event。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `from_astrbot` | `(ev) -> Event` | 标签提取：频道/可见性/点名/引用/图片 | clock.now, ids.event_id | bridge.AstrBotBridge.on_message, bridge.AstrBotBridge.prepare | fn |
| `ingest` | `(ev: Event) -> Event` | append + session 未读 + people.touch | events.append, people.touch, sessions.incr_unread | service.MindService.handle_message | fn |
| `outgoing` | `(text,key,reply_to) -> Event` | 出站事件（带 target/visibility） | events.append | — | fn |

## `aqi/social/surface.py`

会话时间线；从事件重建，不持久化。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `Surface.observe` | `(ev: Event) -> bool` | 只接受带完整标签的事件 | surface._normalize | surface.Surface.rebuild | fn |
| `Surface.screen` | `(key,n=20) -> list[SurfaceMessage]` | 一屏 | — | providers.QQSurfaceProvider.build, social_providers.SurfaceProvider.build | fn |
| `Surface.unread` | `(key) -> int` | 只算入站 | — | providers.QQSurfaceProvider.build, social_providers.SurfaceProvider.build | fn |
| `Surface.mark_read` | `(key,event_id) -> None` | cursor | — | — | fn |
| `Surface.rebuild` | `(events: list[Event]) -> None` | 启动时重放 | surface.observe | service.MindService.start | fn |
| `_normalize` | `(ev) -> SurfaceMessage | None` | 缺 key/visibility 直接拒绝 | — | surface.Surface.observe | fn |

## `aqi/social/providers.py`

QQ 专属上下文 provider。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `SurfaceProvider.build` | `(ctx) -> ContextBlock` | 一屏/未读/群气氛 | surface.screen, surface.unread | — | fn |
| `SurfaceProvider.salience` | `(ctx) -> float` | 被点名 → 1.0 | — | — | fn |
| `PersonProvider.build` | `(ctx) -> ContextBlock` | 对方关系/事实/熟悉度 | people.facts_for, people.get | — | fn |
| `PersonProvider.salience` | `(ctx) -> float` | 私聊/点名 → 0.9 | — | — | fn |
| `GroupProvider.build` | `(ctx) -> ContextBlock` | 群摘要/风格/前情 | summary.get | — | fn |
| `GroupProvider.salience` | `(ctx) -> float` | 群聊 → 0.6 | — | — | fn |
| `SafetyProvider.build` | `(ctx) -> ContextBlock` | 隐私/边界/陌生人 | policy.allow | — | fn |
| `SafetyProvider.salience` | `(ctx) -> float` | 命中 → 1.0 | — | — | fn |

## `aqi/social/reply.py`

QQ 回复计划与投递；沉默是一等结果。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `ReplyPlan` | `dataclass: kind,segments,reply_to,delay_s,confidence` | silent/reply/proactive | — | — | class |
| `decide_reply` | `(session,event,view,snapshot) -> ReplyPlan` | 同一个 mind；QQ surface | decide.decide, policy.allow | service.MindService.handle_message, service.MindService.handle_notice, service.MindService.handle_tick | fn |
| `render` | `(plan) -> list[str]` | 去句号/分段/去空行 | reply._shape | — | fn |
| `deliver` | `(plan,channel) -> DeliveryResult` | policy→route→outbox(幂等)→send→mark | events.append, policy.allow, routing.route | bridge.AstrBotBridge.on_llm_response | fn |
| `_shape` | `(text,group) -> list[str]` | 格式约束，不做语义改写 | — | reply.render | fn |

## `aqi/social/policy.py`

群/私聊限流与活跃度；唯一策略源。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `allow` | `(key,proactive) -> tuple[bool,str]` | 间隔/每分钟/每小时/观察模式 | policy._load | reply.decide_reply, reply.deliver, social_providers.SafetyProvider.build | fn |
| `record` | `(key) -> None` | 记一次发送 | policy._save | — | fn |
| `mark_reply` | `(key) -> None` | 记录回复时间 | policy._save | — | fn |
| `mark_msg` | `(key) -> None` | 记录入站时间 | policy._save | — | fn |
| `_load` | `() -> dict` | runtime.load('qq_policy') | — | policy.allow | fn |
| `_save` | `(d) -> None` | runtime.save | — | policy.mark_msg, policy.mark_reply, policy.record | fn |

## `aqi/social/people.py`

人物卡；QQ 人/MUD NPC 分 namespace。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `get` | `(uid, kind='qq') -> dict` | 带衰减的关系值 | people._load | people.display, people.facts_for, people.top, providers.PeopleProvider.build, social_providers.PersonProvider.build | fn |
| `touch` | `(uid,name,warmth,trust,weight,note,kind) -> dict` | 更新关系 | people._save | social_event.ingest | fn |
| `facts_for` | `(uid,key,include_public=True) -> list[str]` | 按会话作用域取事实 | people.get | social_providers.PersonProvider.build | fn |
| `display` | `(uid) -> str` | 只用昵称 | people.get | — | fn |
| `tier` | `(p) -> str` | 关系层级 | — | — | fn |
| `top` | `(n=2,kind='qq') -> list[dict]` | 按 weight/warmth 取重要的人 | people.get | providers.PeopleProvider.build, selfstate.build_view, view.build_view | fn |
| `_load` | `() -> dict` | runtime.load('people') | — | people.get | fn |
| `_save` | `(d) -> None` | runtime.save | — | people.touch | fn |

## `aqi/social/commitments.py`

承诺：答应的事、到期、兑现证据。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `add` | `(what,to,when,source,meta) -> str` | 去重写入 | commitments._save | — | fn |
| `open` | `() -> list[dict]` | 未完成 | commitments._load | commitments.brief, providers.CommitmentProvider.build, selfstate.build_view, view.build_view | fn |
| `close` | `(cid,why,source) -> None` | 关闭并写事件 | commitments._save, events.append | — | fn |
| `expire` | `(days=7) -> int` | 过期 | commitments._save | — | fn |
| `brief` | `(n=3) -> str` | 给 prompt | commitments.open | service.MindService.handle_tick | fn |
| `_load` | `() -> list[dict]` | runtime.load('commitments') | — | commitments.open | fn |
| `_save` | `(items) -> None` | runtime.save | — | commitments.add, commitments.close, commitments.expire | fn |

## `aqi/social/summary.py`

按会话的小结；写路径只由 record 触发。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `add` | `(key,uid,name,text) -> None` | 追加 buffer；够 10 条起后台总结 | summary._load, summary._save, summary._summarize | — | fn |
| `get` | `(key,uid='') -> str` | 读摘要 | summary._load | social_providers.GroupProvider.build | fn |
| `_summarize` | `(key,lines) -> str` | LLM 压成两句；失败保留旧摘要 | summary._save | summary.add | fn |
| `_load` | `() -> dict` | runtime.load('chat_summary') | — | summary.add, summary.get | fn |
| `_save` | `(d) -> None` | runtime.save | — | summary._summarize, summary.add | fn |
