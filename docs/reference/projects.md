# 参考项目 dossier

> 每个项目只回答四件事：上游/pin、读什么、我们怎么用、边界。
> 引用格式：`Learned from: <repo>@<commit>, <path>:<line>`。
> 许可证与复核规则见 [README.md](README.md)；索引见 [../references.md](references.md)。

## ProjectBEA

- **上游**：[emqnuele/projectBEA](https://github.com/emqnuele/projectBEA) @ `2cdae07`（2026-10-18），MIT。
- **一句话**：同一个“她”跨 Discord/Telegram/Twitch/Minecraft；感知进同一条总线，注意力只排序不过滤，单上下文窗口，记忆/社交/情绪各自成层。
- **为什么最值得读**：它的分层（`perception / attention / mind / memory / social / affect`）与阿栖的“感知→注意→心智→行为→记忆”最接近，而且它已经处理了“多平台、一个心智”的会话标签问题。

**读什么**

| 路径 | 内容 |
|---|---|
| `src/core/brain.py` | 总装：Attention、Consciousness、MemoryStore、SkillRegistry、各 surface 的接线 |
| `src/core/attention/gate.py` | 注意力：每个感知都进同一帧，按 priority 排序，**不丢弃、不设阈值**；addressed/follow-up 为 1.0 |
| `src/core/attention/rules.py` | 纯函数评分；活动窗口/冷却 |
| `src/core/mind/single_context.py` | 唯一滑动上下文；每条带 `conversation_key`；热区原文、冷区压缩；后台落盘 |
| `src/core/memory/{store,db,rag,profiler}.py` | 人物卡、热事实、SQLite 事务、RAG、画像 |
| `src/core/social/{agenda,reach,rhythm}.py` | 主动议程、触达、社交节奏 |
| `src/core/perception/types.py` | `render(now)`：旧事件带时间戳，不冒充当刻 |

**我们怎么用**

- **已接线**：`conversation_key`（`mud/bus.py:11`，台账 P4-C1/C2）；`body_view` 的新鲜度/`render(now)` 语义（台账 P4-B）；断线回滚参考 `src/core/memory/db.py:151-163`（台账 §124）。
- **已对齐**：`mud/aqi/mind/attention.py` 的 docstring 明确“排序而不丢弃，对齐 projectBEA 的 gate/rules”。
- **明确拒绝**：`PersonCard.facts` 全局可见（`store.py:309`）是它未解决的隐私缺口；阿栖的人物卡全局、facts 按 conversation key 隔离（台账 P4-C3）。

**边界**：MIT，可复用；但它是 Python 3.10+、单进程 async、面向语音/直播，不要照搬它的 surface/avatar 层。

---

## airi

- **上游**：[moeru-ai/airi](https://github.com/moeru-ai/airi) @ `927d1fa`（2026-10-28），MIT。
- **一句话**：自托管 AI 虚拟角色 monorepo；核心是 conversation/turn 协议、插件 SDK、记忆索引与 recipe。

**读什么**

| 路径 | 内容 |
|---|---|
| `packages/stage-ui/src/tools/memory.ts` | 长期记忆：索引一行一条，`readMemory/writeMemory/forgetMemory` 三个工具；索引常驻、正文按需读 |
| `packages/stage-ui/src/stores/memory.ts` | `MemoryEntry{name, description, body, persona}`；按角色卡隔离，general 记忆全卡可见 |
| `packages/core-agent/src/runtime/recipe.ts` | recipe 决策：yes/no 或 choice → `stay-quiet / hint / recipe`；答案由模型选，后续由代码执行 |
| `packages/stage-ui/src/stores/chat/prompt-recipe.ts` | recipe 的空间/系统提示组装 |
| `packages/core-agent/src/runtime/response-categoriser.ts` | 输出分类 `speech / reasoning / unknown`；只把 speech 送 TTS |
| `packages/core-agent/README.md` | Conversation/Turn、provider 投影、工具轮、重试边界 |
| `packages/plugin-sdk/docs/design/architecture.md` | 插件/能力编排 |

**我们怎么用**

- **已接线**：`mud/aqi/memory/index.py` 的“名字 + 一句话，细节按需”直接注明 airi 做法；`mud/aqi/memory/recipes.py` 的配方匹配/步骤按需。
- **已接线**：QQ 输出校验的“校验-重试-回落”参考 `response-categoriser.ts`（台账 §179）。
- **注意**：本轮 pin 下用 `grep` 没找到独立的 “automation” 模块；`mud/aqi/mind/automations.py` 的“airi 的 automation”说法目前只能算概念来源，不能写源码级引用。**待核**。

**边界**：MIT；但它是 TypeScript/Pinia/Vue，读模式即可，不搬运行时。

---

## Generative Agents

- **上游**：[joonspk-research/generative_agents](https://github.com/joonspk-research/generative_agents) @ `fe05a71`（2023-08-11），Apache-2.0。
- **一句话**：记忆流 + 检索 + 反思 + 计划/执行的经典实现。

**读什么**

| 路径 | 内容 |
|---|---|
| `reverie/backend_server/persona/cognitive_modules/perceive.py` | 视野半径、注意力带宽、retention；只把新事件写入记忆 |
| `.../retrieve.py:199-271` | recency × importance × relevance 归一化加权 |
| `.../reflect.py` | 重要度累积触发反思，生成 focal point → insight |
| `.../plan.py`、`.../execute.py` | 日计划 → 小时计划 → 路径执行 |
| `.../memory_structures/associative_memory.py` | 记忆流节点、embedding、kw strength |

**我们怎么用**（台账 §9.1 / §10.3）

- **抄**：注意力带宽/保留；三因子检索（`mud/aqi/core/store.py` 已有近似，补 importance 权重）；触发式反思（不做每日固定长篇）。
- **改**：MUD 用房间/在场者代替瓦片；日计划改成意图 + 路线承诺，允许打断/重新考虑。
- **拒**：写死日程、按瓦片坐标移动。

**边界**：Apache-2.0；研究代码，工程结构不宜照搬。

---

## Voyager

- **上游**：[MineDojo/Voyager](https://github.com/MineDojo/Voyager) @ `55e45a8`（2023-07-27），MIT。
- **一句话**：LLM 具身智能体：动作→环境事件→critic 判成功/给 critique→带 critique 重试；成功后把可复用程序写进技能库。

**读什么**

| 路径 | 内容 |
|---|---|
| `voyager/voyager.py:203-267` | 单轮闭环：观测 → 生成代码 → 执行 → critic → 重试 → 入库 |
| `voyager/agents/critic.py` | `check_task_success`：独立判效，不靠动作回显猜 |
| `voyager/agents/skill.py` | `add_new_skill` / `retrieve_skills`：技能 = 程序 + 描述 + 向量检索 |
| `voyager/env/bridge.py:105-125` | 每个 step 返回新的 status/inventory/events |

**我们怎么用**（台账 §9.1 / §10.3 / §12.3）

- **抄**：动作后独立判效（`mud/aqi/game/result.py:119` 的 `judge`）；每步新鲜观测；技能“试过才入库”+ 检索。
- **改**：MUD 命令 + 三态判效；技能带前置条件/效果，失败技能不当可用；不执行任意代码。
- **拒**：自动课程（curriculum）、任意 JS 执行。

**边界**：MIT；Minecraft 环境层不适用。

---

## Agentopia

- **上游**：[Neph0s/Agentopia](https://github.com/Neph0s/Agentopia) @ `da264aa`（2026-06-05），**未声明许可证**。
- **一句话**：100 个 agent 模拟 10 年社会生活；需求/情绪/经济/关系，周循环 Plan→Contact→Activity→Review，年末更新画像并计算 life reward。
- **来源修正**：旧表写“原始仓库地址未记录”；本地 tar 的 README 与上游 `da264aa` 字节一致（README 的 sha256 已对）。

**读什么**

| 路径 | 内容 |
|---|---|
| `src/agents/role_agent.py` | 角色 agent 的 prompt/context/response 校验 |
| `src/agents/data_manager.py` | 文件式记忆：`memory/`、`weekly_diary.jsonl`、`working_memory.jsonl`、scratchpad |
| `src/world/scheduling.py` | 周循环调度 |
| `src/world/activity.py` | 活动/地点/参与 |
| `src/world/reward.py` | life reward（社会地位、主观满足、经济） |
| `scripts/run_world.py`、`scripts/compute_metrics.py` | 跑世界、算指标 |

**我们怎么用**

- 目前是**概念参考**（台账 M2：引用过，但多为概念移植）。可借“需求/情绪/经济”如何共同驱动行为、以及可量化指标；不借固定周循环与 life reward 作为目标函数。
- 未声明许可证：**只读，不复制代码**。

**边界**：研究框架，不是生产 runtime；不要把“人生评分”当成阿栖的验收。

---

## Letta（MemGPT）

- **上游**：V1 Python 归档 [letta-ai/letta](https://github.com/letta-ai/letta) `archive` @ `56ba9c2`（2026-08-13），Apache-2.0；当前源码 [letta-ai/letta-code](https://github.com/letta-ai/letta-code) @ `67f3bbc`（2026-11-06）。
- **旧 pin 问题**：`8816d3a` 现在只剩 README/政策文件，源码已迁走；不要再拿它当“读过源码”的证据。
- **一句话**：MemGPT：把上下文当内存管理，core memory / archival memory / recall memory，摘要压缩与自编辑。

**读什么**

| 路径 | 内容 |
|---|---|
| `letta/schemas/memory.py` | memory block / 记忆结构 |
| `letta/services/summarizer/*` | 摘要压缩、阈值、滑动窗口 |
| `letta/agents/*` | agent 循环与工具 |
| `letta/services/memory_repo/*` | 记忆仓库/文件映射（新版） |

**我们怎么用**

- `docs/archive/2026-10-28-notes/MIND_RESEARCH.md:83-96` 引用 MemGPT 的“分层记忆与中断”；目前是**概念级**，没有代码级移植。
- 可借：上下文压缩的阈值/摘要边界；不借“所有记忆都塞进 core blocks”的做法（阿栖的记忆对象是世界事实，不是对话摘要）。

**边界**：Apache-2.0；V1 与当前 TS 版语义不同，引用时必须写清是哪个 pin。

---

## LlamaTale

- **上游**：[neph1/LlamaTale](https://github.com/neph1/LlamaTale) @ `f5e91d6`（2026-11-02），LGPL-3.0。
- **一句话**：LLM 驱动的文字冒险/MUD 引擎；Game Master 指令改世界，NPC 有事件记忆和 sentiment。

**读什么**

| 路径 | 内容 |
|---|---|
| `tale/llm/event_memory.py` | 事件记忆 |
| `tale/llm/character.py`、`tale/llm/character_card.py` | NPC 角色卡与对话 |
| `tale/llm/contexts/CharacterContext.py` | 角色上下文组装 |
| `tale/driver_mud.py`、`tale/parse/` | MUD 驱动与解析 |
| `tale/combat.py`、`tale/quest.py` | 战斗/任务 |
| `tale/cmds/normal.py` | Game Master/普通命令 |

**我们怎么用**

- 目前是**候选**：看 NPC 记忆/sentiment 与 GM 指令如何在不破坏世界事实的前提下影响叙事。
- **LGPL-3.0：只读，不复制进本仓库。**

**边界**：它的世界是“为叙事生成”的，阿栖的世界是“服务器真实状态”；不要把 LLM 生成的世界状态当真相源。

---

## Claw-Adventure

- **上游**：[Fankouzu/Claw-Adventure](https://github.com/Fankouzu/Claw-Adventure) @ `a261bb2`（2026-03-24），BSD-3-Clause。
- **一句话**：只给 AI agent 玩的 Evennia MUD；人类只能旁观/认领；仓库内含 agent skill 包。

**读什么**

| 路径 | 内容 |
|---|---|
| `typeclasses/characters.py`、`typeclasses/rooms.py`、`typeclasses/llm_npc.py` | Evennia 角色/房间/NPC |
| `world/agent_auth/` | agent 注册、claim、API key |
| `skill/SKILL.md` | agent 面向的 skill 规范（注册/连接/命令/记忆协议） |
| `docs/ecosystem.md` | 服务/数据库/URL 布局 |
| `commands/agent_commands.py` | agent 命令面 |

**我们怎么用**

- **候选**：看“agent 专用 MUD”的命令面、注册/认领、skill 包怎么写；不借 Evennia 运行时。
- 它的“人类只能看”与阿栖“QQ+MUD 同一个人”是相反的产品假设。

**边界**：BSD-3；可读可参考，不整段复制。

---

## mud-mcp

- **上游**：[Nexlen/mud-mcp](https://github.com/Nexlen/mud-mcp) @ `81e155a`（2025-06-09），MIT。
- **一句话**：把 MUD 的命令/房间/状态包装成 MCP tools/resources/prompts。

**读什么**

| 路径 | 内容 |
|---|---|
| `src/mcp/server.ts` | MCP server 装配 |
| `src/game/resources.ts` | 房间/世界资源 |
| `src/services/{tools,state,prompts}Service.ts` | 工具、状态、prompt |
| `src/types/` | MUD 状态类型 |

**我们怎么用**

- **已否决为身体**：2026-10-28 已定“直接 CLI，把 DSH 接到 CLI”（台账 §10.2），MCP 只留作协议对照。
- 可借：把“命令/房间/状态”做成稳定资源模型；不借 MCP 传输层。

**边界**：MIT；TS/Node。

---

## dsh-superagent-prototype

- **上游**：[deepseek-ai/dsh-superagent-prototype](https://github.com/deepseek-ai/dsh-superagent-prototype) @ `6337fc8`（2026-10-31），MIT。
- **一句话**：DSH 的 superagent 研究原型：outbox、passes、session、skills、effects、delivery。

**读什么**

| 路径 | 内容 |
|---|---|
| `src/app/outbox.ts` | 持久 outbox / 重放 |
| `src/app/passes.ts` | 多 pass 编排 |
| `src/app/sessions.ts` | 会话 |
| `src/app/skill-files.ts`、`skills/` | 技能文件与示例 |
| `src/app/effects.ts`、`delivery.ts` | 副作用与投递 |
| `prompts/` | 编排 prompt |

**我们怎么用**

- **概念参考**：outbox/passes 的边界；不要把它当阿栖的心智（v2 已否决“DSH 会话当心智”）。

**边界**：MIT；研究原型，不是稳定 API。

---

## MemoryOS

- **上游**：[BAI-LAB/MemoryOS](https://github.com/BAI-LAB/MemoryOS) @ `587ed77`（2026-07-07），Apache-2.0。
- **一句话**：把 OS 内存管理借到 agent 记忆：短期/中期/长期分层 + 存储/更新/检索/生成四模块 + 用户画像/知识更新。

**读什么**

| 路径 | 内容 |
|---|---|
| `memoryos-pypi/short_term.py` | 短期记忆 |
| `memoryos-pypi/mid_term.py` | 中期记忆（热度/合并） |
| `memoryos-pypi/long_term.py` | 长期记忆/画像 |
| `memoryos-pypi/updater.py` | 更新策略 |
| `memoryos-pypi/retriever.py` | 检索 |
| `memoryos-pypi/memoryos.py` | 总装 |

**我们怎么用**

- **候选**：短期→中期→长期的“热度/合并/淘汰”可对照阿栖的 `importance + conf + 夜间整理`；先做证据分（N.E.K.O 档案）再考虑分层，不要一次上两套。
- 台账 M2 只记了“引用过”，没有源码级移植。

**边界**：Apache-2.0；偏对话记忆，不是世界事实记忆。
