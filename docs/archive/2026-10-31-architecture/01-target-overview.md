# 阿栖目标架构（设计文档，2026-10-31）

> 设计依据：[`03-硬需求总纲领`](03-硬需求总纲领.md)、`01/02` 规则、以及当前架构审计（[`00-current-overview`](00-current-overview.md)）。
> 本文是应然设计；逐文件逐函数表见 [`target/INDEX.md`](target/INDEX.md)。**未修改任何项目代码。**

## 0. 语言决策：保留 Python，不换语言

结论：**继续用 Python 3.12，但按“强约束子集”写。**

理由：

1. **AstrBot 插件宿主只加载 Python**（`plugins/astrbot_plugin_persona_live/main.py` 由 AstrBot 进程 import）。换语言也必须在 Python 侧留一层适配，收益被抵消。
2. **MUD 传输/GBK 解析/SQLite/LLM JSON** 在 Python 生态里都是成熟路径；Rust/Go 不会减少这些工作量，反而增加 FFI/Unix socket/部署复杂度。
3. **现有 23,586 行生产代码**里，身体解析、地图、记忆检索、MUD 协议是可用资产；重写语言等于把它们全部重做，不符合“减少工作量”。
4. **“脏”的根因是架构，不是语法**：全局可变 dict、读路径写状态、静默 except、平行实现、动态 import。换语言后这些模式仍会复现。

约束（写进 CI，不靠自觉）：

- `from __future__ import annotations`；数据类用 `@dataclass(frozen=True, slots=True)`；
- 端口用 `typing.Protocol`；依赖显式注入（`Deps` dataclass），禁止模块级可变单例；
- 禁止裸 `except`；预期失败返回 `Result`/`Outcome`，非预期抛 `AqiError` 子类；
- 禁止 `importlib` 动态加载与字符串拼模块名；插件注册表显式列出；
- 分层用 `import-linter` 契约；`ruff` + `mypy`（至少新代码 strict）+ `pytest` 作为提交门禁；
- 每个进程只有一个写者；跨进程只通过 Unix socket/JSONL/SQLite WAL。

如果未来出现真实性能瓶颈（例如逐帧解析/语音流），只把 `aqi/body` 抽成 Rust/Go daemon，协议不变；不重写心智层。

## 1. 目标与非目标

**目标**（从 03 推出）：

- 同一个她：QQ 群/私聊/MUD 共用同一 persona、记忆、注意力，不同 session；
- 在场：事件驱动、持续工作记忆、未读/draft/pending 不丢；
- 像人：可沉默、可拒绝、可改主意、可发呆；不每条必回；
- 经历改变她：记忆可召回、可修正、可遗忘；人设随证据缓慢变化；
- 干净：单一真相源、单一写者、单一生成入口、无死代码/平行实现。

**非目标**：

- 不追求“功能更多”；不把 03 拆成打分表；
- 不保留 aqi2 的“重建身体”实验、utility 效用仲裁、第二套 QQ Surface；
- 不为兼容旧测试保留死接口；旧数据可迁移，旧代码不背。

## 2. 十条架构原则

1. **事件是唯一入口**：QQ/MUD/内心/定时都变成 `Event`，先 append 再处理。
2. **会话是唯一状态边界**：`SessionState` 管 generation/未读/draft/焦点；跨会话只共享 persona/记忆/注意力。
3. **上下文是 provider 的组合**：每个 provider 只产一个 `ContextBlock`；不允许多个函数往同一个 list 里 `append`。
4. **一次决策一次模型调用**：system=人格+记忆索引+格式；user=当前事件+上下文快照；历史压缩后进 turn。
5. **沉默是一等结果**：`Decision.action="silent"` / `ReplyPlan.kind="silent"`；不回复不是异常。
6. **记忆有索引也有工具**：索引常驻 prompt；read/write/forget 由她按需调用；写入有 provenance/visibility。
7. **派生态不落盘**：候选、注意力 broadcast、上下文块、简报、索引缓存都可重算；只落事实与经历。
8. **读路径无副作用**：render/build/snapshot 不写文件、不起线程、不调 LLM；写入只发生在 `ingest/commit/learn`。
9. **失败显式**：传输断、结果未知、provider 失败、解析失败都有类型与事件；禁止 `except: pass`。
10. **单一写者**：每个文件/表只有一个写入口；跨进程用 lease/WAL；禁止整文件兜底覆盖。

## 3. 运行时拓扑

```
┌─────────────────────────────┐
│ AstrBot 进程                 │
│  bridge.py（只收发）          │
└──────────────┬──────────────┘
               │ Unix socket (/tmp/aqi_mind.sock)
┌──────────────▼──────────────┐
│ mind 进程：MindService       │
│  events/sessions/context     │
│  mind/game/social/memory     │
│  scheduler（定时→事件）       │
└──────┬───────────────┬──────┘
       │ SQLite/JSONL   │ Unix socket
┌──────▼──────┐  ┌─────▼─────────────┐
│ data/       │  │ MUD CLI 服务       │
│ store.db    │  │ cli_service.py     │
│ sessions.db │  │ 单 TCP 身体/lease   │
│ turns.db    │  └───────────────────┘
│ events.jsonl│
└─────────────┘
```

- 一个 `mind` 进程；AstrBot/MUD 是适配器。
- `mud_worker` 只拿 lease + 入队 tick，不直接决策。
- `spontaneous` 不再直连 NapCat；主动消息走 `scheduler → notice event → MindService`。

## 4. 依赖规则（import-linter 契约）

```
host → social | game → mind → memory → world → body → kernel
```

- `kernel` 不 import 任何上层；`body` 不 import mind/memory/social；
- `mind` 不 import host/social/game；`social` 不直接读 `world.json`，只读 `MindView`；
- `game` 不直接写 `store.db`，只调 `memory.api`；
- 任何层不得 import `aqi2`；`aqi2` 只保留 `transport/parse/cli_service`，归入 `body`。

## 5. 文件树（55 文件 / 291 函数）

```
aqi/
  kernel/   clock ids errors events sessions context history routing          (8 files, 55 funcs)
  body/     transport parse state body containers                            (5, 20)
  world/    map places navigation                                             (3, 15)
  memory/   api tools recall reflect hygiene                                  (5, 26)
  mind/     view prompt decide providers selfstate workspace drives needs
            affect intentions plan behavior recipes utility                  (14, 86)
  game/     perceive turn runner result learn refresh                        (6, 22)
  social/   event surface providers reply policy people commitments summary  (8, 48)
  host/     service unix bridge scheduler mud_worker mcp                     (6, 19)
```

每个文件的职责、每个函数的签名/作用/调用/被调用，见 `target/00-kernel.md` … `target/07-host.md`；索引见 `target/INDEX.md`。

## 6. 状态所有权

| 事实 | 唯一写者 | 介质 | 读者 |
|---|---|---|---|
| 事件 | `kernel.events.EventLog.append` | `events.jsonl` | 全体 |
| 会话 generation/未读/draft | `kernel.sessions.SessionStore` | `sessions.db` | service/context |
| 对话/动作轮次 | `kernel.history.TurnStore` | `turns.db` | view/prompt |
| 记忆 | `memory.api` | `store.db` | mind/social |
| 身体/房间/背包/任务 | `game.turn` + `body` | `world.json`（只留事实） | 全体 |
| 地图 | `world.map` | `map.json` | game/mind |
| 地点证据 | `world.places` | `places.json` | game/mind |
| 人物 | `social.people` | `people.json`（分 qq/npc namespace） | mind/social |
| 承诺 | `social.commitments` | `commitments.json` | mind/social |
| 情绪 | `mind.affect` | `affect.json` | mind/social |
| 注意力 items | `mind.workspace` | `workspace.json`（只存 items） | mind |
| 群策略 | `social.policy` | `qq_policy.json` | social |
| 摘要 | `social.summary` | `chat_summary.json` | social |

**不落盘**：candidates、broadcast、context blocks、self brief、memory index cache、surface（从 events 重建）。

## 7. 核心数据

```python
Event(id, ts, source, kind, channel, visibility, conversation_key,
      actor_id, actor_name, text, addressed, refs, payload, confidence)
SessionState(key, generation, last_event_id, last_read_id, unread,
             draft, focus_event_id, pending_reply_to, updated_at)
ContextBlock(source, text, visibility, strategy, priority, salience,
             ttl_s, observed_at, refs, payload)
Decision(think, action, cmds, text, dest, confidence)
TurnResult(actions, state_after, known_failures, known_successes,
           unknown, location, raw, errors, dropped)
ReplyPlan(kind, segments, reply_to, delay_s, confidence)
```

## 8. 四条时序

**QQ**：`bridge.on_message → Event → service.handle → session → context.compose → decide → reply.decide_render → policy/route → outbox → send → commit`。
**MUD**：`mud_worker.cycle → lease → tick Event → service.handle → perceive → compose → decide → turn.run → learn → commit`。
**主动**：`scheduler → notice Event → service.handle_notice → decide（可 silent）→ reply`。
**记忆**：`learn_turn → memory.api.write`；`nightly → reflect.nightly`；她按需 `memory.tools.read/write/forget`。

## 9. 当前 → 目标：删除/合并清单

| 当前 | 目标 | 处理 |
|---|---|---|
| `aqi2/session.py/body.py/world.py/app.py/mind.py` | — | 删除；只留 `cli_service/transport/parse` |
| `mind/utility.py`、`survival.py`、`game/habits_runner.py` | — | 删除（测试一并删） |
| `mind/attention.py` | `mind/workspace` | 合并；候选逻辑只留一处 |
| `mind/context.py` 18 块 + `mind.decide` 63 字段 | `kernel/context` + `mind/providers` | 合并为 provider |
| `social/qq_mind.py` 正则话题 | `social/surface` + `summary` | 正则降级为低信任摘要，不再作事实 |
| `qq_surface_shadow` | `social/surface.rebuild` | 启动从 EventLog 重建 |
| `plugin.inject` 300 行 | `mind/providers` + `bridge` | 删除 |
| `spontaneous.py` 直连 NapCat | `scheduler` + `notice` | 删除 |
| `world.json` 96 键 | 事实 + 重算 | 41 个只写键删除 |
| `intentions.json`/`state.json`/`self.md` | `store.db` | 迁移后删除 |
| `memory_index` 空转 | `memory.tools.build_index` | 定时构建或删除该链 |

## 10. 迁移批次与验收

| 批次 | 内容 | 开关 | 验收 |
|---|---|---|---|
| P0 | kernel: events/sessions/context/history + shadow 双写 | `AQI_KERNEL` | 快照确定性；零行为变化；事件可重放 |
| P1 | QQ 上下文 provider 化；AstrBot 仍生成 | `AQI_QQ_CTX` | 同事实不重复；私聊不串群；token 不增 |
| P2 | MindService 接管 QQ 生成 | `AQI_QQ_MIND` | p95<10s；能 silent；回退可用 |
| P3 | MUD turn/learn/runner 迁移 | `AQI_TURN_V2` | 三态正确；单事务；live 样本 |
| P4 | memory.tools/reflect 收口 | `AQI_MEMORY_V2` | 索引非空；读写忘可用；无重复写 |
| P5 | scheduler/notice/主动 | `AQI_NOTIFY` | 不双回；承诺到期；AngelHeart 共存 |
| P6 | 删除 aqi2/utility/旧插件注入/死键 | — | `ruff`/`mypy`/`import-linter`/全量测试绿 |

每批必须：先失败测试→实现→真群/真 MUD 一轮→`behavior_metrics`→可单独 revert。

## 11. 与 03 硬需求的对应

| 03 要求 | 目标机制 |
|---|---|
| 同一心智，事件标签 | 一个 MindService + Event.source/channel/visibility |
| 注意力/在场 | SessionState + workspace + context providers |
| 需求/情绪/意图 | drives/needs/affect/intentions；只间接影响 |
| 可沉默 | Decision.silent / ReplyPlan.silent / notice noResponse |
| 记忆影响判断 | 索引 + 工具 + recall；写回带 provenance |
| 人设随经历变化 | self/narrative 只由 reflect 与证据写，不逐轮漂移 |
| 群/私聊/MUD 差异 | 不同 session + provider + policy，不复制人格 |
| 不硬编码 | 路线/地点/命令来自地图/协议/记忆；关键词只作提示 |
| 不让文档冒充现状 | 本设计只写应然；验收看代码/raw/实验 |

## 12. 风险

- **QQ 生成迁移**：AstrBot 请求超时；用异步 outbox + 打字中 + 回退开关。
- **上下文预算**：provider 变多会膨胀；强制 `budget_chars` 与 salience，必保块外全部可丢。
- **行为漂移**：先 shadow diff，再灰度；每次真群/真 MUD 样本。
- **旧数据迁移**：store.db 保留；sessions/turns 新表；world 只迁事实键。
- **AngelHeart 抢话**：先共存（它只提供“该说话了”事件），再收回决策。
- **测试债务**：当前 568 个提交无全量测试；P0 前先补 characterization tests。

---

> 设计不等于实现。下一步若动手，先按 02 的小 M0 对 P0 的 `events/sessions/context` 三个文件写失败测试；当前仍只读。
