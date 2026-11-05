# 目标架构：mind

> 设计文档，非实现。每个函数列出签名、作用、调用、被调用。

## `aqi/mind/view.py`

当下视图：身体/需求/情绪/关系/承诺/注意力/记忆/任务。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `MindView` | `dataclass: surface,body,place,inventory,needs,affect,people,commitments,workspace,memory,quest,recent,time` | 一次决策的只读视图 | — | — | class |
| `build_view` | `(session,event,world,state) -> MindView` | 纯读；缺失项给空并记 degraded | affect.current, commitments.open, memory_tools.build_index, needs.assess, people.top, recall.recall, selfstate.body_view, workspace.broadcast | service.MindService.handle_message, service.MindService.handle_notice, service.MindService.handle_tick | fn |
| `salience` | `(view,event) -> dict[str,float]` | 给 context provider 共用 | — | — | fn |
| `render` | `(view,surface) -> dict` | 按 surface 过滤私聊/群/MUD | — | prompt.render_view | fn |

## `aqi/mind/prompt.py`

唯一人格提示与决策 schema；QQ/MUD 共用。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `system_prompt` | `(surface) -> str` | 人格核心 + surface 格式，不含临时状态 | — | decide.decide | fn |
| `decision_schema` | `() -> dict` | JSON Schema: think/action/cmds/text/dest/confidence | — | — | fn |
| `render_context` | `(snapshot) -> str` | 只渲染正文块 | — | decide.decide | fn |
| `render_view` | `(view) -> str` | 稳定键序 | view.render | decide.decide | fn |

## `aqi/mind/decide.py`

一次模型调用 + 解析/修复/校验；不执行。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `Decision` | `dataclass: think,action,cmds,text,dest,confidence` | 模型决定 | — | — | class |
| `decide` | `(session,event,view,snapshot,client) -> Decision` | system=prompt，user=view+context | decide.fallback, decide.parse, decide.repair, prompt.render_context, prompt.render_view, prompt.system_prompt | reply.decide_reply, service.MindService.handle_message, service.MindService.handle_notice, service.MindService.handle_tick | fn |
| `parse` | `(raw: str) -> Decision` | 取第一个完整 JSON；字段校验 | decide.validate | decide.decide, decide.repair | fn |
| `repair` | `(raw,err,client) -> Decision` | 只修一次 | decide.parse | decide.decide | fn |
| `fallback` | `(err) -> Decision` | idle + 记 outcome | events.append | decide.decide | fn |
| `validate` | `(d, caps) -> list[str]` | 命令/目的地/长度校验 | — | decide.parse | fn |

## `aqi/mind/providers.py`

上下文 provider 集合；每个只产一个块。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `BodyProvider.build` | `(ctx) -> ContextBlock` | 位置/水食/背包/新鲜度 | selfstate.body_view | — | fn |
| `BodyProvider.salience` | `(ctx) -> float` | 濒死/饥渴 >0.8 → 1.0 | — | — | fn |
| `NeedsProvider.build` | `(ctx) -> ContextBlock` | drives + needs 层级 | needs.assess | — | fn |
| `NeedsProvider.salience` | `(ctx) -> float` | 主导缺口 | — | — | fn |
| `AffectProvider.build` | `(ctx) -> ContextBlock` | 情绪 tone | affect.current, affect.tone | — | fn |
| `AffectProvider.salience` | `(ctx) -> float` | 强情绪 >0.45 | — | — | fn |
| `PeopleProvider.build` | `(ctx) -> ContextBlock` | 当前对话者 + top 关系 | people.get, people.top | — | fn |
| `PeopleProvider.salience` | `(ctx) -> float` | 正在对话 → 0.9 | — | — | fn |
| `CommitmentProvider.build` | `(ctx) -> ContextBlock` | 未完成承诺 | commitments.open | — | fn |
| `CommitmentProvider.salience` | `(ctx) -> float` | 到期/被提及 → 1.0 | — | — | fn |
| `MemoryProvider.build` | `(ctx) -> ContextBlock` | 索引 + hot + recall | memory_tools.render_index, recall.context_pack | — | fn |
| `MemoryProvider.salience` | `(ctx) -> float` | 被问及/任务相关 | — | — | fn |
| `QuestProvider.build` | `(ctx) -> ContextBlock` | jq/objective | — | — | fn |
| `QuestProvider.salience` | `(ctx) -> float` | 有任务 → 0.8 | — | — | fn |
| `RecentProvider.build` | `(ctx) -> ContextBlock` | 最近逐命令结果 | history.read | — | fn |
| `RecentProvider.salience` | `(ctx) -> float` | 上一步失败/未知 → 0.9 | — | — | fn |
| `SafetyProvider.build` | `(ctx) -> ContextBlock` | 隐私/风控提示 | — | — | fn |
| `SafetyProvider.salience` | `(ctx) -> float` | 命中 → 1.0（必保） | — | — | fn |
| `QQSurfaceProvider.build` | `(ctx) -> ContextBlock` | 一屏/未读/群气氛 | surface.screen, surface.unread | — | fn |
| `QQSurfaceProvider.salience` | `(ctx) -> float` | 被点名 → 1.0 | — | — | fn |
| `register_all` | `(reg: ContextRegistry) -> None` | 按 channel 注册全部 | context.ContextRegistry.register | service.MindService.start | fn |

## `aqi/mind/selfstate.py`

身体/场景新鲜度的唯一投影；不持久化。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `body_view` | `(world,state,now) -> BodyView` | available/fresh/stale/unavailable 三态 | clock.now | providers.BodyProvider.build, selfstate.build_view, view.build_view | fn |
| `build_view` | `(world,state,group,surface) -> SelfView` | 只读模型：身体/社交/承诺/情绪 | affect.tone, commitments.open, people.top, selfstate.body_view | selfstate.brief, selfstate.now | fn |
| `brief` | `(surface,group) -> str` | 给 prompt/插件的短简报 | selfstate.build_view | — | fn |
| `now` | `() -> dict` | 当前投影快照（内存） | selfstate.build_view | — | fn |

## `aqi/mind/workspace.py`

多通道注意力；只存 items，broadcast 每次算。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `offer` | `(channel,text,score,source,ttl) -> Item` | 投递到某通道，不抢别通道 | workspace._load, workspace._prune, workspace._save | — | fn |
| `focus` | `(channel) -> Item` | 当前焦点 | workspace._load, workspace._prune | workspace.brief | fn |
| `broadcast` | `() -> list[Item]` | 各通道焦点按分数排序 | workspace._load, workspace._prune | view.build_view, workspace.brief | fn |
| `tick` | `(state,world) -> dict` | 本周期重算 MUD 焦点 | workspace._candidates, workspace._save | — | fn |
| `release` | `(channel) -> None` | 清焦点 | workspace._save | — | fn |
| `brief` | `(channel=None) -> str` | 给 prompt 的一句话 | workspace.broadcast, workspace.focus | — | fn |
| `_candidates` | `(state,world) -> list[Item]` | 从 attention/plan/info 生成候选 | intentions.current | workspace.tick | fn |
| `_prune` | `(ch,now) -> dict` | TTL/重复抑制 | — | workspace.broadcast, workspace.focus, workspace.offer | fn |
| `_load` | `() -> dict` | runtime.load('workspace') | — | workspace.broadcast, workspace.focus, workspace.offer | fn |
| `_save` | `(d) -> None` | runtime.save | — | workspace.offer, workspace.release, workspace.tick | fn |

## `aqi/mind/drives.py`

内在需求曲线；只描述感受，不下命令。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `compute` | `(state,world,now) -> dict` | 口渴/饥饿/疲惫/好奇/关系/自主/胜任/困 | clock.now, drives._logistic | needs.assess | fn |
| `_logistic` | `(x,mid,k=0.12) -> float` | S 曲线 | — | drives.compute | fn |

## `aqi/mind/needs.py`

需求层级与满足度；影响效用但不强制。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `assess` | `(world,state) -> dict` | 马斯洛层级/主导层/权重 | drives.compute | needs.weight_for, providers.NeedsProvider.build, refresh.refresh, utility.score, view.build_view | fn |
| `satisfy` | `(key,amount=0.6) -> dict` | 边际效用衰减 | needs._load, needs._save | — | fn |
| `weight_for` | `(cons,world,state) -> dict` | 给效用项乘层级权重 | needs.assess | utility.score | fn |
| `_load` | `() -> dict` | runtime.load('satiety') | — | needs.satisfy | fn |
| `_save` | `(d) -> None` | runtime.save | — | needs.satisfy | fn |

## `aqi/mind/affect.py`

基本情绪；半衰期衰减。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `current` | `() -> dict` | 当前六种情绪+valence/arousal | affect._decay | affect.dominant, affect.feel, providers.AffectProvider.build, view.build_view | fn |
| `feel` | `(system,delta,why='') -> dict` | 给某种情绪冲量 | affect._save, affect.current | learn.learn_appraisal | fn |
| `dominant` | `() -> tuple[str,float]` | 最强情绪 | affect.current | affect.tone | fn |
| `tone` | `() -> str` | 语气描述 | affect.dominant | providers.AffectProvider.build, selfstate.build_view | fn |
| `_decay` | `(v,age,halflife) -> float` | 指数衰减 | — | affect.current | fn |
| `_save` | `(d) -> None` | runtime.save | — | affect.feel | fn |

## `aqi/mind/intentions.py`

跨轮意图；store ns=intentions 唯一真相。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `add` | `(goal,why,next_step,ttl,source,kind) -> str` | 去重后写入 | intentions._upsert, memory_api.write | — | fn |
| `current` | `() -> dict | None` | 当前最该推进的意图 | intentions._rows | workspace._candidates | fn |
| `touch` | `(iid,note,progress,next_step) -> None` | 推进记录 | intentions._upsert | — | fn |
| `complete` | `(iid,note='') -> None` | 完成并写事件 | events.append, intentions._upsert | — | fn |
| `fail` | `(iid,reason,kind) -> None` | 失败归因 | intentions._upsert | — | fn |
| `prune` | `(keep=5) -> int` | 过期/低价值清理 | intentions._rows | — | fn |
| `_rows` | `(include=('active',)) -> list[dict]` | 读 store | memory_api._conn | intentions.current, intentions.prune | fn |
| `_upsert` | `(it) -> None` | 单条写 | memory_api.write | intentions.add, intentions.complete, intentions.fail, intentions.touch | fn |

## `aqi/mind/plan.py`

已承诺路线的执行；只在路线已知时建立。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `set` | `(world,steps,goal,need,target,origin,source='mind') -> dict` | 建立计划 | plan._route_version | — | fn |
| `valid` | `(world,location) -> bool` | origin 是否还成立 | — | — | fn |
| `active` | `(world) -> bool` | 有未执行步骤 | — | turn.run_turn | fn |
| `next` | `(world) -> str | None` | 下一步 | — | turn.run_turn | fn |
| `advance` | `(world,location) -> None` | 推进/清空 | — | — | fn |
| `clear` | `(world) -> None` | 留墓碑防合并复活 | — | — | fn |
| `_route_version` | `() -> str` | 地图边版本 | map.load | plan.set | fn |

## `aqi/mind/behavior.py`

成功序列→通用步骤；失败不编译。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `record` | `(goal,steps,ok,state,world) -> None` | 成功且可复现才写配方 | memory_api.write | learn.learn_action | fn |
| `lookup` | `(goal,state,world) -> list[str]` | 查前置条件匹配的步骤 | memory_api.search | — | fn |

## `aqi/mind/recipes.py`

recipe/decision 语义；沉默是一等结果。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `Recipe` | `dataclass: id,name,description,instructions,decision,keywords,source,enabled,approved,background` | 一条做法 | — | — | class |
| `usable` | `(recipes) -> list[Recipe]` | enabled && approved | — | — | fn |
| `match` | `(recipes,text) -> list[Recipe]` | 关键词只作提示，不单独决定 | — | — | fn |
| `judge` | `(decision,answer_id) -> tuple[option,action] | str` | 答案 id→动作；非法返回可自纠文本 | — | — | fn |

## `aqi/mind/utility.py`

只在有多个候选时打分；不替代 mind。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `candidates` | `(state,world,view) -> list[Candidate]` | 原始可得→候选（不硬编码路线） | — | — | fn |
| `score` | `(c,state,world) -> float` | 需求/习惯/距离/风险加权 | needs.assess, needs.weight_for | utility.rank | fn |
| `rank` | `(cands,state,world,k=6) -> list[Candidate]` | 排序但不执行 | utility.score | — | fn |
