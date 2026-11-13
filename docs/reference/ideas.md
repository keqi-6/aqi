# 机制映射：灵感从哪来，落到哪

> 这张表回答：改某个机制时，先看哪个上游文件、阿栖现在落在哪、状态是什么。
> 状态：**已接线** = 生产路径在用；**部分** = 有实现但未全覆盖；**目标设计** = 只在 target 文档；**候选** = 已登记、未实现（是否精读见表内备注）；**已否决** = 明确不做。
> 引用到源码时仍要写 `Learned from: repo@commit, path:line`。索引见 [../references.md](references.md)。

| 机制 | 阿栖落点 | 上游来源 | 状态 |
|---|---|---|---|
| 注意力只排序、不过滤；addressed/follow-up 优先 | `mud/aqi/mind/attention.py` | ProjectBEA `2cdae07 src/core/attention/gate.py`、`rules.py` | 已接线（docstring 明确对齐 BEA） |
| 单上下文窗口 + 会话标签 | `mud/bus.py:11`、`mud/aqi/social/qq_surface.py` | ProjectBEA `2cdae07 src/core/mind/single_context.py`、`routing.py` | 已接线（台账 P4-C1） |
| 观测新鲜度：旧事件带时间戳，不冒充当刻 | `mud/aqi/mind/selfstate.py:96` | ProjectBEA `2cdae07 src/core/perception/types.py:79-91` | 已接线（台账 P4-B） |
| 人物卡全局、facts 按会话隔离 | `mud/aqi/social/people.py` | ProjectBEA `2cdae07 src/core/memory/store.py:309`（反例：全局 facts） | 已修（台账 P4-C3） |
| 记忆索引：名字 + 一句话，细节按需读 | `mud/aqi/memory/index.py` | airi `927d1fa packages/stage-ui/src/tools/memory.ts` | 部分（索引已有；read/write/forget 仍是目标设计） |
| 记忆工具 read/write/forget | target `aqi/memory/tools.py` | airi `927d1fa packages/stage-ui/src/tools/memory.ts` | 目标设计 |
| recipe 决策：答案由模型选，动作由代码执行 | `mud/aqi/memory/recipes.py`、`mud/aqi/mind/automations.py` | airi `927d1fa packages/core-agent/src/runtime/recipe.ts` | 部分（自动化的来源待核） |
| 输出分类：只发 speech，不把 reasoning 发出去 | QQ 输出层 | airi `927d1fa packages/core-agent/src/runtime/response-categoriser.ts` | 已接线（台账 §179） |
| 三因子检索：recency × importance × relevance | `mud/aqi/core/store.py:119-148` | Generative Agents `fe05a71 reverie/backend_server/persona/cognitive_modules/retrieve.py:199-271` | 部分（已有近似，importance 权重未全接） |
| 触发式反思，不做固定长篇 | `mud/aqi/memory/consolidate.py`、夜间整理 | Generative Agents `fe05a71 .../reflect.py` | 已接线（夜间低预算） |
| 动作后独立判效，不靠回显猜 | `mud/aqi/game/result.py:119` | Voyager `55e45a8 voyager/agents/critic.py` | 已接线 |
| 技能库：试过才入库 + 检索 + 失败不当可用 | `mud/aqi/memory/skills.py` | Voyager `55e45a8 voyager/agents/skill.py` | 部分 |
| 每步新鲜观测，不靠缓存 | `mud/aqi/observe/`、`mud/aqi/cli_service.py` | Voyager `55e45a8 voyager/env/bridge.py:105-125` | 已接线 |
| 连接状态显式：断了就报断，不假装 connected | `mud/aqi/transport/mud.py`、`mud/aqi/cli_service.py` | AstrBot `4.29.3 astrbot/core/agent/mcp_client.py:674-725` | 已接线（台账 §124） |
| 记忆证据分：reinforcement/disputation + 衰减 | `mud/aqi/memory/facade.py`（当前只有单边 `conf`） | N.E.K.O `6a76e75 memory/evidence.py:125-180` | 候选 |
| Outbox：pending/done 配对 + 幂等重放 | `mud/aqi/social/qq_outbox.py`（只保证分段投递顺序，不是持久重放） | N.E.K.O `6a76e75 memory/outbox.py:15-40` | 候选 |
| 作用域记忆：person / group 主体 | `mud/aqi/social/group_memory.py`、`qq_scopes.py`（会话注册，不是统一记忆主体） | N.E.K.O `6a76e75 memory/scopes.py` | 候选 |
| 主动聊天反重复：BM25 主题词 IDF | `mud/spontaneous.py` | N.E.K.O `6a76e75 memory/anti_repeat.py` | 候选 |
| 群聊时机：4 状态机 + 轻重双模型 | 无 | AstrBot `angel_heart@77ee3aa` | 候选（未精读） |
| 生活模拟：需求/情绪/经济共同驱动 + 可量化指标 | `mud/aqi/mind/drives.py`、`mud/behavior_metrics.py` | Agentopia `da264aa src/world/{scheduling,activity,reward}.py` | 部分（只借指标，不借固定周循环） |
| 固定日计划/小时计划 | 无 | Generative Agents `fe05a71 .../plan.py`、`execute.py` | 已否决（改用意图 + 路线承诺） |
| MCP 当身体 | 无 | mud-mcp `81e155a` | 已否决（2026-10-28 定 CLI 身体） |
| 三服务 + ZMQ 当运行时 | 无 | N.E.K.O `6a76e75 docs/architecture/three-servers.md` | 已否决（单机单用户过重） |
| 全权限第三方插件进程 | 无 | N.E.K.O `6a76e75 plugin/core/host.py` | 已否决（无 OS 隔离不开放） |

## 维护

- 新增一条“借鉴”时，先补本表，再写代码；commit 正文引用本表行与上游 `repo@commit:path`。
- 状态变化（候选→已接线）时，只改状态，不复制实现细节。
- 本表不记“现在跑到哪”；运行态看代码、`git log`、`behavior_metrics.py`。
